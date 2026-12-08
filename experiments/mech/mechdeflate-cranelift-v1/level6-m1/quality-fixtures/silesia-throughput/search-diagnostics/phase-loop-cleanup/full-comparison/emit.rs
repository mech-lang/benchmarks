use std::{ffi::OsString, fs, path::PathBuf};

use mech_engine::decode_program_artifact_bytecode_v1;
use mech_gpu::native_artifact::{
    CleanupVerification, CompactCompilationPolicy, FinalCleanupSchedule, FunctionAlignment,
    NativeCompilationReport, NativeCompilerConfiguration,
    emit_compact_closed_object_with_configuration_for_diagnostic,
};

fn main() {
    let mut arguments = std::env::args_os().skip(1);
    let program = PathBuf::from(arguments.next().expect("canonical bytecode"));
    let output = PathBuf::from(arguments.next().expect("new artifact directory"));
    fs::create_dir(&output).expect("create artifact directory");

    let mut settings = Vec::new();
    for setting in arguments {
        let setting = setting.into_string().expect("UTF-8 compiler setting");
        let (key, value) = setting.split_once('=').expect("setting in name=value form");
        settings.push((OsString::from(key), OsString::from(value)));
    }
    let policy = CompactCompilationPolicy {
        final_cleanup: Some(FinalCleanupSchedule::BatchedRoutes),
        cleanup_verification: Some(CleanupVerification::Combined),
        function_alignment: Some(FunctionAlignment::Bytes128),
        direct_entry_literals: Some(true),
        ..CompactCompilationPolicy::default()
    };
    let config = NativeCompilerConfiguration::capture(settings).with_compact_policy(policy);
    let bytes = fs::read(program).expect("read bytecode");
    let artifact = decode_program_artifact_bytecode_v1(&bytes).expect("decode bytecode");
    let catalog = mech_stdlib::source_catalog();
    let mut report = NativeCompilationReport::default();
    let (object, descriptor) = emit_compact_closed_object_with_configuration_for_diagnostic(
        &artifact,
        &catalog,
        &config,
        false,
        Some(&mut report),
    )
    .expect("compile native object");
    fs::write(output.join("program.o"), object).expect("write native object");
    fs::write(output.join("metadata.json"), descriptor.to_string()).expect("write metadata");
}
