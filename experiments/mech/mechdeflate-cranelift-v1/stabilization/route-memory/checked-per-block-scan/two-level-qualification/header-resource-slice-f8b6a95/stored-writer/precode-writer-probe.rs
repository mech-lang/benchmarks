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
                    use super::{CompactPortKind, Kind};
                    use mech_core::{IntegerWidth as I, SchemaBody as Body};
                    pub(super) enum LayoutDomain {
                        Bytes,
                        UnsignedRows,
                    }
                    impl LayoutDomain {
                        pub(super) fn row(self, body: &Body) -> Option<CompactPortKind> {
                            let Body::Matrix {
                                element,
                                dimensions,
                            } = body
                            else {
                                return None;
                            };
                            if dimensions.len() != 2 {
                                return None;
                            }
                            Some(match (self, element.as_ref()) {
                                (_, Body::UnsignedInteger(I::W8)) => CompactPortKind::U8,
                                (Self::UnsignedRows, Body::UnsignedInteger(I::W16)) => {
                                    CompactPortKind::U16Row
                                }
                                (Self::UnsignedRows, Body::UnsignedInteger(I::W32)) => {
                                    CompactPortKind::U32Row
                                }
                                (Self::UnsignedRows, Body::UnsignedInteger(I::W64)) => {
                                    CompactPortKind::U64Row
                                }
                                _ => return None,
                            })
                        }
                    }
                    pub(super) fn bytes(body: &Body) -> bool {
                        LayoutDomain::Bytes.row(body).is_some()
                    }
                    pub(super) fn element(kind: CompactPortKind) -> Option<Kind> {
                        Some(match kind {
                            CompactPortKind::U8 => Kind::U8,
                            CompactPortKind::U16Row => Kind::U16,
                            CompactPortKind::U32Row => Kind::U32,
                            CompactPortKind::U64Row => Kind::U64,
                        })
                    }
                }
                mod collection {
                    use super::*;
                    use mech_engine::{ComprehensionKind, native_artifact::NativeCollectionResult};
                    pub(super) fn verify_builder(
                        plan: &mech_engine::native_artifact::NativeProgramArtifactPlan,
                        id: u32,
                    ) -> Result<CompactPortKind, ()> {
                        let definition = &plan.collections()[id as usize];
                        if !matches!(plan.blocks()[definition.begin() as usize].action(), Action::CollectionBegin { collection } if *collection == id)
                            || !matches!(plan.blocks()[definition.finish() as usize].action(), Action::CollectionFinish { collection } if *collection == id)
                            || definition.kind() != ComprehensionKind::Matrix
                            || !matches!(definition.result(), NativeCollectionResult::Materialized)
                        {
                            return Err(());
                        }
                        let Action::CollectionPush { collection, value } =
                            plan.blocks()[definition.push() as usize].action()
                        else {
                            return Err(());
                        };
                        if *collection != id {
                            return Err(());
                        }
                        let row = admission::LayoutDomain::UnsignedRows
                            .row(
                                plan.values()[definition.output().get() as usize]
                                    .definition()
                                    .body(),
                            )
                            .ok_or(())?;
                        (admission::element(row)
                            == plan.values()[value.get() as usize].scalar_kind())
                        .then_some(row)
                        .ok_or(())
                    }
                }
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/header_runs.rs"]
                mod header_runs;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/huffman_codes.rs"]
                mod huffman_codes;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/huffman_lengths.rs"]
                mod huffman_lengths;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/huffman_tree.rs"]
                mod huffman_tree;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/huffman_widths.rs"]
                mod huffman_widths;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/latest_write.rs"]
                mod latest_write;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/phase_gather.rs"]
                mod phase_gather;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/phase_sort.rs"]
                mod phase_sort;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/phases.rs"]
                mod phases;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/shapes.rs"]
                mod shapes;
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
                    let phases = phases::derive(&shape);
                    let gathered = phase_gather::derive(&shape, &phases);
                    let sorted = phase_sort::derive(&shape, &gathered);
                    let trees = huffman_tree::derive(&shape, &gathered, &sorted);
                    let lengths = huffman_lengths::derive(&shape, &phases, &trees);
                    let widths = huffman_widths::derive(&shape, &lengths, &phases);
                    let starts = huffman_codes::derive(&shape, &lengths, &phases);
                    let codes =
                        huffman_codes::canonical(&shape, &lengths, &starts, &widths, &phases);
                    let trims = huffman_codes::trim_suffixes(&shape, &phases);
                    let runs =
                        header_runs::derive(&shape, &phases, &codes, &trims, &gathered, &sorted);
                    serde_json::json!({"blocks": plan.blocks().len(), "runs": runs.keys().collect::<Vec<_>>(),
                        "certified_runs": runs.iter().filter_map(|(id, result)| result.is_ok().then_some(id)).collect::<Vec<_>>(),
                        "writers": header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths)})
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
