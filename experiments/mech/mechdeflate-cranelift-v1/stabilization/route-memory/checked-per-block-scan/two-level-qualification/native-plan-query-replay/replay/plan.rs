use std::{fs, path::Path, sync::Arc};
use mech_core::FunctionCatalogBuilder;
use mech_runtime::{FileSourceResolver, ModuleBuildOptions, RuntimeBuilder, SourceRequest};
fn main() {
    let args = std::env::args().collect::<Vec<_>>();
    let [_, source, output] = args.as_slice() else {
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
    let plan = mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
        product.artifact(), &catalog, 536_870_912,
    ).unwrap();
    assert!(plan.validate_current_visits().is_ok());
    fs::write(output, serde_json::to_vec(&plan).unwrap()).unwrap();
}
