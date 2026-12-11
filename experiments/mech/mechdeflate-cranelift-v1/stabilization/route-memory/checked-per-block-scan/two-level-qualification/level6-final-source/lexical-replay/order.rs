use std::{fs,path::Path,sync::Arc};
use mech_core::FunctionCatalogBuilder;
use mech_runtime::{FileSourceResolver, ModuleBuildOptions, RuntimeBuilder, SourceRequest};
fn main(){
    let args=std::env::args().collect::<Vec<_>>();
    let source=Path::new(&args[1]);
    let dir=Path::new(&args[2]);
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

    let artifact=product.artifact();
    let mbc=mech_engine::encode_program_artifact_bytecode_v1(artifact).unwrap();
    fs::write(dir.join("program.mbc"),mbc).unwrap();
    let plan=mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
        artifact,&catalog,536870912,
    ).unwrap();
    let output=fs::File::create(dir.join("plan.json")).unwrap();
    serde_json::to_writer(std::io::BufWriter::new(output),&plan).unwrap();
}