use std::{env, fs};
use mech_engine::decode_program_artifact_bytecode_v1;
use mech_gpu::native_artifact::compact_native_layout_for_diagnostic;

fn main() {
    let mut args = env::args_os().skip(1);
    let bytecode = args.next().expect("canonical bytecode");
    let output = args.next().expect("output");
    let bytes = fs::read(bytecode).expect("read bytecode");
    let artifact = decode_program_artifact_bytecode_v1(&bytes).expect("decode bytecode");
    let catalog = mech_stdlib::source_catalog();
    let inventory = compact_native_layout_for_diagnostic(&artifact, &catalog)
        .expect("inspect the prepared native plan");
    fs::write(output, inventory["numeric_candidates"].to_string()).expect("write inventory");
}
