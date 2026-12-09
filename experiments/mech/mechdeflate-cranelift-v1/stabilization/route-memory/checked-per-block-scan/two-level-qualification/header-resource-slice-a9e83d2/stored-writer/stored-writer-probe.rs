#![allow(dead_code)]
mod native_artifact {
    #[derive(Clone, Copy, Debug, Eq, PartialEq)]
    pub enum CompactPortKind {
        U8,
        U16Row,
        U32Row,
        U64Row,
    }
    impl CompactPortKind {
        pub fn element_bytes(self) -> Option<u64> {
            Some(match self {
                Self::U8 => 1,
                Self::U16Row => 2,
                Self::U32Row => 4,
                Self::U64Row => 8,
            })
        }
    }
    pub mod program {
        pub mod compact_invocation {
            pub struct CompactInput<'a> {
                payload: &'a [u64],
            }
            #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact_invocation/collection_work.rs"]
            pub mod collection_work;
        }
        pub mod prepare {
            #[path = "$MECH/hosts/gpu/src/native_artifact/program/prepare/collection_progress.rs"]
            pub mod collection_progress;
        }
        pub mod checked_entry {
            pub mod nested_table {
                use crate::native_artifact::CompactPortKind;
                use mech_engine::native_artifact::{
                    NativeCollectionPrimitive as Primitive, NativeControlLoop as Loop,
                    NativeIterationAction as Action, NativeIterationTerminator as Term,
                    NativeMatchAction as Scalar, NativeMatchTerminator as Branch,
                    NativeMatchValue as Value, NativeProgramFacts as Facts,
                    NativeProgramReadRole as Read, NativeScalarKind as Kind, NativeScalarOp as Op,
                    NativeTailLoop as Tail,
                };
                use serde::Serialize;
                use std::collections::{BTreeMap, BTreeSet};
                mod admission {
                    use mech_core::{IntegerWidth, SchemaBody};
                    pub(super) fn bytes(body: &SchemaBody) -> bool {
                        matches!(body, SchemaBody::Matrix { element, dimensions } if **element == SchemaBody::UnsignedInteger(IntegerWidth::W8) && dimensions.len() == 2)
                    }
                }
                // The stored writer does not use the collection builder path.
                mod collection {
                    use super::*;
                    pub(super) fn verify_builder(
                        _: &mech_engine::native_artifact::NativeProgramArtifactPlan,
                        _: u32,
                    ) -> Result<CompactPortKind, ()> {
                        Err(())
                    }
                }
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/shapes.rs"]
                mod shapes;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/stored_writer.rs"]
                mod stored_writer;
                mod huffman_tree {
                    use super::*;
                    use shapes::Site;
                    pub(super) fn scalar<'p>(
                        shape: &Shape<'_, 'p>,
                        value: Value,
                        op: Op,
                        at: Site,
                    ) -> Option<&'p [Value]> {
                        let (site, args) = shape.primitive(value, op)?;
                        shape.definition_precedes(site, at).then_some(args)
                    }
                    pub(super) fn binary(
                        shape: &Shape<'_, '_>,
                        value: Value,
                        op: Op,
                        at: Site,
                    ) -> Option<[Value; 2]> {
                        scalar(shape, value, op, at)?.try_into().ok()
                    }
                }
                use shapes::Shape;
                type Missing = (u32, &'static str);
                const PROGRESS: &str = "progress";
                const WRITE: &str = "write";
                const OWNER: &str = "owner";
                const READ: &str = "read";
                pub fn probe(
                    plan: &mech_engine::native_artifact::NativeProgramArtifactPlan,
                ) -> serde_json::Value {
                    let facts = plan.facts();
                    let (frames, _) = facts.buffer_frame_owner_layouts().unwrap();
                    let shape = Shape::new(&facts, Some(&frames));
                    serde_json::to_value(stored_writer::derive(&shape)).unwrap()
                }
            }
        }
    }
}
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
        println!(
            "proof {form} {}",
            native_artifact::program::checked_entry::nested_table::probe(&plan)
        );
    }
}
