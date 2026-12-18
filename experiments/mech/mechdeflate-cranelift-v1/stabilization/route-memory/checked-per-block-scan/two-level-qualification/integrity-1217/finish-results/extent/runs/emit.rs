// Development driver for the production checked emitter. The profile and limits
// come from the already qualified build. Keep the CLI's configuration reader.
use std::{path::PathBuf,fs};
use mech_engine::CanonicalSourceFrontend;
use mech_syntax::document::{AstNode,DocumentId,DocumentSyntax,ParseConfig,Revision,TextSnapshot,parse_canonical_document};
use mech_gpu::native_artifact::{NativeCompilationReport,NativeCompileLimits,emit_checked_compact_library_object};
fn build_error<T>(message:impl Into<String>)->mech_core::MResult<T> { panic!("{}",message.into()) }
mod saved {
    mod config {include!(concat!(env!("MB"),"/src/cli/commands/build_compact/config.rs"));}
    pub fn read(path:&std::path::Path)->mech_gpu::native_artifact::NativeCompilerConfiguration {
        let c=config::SavedConfig::load(path).unwrap();
        assert!(c.pins.is_empty());
        c.compiler
    }
}
fn emit(){
    let mut args=std::env::args_os().skip(1).map(PathBuf::from);
    let dir=args.next().unwrap();
    let out=args.next().unwrap();
    let mode=args.next().unwrap();
    let text=fs::read_to_string(dir.join("source.mec")).unwrap();
    let parsed=parse_canonical_document(TextSnapshot::new(DocumentId(0x50524f47),Revision(1),text.as_str()).unwrap(),ParseConfig::default());
    assert!(parsed.is_strictly_clean(),"{:?}",parsed.diagnostics);
    let syntax=DocumentSyntax::cast(parsed.syntax()).unwrap();
    let catalog=mech_stdlib::source_catalog();
    let product=CanonicalSourceFrontend.compile_document_with_catalog(&syntax,catalog.clone()).unwrap();
    let orig=product.compile_artifact().unwrap();
    let art=if mode.as_os_str()=="decoded" {
        mech_engine::decode_program_artifact_bytecode_v1(&mech_engine::encode_program_artifact_bytecode_v1(&orig).unwrap()).unwrap()
    }else{assert!(mode.as_os_str()=="source");orig};
    let config=saved::read(&dir.join("compiler.mcfg"));
    let limits:NativeCompileLimits=serde_json::from_slice(&fs::read(dir.join("native-compile-limits.json")).unwrap()).unwrap();
    let mut report=NativeCompilationReport::default();
    let result=emit_checked_compact_library_object(&art,&catalog,&config,limits,"mechdeflate_l6",Some(&mut report));
    fs::write(out.with_extension("json"),serde_json::to_vec(&report.json(&serde_json::Value::Null)).unwrap()).unwrap();
    let obj=result.unwrap();
    fs::write(out,obj.object_bytes()).unwrap();
}
fn main(){std::thread::Builder::new().stack_size(64<<20).spawn(emit).unwrap().join().unwrap();}
