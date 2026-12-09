use mech_engine::CanonicalSourceFrontend;
use mech_syntax::document::{
    AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot,
    parse_canonical_document,
};

fn main() {
    let mut catalog = mech_core::FunctionCatalogBuilder::new();
    mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
    mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
    mech_engine::install_intrinsic_source(&mut catalog).unwrap();
    let catalog = std::sync::Arc::new(catalog.build().unwrap());
    let path = std::env::args().nth(1).unwrap();
    let source = std::fs::read_to_string(&path).unwrap();
    let parsed = parse_canonical_document(
        TextSnapshot::new(DocumentId(100), Revision(1), source).unwrap(),
        ParseConfig::default(),
    );
    assert!(
        parsed.is_strictly_clean(),
        "{path}: {:?}",
        parsed.diagnostics
    );
    let syntax = DocumentSyntax::cast(parsed.syntax()).unwrap();
    let original = CanonicalSourceFrontend
        .compile_document_with_catalog(&syntax, catalog.clone())
        .unwrap()
        .compile_artifact()
        .unwrap();
    let bytes = mech_engine::encode_program_artifact_bytecode_v1(&original).unwrap();
    let decoded = mech_engine::decode_program_artifact_bytecode_v1(&bytes).unwrap();
    for (form, artifact) in [("source", original), ("decoded", decoded)] {
        let plan = mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
            &artifact, &catalog, 67108864,
        ).unwrap();
        for id in [1usize, 4] {
            let lp = plan.iterations()[id].as_ref();
            for site in [lp.header() - 1, lp.header(), lp.header() + 1, lp.header() + 2, lp.header() + 3, lp.exit()] {
                let block = &plan.blocks()[site as usize];
                println!("{form}: {id}@{site} {:?} {:?}", block.action(), block.terminator());
            }
        }
    }
}
