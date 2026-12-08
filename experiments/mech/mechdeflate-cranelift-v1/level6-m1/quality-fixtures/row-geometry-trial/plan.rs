use std::{path::PathBuf, sync::Arc};

use mech_core::FunctionCatalogBuilder;
use mech_runtime::{FileSourceResolver, ModuleBuildOptions, RuntimeBuilder, RuntimeConfig, SourceRequest};

fn main() {
    let mut arguments = std::env::args_os().skip(1);
    let source = PathBuf::from(arguments.next().expect("source file")).canonicalize().unwrap();
    let output = PathBuf::from(arguments.next().expect("bytecode output"));
    assert!(arguments.next().is_none());

    let mut catalog = FunctionCatalogBuilder::new();
    mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
    mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
    mech_engine::install_intrinsic_source(&mut catalog).unwrap();
    let mut resolver = FileSourceResolver::empty();
    resolver.add_root(source.parent().unwrap());
    let mut config = RuntimeConfig::default();
    config.limits.max_steps_per_turn = Some(10_000);
    config.limits.max_turn_duration_ms = None;
    let mut compiler = RuntimeBuilder::new()
        .function_catalog(Arc::new(catalog.build().unwrap()))
        .source_resolver(resolver)
        .config(config)
        .build_compiler()
        .unwrap();
    let request = SourceRequest::from_filesystem_path(&source).unwrap();
    let options = ModuleBuildOptions::new("0.3.6", "v0.3", "native", &[], &[]);
    let program = compiler.compile_canonical_roots_retained(&[request], options).unwrap();
    std::fs::write(output, program.product().bytecode()).unwrap();
}
