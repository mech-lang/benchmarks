//! Compile the three restored inputs into a standalone diagnostic object.
//! No program symbol or release library participates in this build.
use cranelift_codegen::{
    ir::types,
    settings::{self, Configurable},
};
use cranelift_module::{Linkage, Module, default_libcall_names};
use cranelift_object::{ObjectBuilder, ObjectModule};
use std::{env, fs, path::Path};
fn main() {
    let inputs = env::args().skip(1).collect::<Vec<_>>();
    let [refill, rebase, scan, phase, output] = inputs.as_slice() else {
        panic!("expected four CLIF sources and a fresh output")
    };
    assert!(!Path::new(output).exists());
    let mut flags = settings::builder();
    flags.set("opt_level", "speed").unwrap();
    flags.set("is_pic", "true").unwrap();
    flags.set("regalloc_checker", "true").unwrap();
    let isa = cranelift_native::builder()
        .unwrap()
        .finish(settings::Flags::new(flags))
        .unwrap();
    assert_eq!(isa.name(), "aarch64");
    let mut module = ObjectModule::new(
        ObjectBuilder::new(isa, "prepared_windows", default_libcall_names()).unwrap(),
    );
    for (name, path) in [
        ("window_refill", refill),
        ("mech_window_phase", phase),
        ("window_rebase", rebase),
        ("window_scan", scan),
    ] {
        let mut parsed =
            cranelift_reader::parse_functions(&fs::read_to_string(path).unwrap()).unwrap();
        assert_eq!(parsed.len(), 1);
        let mut context = module.make_context();
        context.func = parsed.pop().unwrap();
        let sig = &context.func.signature;
        let generated = name == "mech_window_phase";
        assert_eq!(sig.params.len(), if generated { 3 } else { 5 });
        assert!(sig.params.iter().all(|p| p.value_type == types::I64));
        assert_eq!(sig.returns.len(), if generated { 2 } else { 0 });
        assert!(sig.returns.iter().all(|p| p.value_type == types::I64));
        assert_eq!(sig.call_conv, module.isa().default_call_conv());
        assert!(
            context
                .func
                .layout
                .blocks()
                .flat_map(|b| context.func.layout.block_insts(b))
                .all(|inst| !context.func.dfg.insts[inst].opcode().is_call())
        );
        context.verify(module.isa()).unwrap();
        let id = module.declare_function(name, Linkage::Export, sig).unwrap();
        module.define_function(id, &mut context).unwrap();
        println!(
            "{name} {} bytes",
            context.compiled_code().unwrap().code_buffer().len()
        );
    }
    fs::write(output, module.finish().emit().unwrap()).unwrap()
}
