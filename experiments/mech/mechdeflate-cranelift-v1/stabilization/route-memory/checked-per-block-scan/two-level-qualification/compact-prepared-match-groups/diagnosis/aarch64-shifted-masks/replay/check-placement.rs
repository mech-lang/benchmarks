use cranelift_codegen::{
    Context,
    ir::{AbiParam, InstBuilder, Signature, types},
    isa::{self, Aarch64CompilationOptions, Aarch64MaskedFields},
    settings,
};
use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext};

fn compile_placement(bits: u8, shift: i64, mask: i64, mode: Aarch64MaskedFields) -> Vec<(u8, u8)> {
    let mut flags = settings::builder();
    settings::Configurable::set(&mut flags, "opt_level", "speed").unwrap();
    let isa = isa::lookup_by_name("aarch64").unwrap()
        .finish_with_aarch64_compilation_options(settings::Flags::new(flags),
            Aarch64CompilationOptions { extract_masked_fields: mode != Aarch64MaskedFields::Off, ..Default::default() }).unwrap();
    let ty = if bits == 32 { types::I32 } else { types::I64 };
    let mut signature = Signature::new(isa.default_call_conv());
    signature.params.push(AbiParam::new(ty));
    signature.returns.push(AbiParam::new(ty));
    let mut context = Context::new();
    context.func.signature = signature;
    let mut builder_context = FunctionBuilderContext::new();
    let mut function = FunctionBuilder::new(&mut context.func, &mut builder_context);
    let entry = function.create_block();
    function.append_block_params_for_function_params(entry);
    function.switch_to_block(entry);
    let incoming = function.block_params(entry)[0];
    let masked = function.ins().band_imm(incoming, mask);
    let result = function.ins().ishl_imm(masked, shift);
    function.ins().return_(&[result]);
    function.seal_all_blocks();
    function.finalize();
    let compiled = context.compile(isa.as_ref(), &mut Default::default()).unwrap();
    let opcode = if bits == 32 { 0x5300_0000 } else { 0xd340_0000 };
    compiled.buffer.data().chunks_exact(4).filter_map(|encoded| {
        let word = u32::from_le_bytes(encoded.try_into().unwrap());
        if word & 0xffc0_0000 != opcode {
            return None;
        }
        let lsb = ((word >> 16) & 63) as u8;
        let high = ((word >> 10) & 63) as u8;
        (lsb > high && high + 1 < lsb).then(|| (bits - lsb, high + 1))
    }).collect()
}

fn main() {
    for (bits, shift, mask, expected) in [
        (32, 7, 127, Some((7, 7))),
        (32, 39, 127, Some((7, 7))),
        (64, 32, 511, Some((32, 9))),
        (64, -32, 511, Some((32, 9))),
        (64, 7, 5, None),
        (32, 31, 7, None),
        (64, 1, 32767, Some((1, 15))),
        (64, 2, 32767, Some((2, 15))),
        (64, 0, 511, None),
    ] {
        let chosen = compile_placement(bits, shift, mask, Aarch64MaskedFields::Wide);
        assert_eq!(chosen.as_slice(), expected.as_slice(), "bits={bits}, shift={shift}, mask={mask}");
        let standard = compile_placement(bits, shift, mask, Aarch64MaskedFields::Off);
        assert!(standard.is_empty(), "disabled optimization selected {standard:?}");
        println!("bits={bits}, shift={shift}, mask={mask}, encoded field={chosen:?}");
    }
}
