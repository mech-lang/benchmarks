
#![allow(dead_code)]
use mech_core::{MechError, MResult, GenericError};
fn build_error<T>(reason: impl Into<String>) -> MResult<T> {
    Err(MechError::new(GenericError { msg: reason.into() }, None))
}
mod build_compact {
    #[path="/private/tmp/mech-marker-fix.BvVx2R/checked-per-block-scan-trial/src/cli/commands/build_compact/config.rs"]
    mod config;
    use mech_gpu::native_artifact::{
        emit_checked_compact_library_object, NativeCompilationReport, NativeCompileLimits,
    };
    use mech_engine::CanonicalSourceFrontend;
    use mech_syntax::document::{AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot, parse_canonical_document};
    use std::path::Path;
    pub fn run(source: &Path, config: &Path, limits: &Path, destination: &Path) {
        let saved=config::SavedConfig::load(config).unwrap();
        let limits: NativeCompileLimits=serde_json::from_slice(&std::fs::read(limits).unwrap()).unwrap();
        let catalog=super::source_catalog();
        let text=std::fs::read_to_string(source).unwrap();
        let parsed=parse_canonical_document(TextSnapshot::new(DocumentId(0x50524f47), Revision(1), text).unwrap(), ParseConfig::default());
        assert!(parsed.is_strictly_clean(), "{:?}", parsed.diagnostics);
        let syntax=DocumentSyntax::cast(parsed.syntax()).unwrap();
        let artifact=CanonicalSourceFrontend.compile_document_with_catalog(&syntax,catalog.clone()).unwrap().compile_artifact().unwrap();
        let mut report=NativeCompilationReport::default();
        let result=emit_checked_compact_library_object(&artifact,&catalog,&saved.compiler,limits,source.file_stem().unwrap().to_str().unwrap(), Some(&mut report));
        println!("{}", report.json(&serde_json::Value::Null));
        match result {
            Ok(object) => {
                std::fs::write(destination, object.object_bytes()).unwrap();
                println!("{}", serde_json::json!({
                    "symbol": object.module_symbol(),
                    "fixed_work": object.contract().fixed_work(),
                    "stack": object.contract().native_stack_bytes(),
                }));
                eprintln!("emitted {} bytes",object.object_bytes().len());
            },
            Err(error) => { eprintln!("{error:?}"); std::process::exit(1); }
        }
    }
}
pub fn source_catalog() -> std::sync::Arc<mech_core::FunctionCatalog> {
    static CATALOG: std::sync::OnceLock<std::sync::Arc<mech_core::FunctionCatalog>> = std::sync::OnceLock::new();
    CATALOG.get_or_init(|| {
        let mut catalog=mech_core::FunctionCatalogBuilder::new();
        mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
        mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
        mech_engine::install_intrinsic_source(&mut catalog).unwrap();
        std::sync::Arc::new(catalog.build().unwrap())
    }).clone()
}
fn main() {
    let args=std::env::args().skip(1).collect::<Vec<_>>();
    let [source,config,limits,destination]=args.as_slice() else { panic!("source configuration limits destination") };
    build_compact::run(source.as_ref(),config.as_ref(),limits.as_ref(),destination.as_ref());
}
