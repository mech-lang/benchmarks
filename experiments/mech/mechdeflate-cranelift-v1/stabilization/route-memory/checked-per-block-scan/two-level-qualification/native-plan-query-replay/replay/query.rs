use std::{fs, path::Path, sync::Arc};
use mech_core::FunctionCatalogBuilder;
use mech_gpu::native_artifact::{
    NativeCompilationReport, emit_compact_closed_object_with_configuration_for_diagnostic,
};
use mech_runtime::{FileSourceResolver, ModuleBuildOptions, RuntimeBuilder, SourceRequest};

mod cli {
    use mech_core::*;

    fn build_error<T>(message: impl Into<String>) -> MResult<T> {
        Err(MechError::new(GenericError { msg: message.into() }, None).with_compiler_loc())
    }

    pub mod command {
        mod config;
        pub fn compiler(path: &std::path::Path) -> mech_gpu::native_artifact::NativeCompilerConfiguration {
            config::SavedConfig::load(path).unwrap().compiler
        }
    }
}

fn main() {
    let args = std::env::args().collect::<Vec<_>>();
    let [_, config, source, _limits, output, form] = args.as_slice() else {
        panic!("configuration, source, limits, output and form are required");
    };
    let source = Path::new(source);
    let mut catalog = FunctionCatalogBuilder::new();
    mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
    mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
    mech_engine::install_intrinsic_source(&mut catalog).unwrap();
    let catalog = Arc::new(catalog.build().unwrap());
    let resolver = FileSourceResolver::new(source.parent().unwrap());
    let mut compiler = RuntimeBuilder::new().function_catalog(catalog.clone())
        .source_resolver(resolver).build_compiler().unwrap();
    let compilation = compiler.compile_canonical_roots_retained(
        &[SourceRequest::from_filesystem_path(source).unwrap()],
        ModuleBuildOptions::new("0.3.6", "v0.3", "native", &[], &[]),
    ).unwrap();
    let (product, _) = compilation.into_parts();
    let config = cli::command::compiler(Path::new(config));
    let dir = Path::new(output);
    let encoded = mech_engine::encode_program_artifact_bytecode_v1(product.artifact()).unwrap();
    let decoded;
    let artifact = match form.as_str() {
        "source" => product.artifact(),
        "bytecode" => {
            decoded = mech_engine::decode_program_artifact_bytecode_v1(&encoded).unwrap();
            assert_eq!(mech_engine::encode_program_artifact_bytecode_v1(&decoded).unwrap(), encoded);
            &decoded
        }
        _ => panic!("expected source or bytecode"),
    };
    fs::write(dir.join("program.mbc"), encoded).unwrap();
    let mut report = NativeCompilationReport::default();
    let selected = emit_compact_closed_object_with_configuration_for_diagnostic(
        artifact, &catalog, &config, false, Some(&mut report),
    );
    fs::write(dir.join("report.json"), serde_json::to_vec_pretty(&report.json(&serde_json::Value::Null)).unwrap()).unwrap();
    match selected {
        Ok((object, metadata)) => {
            fs::write(dir.join("diagnostic.o"), object).unwrap();
            fs::write(dir.join("metadata.json"), serde_json::to_vec_pretty(&metadata).unwrap()).unwrap();
        }
        Err(error) => {
            eprintln!("{error}");
            std::process::exit(1);
        }
    }
}
