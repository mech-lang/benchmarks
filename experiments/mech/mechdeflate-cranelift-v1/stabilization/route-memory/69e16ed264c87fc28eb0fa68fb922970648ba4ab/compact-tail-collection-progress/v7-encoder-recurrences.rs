use mech_engine::{CanonicalSourceFrontend, decode_program_artifact_bytecode_v1, encode_program_artifact_bytecode_v1};
use mech_engine::native_artifact::{NativeControlLoop, NativeIterationAction, NativeMatchAction, lower_native_program_artifact_with_definition_table_limit};
use mech_syntax::document::{AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot, parse_canonical_document};
#[path = "compiler/hosts/gpu/tests/fixtures/native/deflate_assembly.rs"]
mod assembly;
fn main() {
    let source = format!("{}deflate-compress-into(input<[u8]>, output<[u8]>)\n", assembly::COMPONENTS);
    let parsed = parse_canonical_document(TextSnapshot::new(DocumentId(0x50524f47), Revision(1), source).unwrap(), ParseConfig::default());
    assert!(parsed.is_strictly_clean());
    let syntax = DocumentSyntax::cast(parsed.syntax()).unwrap();
    let catalog = mech_stdlib::source_catalog();
    let original = CanonicalSourceFrontend.compile_document_with_catalog(&syntax, catalog.clone()).unwrap().compile_artifact().unwrap();
    let decoded = decode_program_artifact_bytecode_v1(&encode_program_artifact_bytecode_v1(&original).unwrap()).unwrap();
    let extract = |artifact| {
        let p = lower_native_program_artifact_with_definition_table_limit(artifact, &catalog, 256*1024*1024).unwrap();
        let facts = p.facts();
        let mut result = String::new();
        for id in [55,202] {
            let NativeControlLoop::Tail(tail) = &p.iterations()[id] else { panic!() };
            result.push_str(&format!("Tail {id} {tail:#?}\n"));
        }
        let mut selected: Vec<_> = (27908..27954).collect();
        selected.extend([10516, 10520, 46183, 7642]);
        for site in selected {
            let block = &p.blocks()[site];
            result.push_str(&format!("{site} loc={:?} scope={:?} action={:?} end={:?}\n",
                block.origin(),block.iteration(),block.action(),block.terminator()));
            if let NativeIterationAction::Scalar(NativeMatchAction::Primitive {operands, ..}) = block.action() {
                for &v in operands.iter() {
                    if let Some(c) = p.constants().iter().find(|c| c.value()==v) {
                        result.push_str(&format!("  constant {} {:?}\n", v.get(), c.constant().data()));
                    } else if matches!(site,10516 | 27916) {
                        result.push_str(&format!("  reaching definitions {} {:?}\n",v.get(),facts.definition_sites(v.get()).unwrap()));
                    }
                }
            }
        }
        result
    };
    let first=extract(&original);
    assert_eq!(first,extract(&decoded));
    println!("source and decoded canonical recurrence excerpts match\n{first}");
}
