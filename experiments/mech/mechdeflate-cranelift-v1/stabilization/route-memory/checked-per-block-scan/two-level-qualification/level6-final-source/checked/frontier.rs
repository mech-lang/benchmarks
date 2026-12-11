use std::{fs, path::Path, sync::Arc};
use mech_core::FunctionCatalogBuilder;
use mech_gpu::native_artifact::{
    NativeCompileLimits, NativeCompilationReport, emit_checked_compact_library_object,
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
    let [_, config, source, limits, output, form] = args.as_slice() else {
        panic!("configuration, source, limits, output and form are required");
    };
    let source = Path::new(source);
    let module = source.file_stem().unwrap().to_str().unwrap();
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
    let limits: NativeCompileLimits = serde_json::from_slice(&fs::read(limits).unwrap()).unwrap();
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
    if form == "source" {
        let plan = mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
            artifact, &catalog, limits.max_definition_table_bytes,
        ).unwrap();
        let output = fs::File::create(dir.join("plan.json")).unwrap();
        serde_json::to_writer(std::io::BufWriter::new(output), &plan).unwrap();
    }
    let mut report = NativeCompilationReport::default();
    let selected = emit_checked_compact_library_object(
        artifact, &catalog, &config, limits, module, Some(&mut report),
    );
    fs::write(dir.join("report.json"), serde_json::to_vec_pretty(&report.json(&serde_json::Value::Null)).unwrap()).unwrap();
    match selected {
        Ok(object) => fs::write(dir.join("diagnostic.o"), object.object_bytes()).unwrap(),
        Err(error) => {
            eprintln!("{error}");
            std::process::exit(1);
        }
    }
}
