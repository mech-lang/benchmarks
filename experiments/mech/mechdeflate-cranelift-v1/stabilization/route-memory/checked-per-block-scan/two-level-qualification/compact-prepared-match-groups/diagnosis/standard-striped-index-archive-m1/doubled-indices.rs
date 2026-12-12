use cranelift_codegen::{
    Context,
    cursor::{Cursor, FuncCursor},
    ir::{AbiParam, InstBuilder, MemFlags, Signature, Type, types},
    isa::{self, Aarch64CompilationOptions},
    settings::{self, Configurable},
};

fn load_index(enabled: bool, width: Type, bias: i64, reversed: bool, distinct: bool) -> Vec<u32> {
    let mut settings = settings::builder();
    settings.set("opt_level", "none").unwrap();
    let isa = isa::lookup_by_name("aarch64")
        .unwrap()
        .finish_with_aarch64_compilation_options(
            settings::Flags::new(settings),
            Aarch64CompilationOptions {
                fold_multiplied_indices: enabled,
                ..Default::default()
            },
        )
        .unwrap();
    let mut ctx = Context::new();
    let mut signature = Signature::new(isa.default_call_conv());
    signature.params.extend([AbiParam::new(types::I64); 3]);
    signature.returns.push(AbiParam::new(types::I64));
    ctx.func.signature = signature;
    let entry = ctx.func.dfg.make_block();
    ctx.func.layout.append_block(entry);
    let base = ctx.func.dfg.append_block_param(entry, types::I64);
    let index = ctx.func.dfg.append_block_param(entry, types::I64);
    let other = ctx.func.dfg.append_block_param(entry, types::I64);
    let mut b = FuncCursor::new(&mut ctx.func).at_bottom(entry);
    let rhs = if distinct { other } else { index };
    let adjust = b.ins().iconst(types::I64, bias);
    let plus = if bias == 0 {
        rhs
    } else {
        b.ins().iadd(rhs, adjust)
    };
    let double = if reversed {
        b.ins().iadd(plus, index)
    } else {
        b.ins().iadd(index, plus)
    };
    let address = if reversed {
        b.ins().iadd(double, base)
    } else {
        b.ins().iadd(base, double)
    };
    let loaded = b.ins().load(width, MemFlags::new(), address, 0);
    let result = b.ins().uextend(types::I64, loaded);
    b.ins().return_(&[result]);
    let compiled = ctx.compile(isa.as_ref(), &mut Default::default()).unwrap();
    compiled
        .buffer
        .data()
        .chunks_exact(4)
        .map(|word| u32::from_le_bytes(word.try_into().unwrap()))
        .collect()
}

fn halfword_scaled(words: &[u32]) -> bool {
    words.iter().any(|&word| {
        // LDRH (register), with LSL #1 in the scaled-index field.
        word & 0xffe0_fc00 == 0x7860_7800
    })
}

fn main() {
    for bias in [0, 2, -2, 131072] {
        for reversed in [false, true] {
            let disabled = load_index(false, types::I16, bias, reversed, false);
            let enabled = load_index(true, types::I16, bias, reversed, false);
            println!("bias={bias} reversed={reversed}: {disabled:08x?} -> {enabled:08x?}");
            assert!(!halfword_scaled(&disabled));
            assert!(halfword_scaled(&enabled));
            assert!(enabled.len() <= disabled.len());
            if bias >= 0 {
                assert!(enabled.len() < disabled.len());
            }

            let distinct = load_index(true, types::I16, bias, reversed, true);
            assert!(!halfword_scaled(&distinct));
            assert_eq!(
                distinct,
                load_index(false, types::I16, bias, reversed, true)
            );

            let wide = load_index(true, types::I32, bias, reversed, false);
            assert_eq!(wide, load_index(false, types::I32, bias, reversed, false));
        }
    }
}
