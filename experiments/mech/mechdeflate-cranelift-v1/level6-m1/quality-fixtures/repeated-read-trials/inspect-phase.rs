use mech_gpu::native_artifact::{
    CleanupVerification, CompactCompilationPolicy, FinalCleanupSchedule, FunctionAlignment,
    NativeCompilationReport, NativeCompilerConfiguration,
    emit_compact_closed_object_with_configuration_for_diagnostic,
};
use std::ffi::OsString;
use std::fs;

fn main() {
    let mut args = std::env::args_os().skip(1);
    let program = args.next().expect("canonical bytecode");
    let settings = args.next().expect("tab-separated compiler settings");
    let phase = args.next().expect("phase CLIF output path");
    let object_path = args.next().expect("object output");
    assert!(args.next().is_none());

    let settings = fs::read_to_string(settings).unwrap();
    let settings = settings.lines().map(|line| {
        let (name, value) = line.split_once('\t').unwrap();
        (OsString::from(name), OsString::from(value))
    });
    let inspect = ("MECH_INSPECT_OPTIMIZED_PHASE_CLIF".into(), phase);
    let configuration = NativeCompilerConfiguration::capture(settings.chain([inspect]))
        .with_compact_policy(CompactCompilationPolicy {
            final_cleanup: Some(FinalCleanupSchedule::BatchedRoutes),
            cleanup_verification: Some(CleanupVerification::Combined),
            function_alignment: Some(FunctionAlignment::Bytes128),
            direct_entry_literals: Some(true),
            ..Default::default()
        });
    let bytecode = fs::read(program).unwrap();
    let artifact = mech_engine::decode_program_artifact_bytecode_v1(&bytecode).unwrap();
    let catalog = mech_stdlib::source_catalog();
    let mut report = NativeCompilationReport::default();
    let (object, _) = emit_compact_closed_object_with_configuration_for_diagnostic(
        &artifact, &catalog, &configuration, false, Some(&mut report),
    )
    .unwrap();
    fs::write(object_path, object).unwrap();
}
