
#![allow(dead_code)]
mod native_artifact {
    mod iteration_abi {
        use mech_engine::native_artifact::NativeMatchOrigin;
#[derive(Clone, Copy, Debug, Eq, PartialEq, serde::Serialize, serde::Deserialize)]
pub(in crate::native_artifact) enum Progress {
    Normal,
    Initialize(u32),
    Header(u32),
    Latch(u32),
    Exit(u32),
}
#[derive(Clone, Copy, Debug, Eq, PartialEq, serde::Serialize)]
pub struct NativeIterationVisit {
    pub(in crate::native_artifact) origin: NativeMatchOrigin,
    pub(in crate::native_artifact) successors: [Option<u32>; 2],
    pub(in crate::native_artifact) iteration: Option<u32>,
    pub(in crate::native_artifact) progress: Progress,
    pub(in crate::native_artifact) complete: bool,
    pub(in crate::native_artifact) arithmetic: bool,
    pub(in crate::native_artifact) reject: bool,
    pub(in crate::native_artifact) integrity: bool,
    pub(in crate::native_artifact) work: u64,
}
impl NativeIterationVisit {
    pub const fn origin(&self) -> NativeMatchOrigin {
        self.origin
    }
    pub const fn successors(&self) -> [Option<u32>; 2] {
        self.successors
    }
    pub const fn iteration(&self) -> Option<u32> {
        self.iteration
    }
    pub const fn is_completion(&self) -> bool {
        self.complete
    }
    pub const fn work(&self) -> u64 {
        self.work
    }
}

    }
    #[repr(u64)]
    #[derive(Clone, Copy, Debug, Eq, PartialEq)]
    pub enum CompactPortKind { U8 = 5, U16Row, U32Row, U64Row }
    impl CompactPortKind {
        pub fn element_bytes(self) -> Option<u64> {
            Some(match self { Self::U8 => 1, Self::U16Row => 2, Self::U32Row => 4, Self::U64Row => 8 })
        }
    }
    pub mod program {
        pub mod compact_invocation {
            pub mod production_work {
                const MAX_NODES: usize = 2048;
                const NODE_BYTES: usize = 24;
                fn fixed_work(_:u64,_:bool,_:usize,selected:u64)->Option<u64>{Some(selected)}
                #[repr(u64)]
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(in crate::native_artifact::program) enum Op {
    Constant = 0,
    RowLength = 1,
    Add = 2,
    Multiply = 3,
    Minimum = 4,
    Maximum = 5,
    FloorDivide = 6,
    SaturatingSubtract = 7,
}

impl Op {
    fn decode(value: u64) -> Option<Self> {
        Some(match value {
            0 => Self::Constant,
            1 => Self::RowLength,
            2 => Self::Add,
            3 => Self::Multiply,
            4 => Self::Minimum,
            5 => Self::Maximum,
            6 => Self::FloorDivide,
            7 => Self::SaturatingSubtract,
            _ => return None,
        })
    }

    fn references(self) -> usize {
        match self {
            Self::Constant | Self::RowLength => 0,
            Self::FloorDivide | Self::SaturatingSubtract => 1,
            Self::Add | Self::Multiply | Self::Minimum | Self::Maximum => 2,
        }
    }

    fn evaluate(self, left: u64, right: u64) -> Option<u64> {
        match self {
            Self::Add => left.checked_add(right),
            Self::Multiply => left.checked_mul(right),
            Self::Minimum => Some(left.min(right)),
            Self::Maximum => Some(left.max(right)),
            Self::FloorDivide => left.checked_div(right),
            Self::SaturatingSubtract => Some(left.saturating_sub(right)),
            Self::Constant | Self::RowLength => None,
        }
    }
}


                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact_invocation/production_work_builder.rs"] mod builder;
                pub(in crate::native_artifact::program) use builder::{Expr,WorkDag};
            }
            pub mod collection_work { pub const fn range_maximum() -> u64 { i64::MAX as u64 } }
        }
        pub mod prepare {
            mod tail {
                pub const OVERHEAD: u64 = 512;
                pub const FIXED_OVERHEAD: u64 = 1024;
            }
            mod numeric_plan { pub enum Operation { Write {} }
                impl Operation { pub fn grows(&self) -> bool { panic!("unused in clipped proof") } }
            }
            #[path = "$MECH/hosts/gpu/src/native_artifact/program/prepare/numeric_phase/mod.rs"]
            pub mod numeric_phase;
            #[path = "$MECH/hosts/gpu/src/native_artifact/program/prepare/collection_progress.rs"]
            pub mod collection_progress;
        }
        pub mod compact {
        pub mod checked_entry {
            mod production_entry {
                use serde::Serialize;
                use crate::native_artifact::CompactPortKind as Kind;
                use crate::native_artifact::program::compact_invocation::production_work::Expr;
                use mech_engine::native_artifact::NativeMatchValue as Value;
/* ROW_TYPES */

            }

            pub mod nested_table {
                use crate::native_artifact::CompactPortKind;
                use serde::Serialize;
                use std::collections::{BTreeMap, BTreeSet};
                use mech_engine::native_artifact::{
                    NativeCollectionPrimitive as Primitive, NativeControlLoop as Loop,
                    NativeIterationAction as Action, NativeIterationTerminator as Term,
                    NativeMatchAction as Scalar, NativeMatchTerminator as Branch, NativeMatchValue as Value,
                    NativeProgramFacts as Facts, NativeProgramReadRole as Read, NativeScalarKind as Kind,
                    NativeScalarOp as Op, NativeTailLoop as Tail,
                };

                use mech_core::{SchemaBody as Body,IntegerWidth as I};
                mod admission {
                    use super::*;
                    use crate::native_artifact::CompactPortKind as Kind;
                    use mech_engine::native_artifact::NativeScalarKind;
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum LayoutDomain {
    Bytes,
    UnsignedRows,
}

impl LayoutDomain {
    pub fn row(self, body: &Body) -> Option<Kind> {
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
            (_, Body::UnsignedInteger(I::W8)) => Kind::U8,
            (Self::UnsignedRows, Body::UnsignedInteger(I::W16)) => Kind::U16Row,
            (Self::UnsignedRows, Body::UnsignedInteger(I::W32)) => Kind::U32Row,
            (Self::UnsignedRows, Body::UnsignedInteger(I::W64)) => Kind::U64Row,
            _ => return None,
        })
    }
}

pub(super) fn element(kind: Kind) -> Option<NativeScalarKind> {
    Some(match kind {
        Kind::U8 => NativeScalarKind::U8,
        Kind::U16Row => NativeScalarKind::U16,
        Kind::U32Row => NativeScalarKind::U32,
        Kind::U64Row => NativeScalarKind::U64,
        _ => return None,
    })
}

pub(super) fn bytes(body: &Body) -> bool {
    LayoutDomain::Bytes.row(body).is_some()
}


                }
                mod collection {
                    use super::*;
                    use mech_engine::{ComprehensionKind, native_artifact::NativeCollectionResult as ResultKind};
                    type NativeCompileError=&'static str;
                    fn refuse(_: &mech_engine::native_artifact::NativeProgramArtifactPlan, _:usize, reason:&'static str)->&'static str{reason}
                    fn builder_element(kind:ComprehensionKind, materialized:bool, result:&mech_core::Schema, yielded:Option<Kind>) -> Result<CompactPortKind, &'static str> {
                        let width=admission::LayoutDomain::UnsignedRows.row(result.body()).ok_or("row")?;
                        if kind != ComprehensionKind::Matrix || !materialized || admission::element(width) != yielded {
                            return Err("invalid builder");
                        }
                        Ok(width)
                    }
pub(super) fn verify_builder(
    plan: &mech_engine::native_artifact::NativeProgramArtifactPlan,
    id: u32,
) -> Result<CompactPortKind, NativeCompileError> {
    let definition = &plan.collections()[id as usize];
    let err = |site, reason| refuse(plan, site as usize, reason);
    let at = |site| &plan.blocks()[site as usize];
    let begin = definition.begin();
    let push = definition.push();
    let finish = definition.finish();
    if !matches!(at(begin).action(), Action::CollectionBegin { collection } if *collection == id)
        || !matches!(at(finish).action(), Action::CollectionFinish { collection } if *collection == id)
    {
        return Err(err(
            begin,
            "checked byte builder begin and finish must match the collection",
        ));
    }
    let Action::CollectionPush { collection, value } = at(push).action() else {
        return Err(err(
            push,
            "checked byte collection requires a U8 scalar push",
        ));
    };
    if *collection != id {
        return Err(err(push, "checked collection push names the wrong builder"));
    }
    builder_element(
        definition.kind(),
        matches!(definition.result(), ResultKind::Materialized),
        plan.values()[definition.output().get() as usize].definition(),
        plan.values()[value.get() as usize].scalar_kind(),
    )
    .map_err(|reason| err(push, reason))
}

                }
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/shapes.rs"] mod shapes;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/stored_writer.rs"] mod stored_writer;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/scanned_cursor.rs"] mod scanned_cursor;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/scan_length.rs"] mod scan_length;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/scan_rebase.rs"] mod scan_rebase;
                #[path = "$MECH/hosts/gpu/src/native_artifact/program/compact/checked_entry/nested_table/latest_write.rs"] mod latest_write;
                mod huffman_tree {
                    pub(super) fn scalar<'p>(shape: &super::Shape<'_, 'p>, value: super::Value, op: super::Op, at: super::shapes::Site) -> Option<&'p [super::Value]> {
                        let (site, args) = shape.primitive(value, op)?;
                        shape.definition_precedes(site, at).then_some(args)
                    }

                    use super::*;
                    use shapes::Site;
                    pub(super) fn binary(shape: &Shape<'_, '_>, value: Value, op: Op, at: Site) -> Option<[Value; 2]> {
                        let (site, args) = shape.primitive(value, op)?;
                        shape.definition_precedes(site, at).then_some(args)?.try_into().ok()
                    }
                }
                struct Fixed { result: Value, exit: u32, initializer: shapes::Initializer, row: Value, returned: Value, write: u32, work: FixedWork, selector_upper_bound: u64 }
                struct FixedWork { total_visits:u64, maximum_copy_bytes_per_write:u64 }
                enum Decision { Certified(Fixed), Refused(Missing) }
                mod tally { pub(super) struct Proof { pub visits:u64, pub write:u32, pub initializer: super::shapes::Initializer } }
                mod member_scopes {
                    #[derive(Clone, serde::Serialize)]
                    pub(super) struct Scope {
                        pub maximum:u64,
                        pub phase_visits:Option<Vec<u64>>,
                        pub aggregate_parent:Option<u32>,
                    }
                }
                struct ResourceMembers<'a> {
                    tables:&'a BTreeMap<u32,Decision>,
                    tallies:&'a BTreeMap<u32,Result<tally::Proof,Missing>>,
                    phase_scopes:&'a BTreeMap<u32,member_scopes::Scope>,
                }
                use shapes::Shape;
                type Missing = (u32, &'static str);
                const PROGRESS: &str = "progress";
                const WRITE: &str = "write";
                const OWNER: &str = "owner";
                const READ: &str = "read";
                pub fn probe(plan: &mech_engine::native_artifact::NativeProgramArtifactPlan) -> serde_json::Value {
                    let facts = plan.facts();
                    let (frames, _) = facts.buffer_frame_owner_layouts().unwrap();
                    let shape = Shape::new(&facts, Some(&frames));
                    let results=plan.iterations().iter().enumerate().filter_map(|(id,cycle)| {
                        let Loop::Tail(tail) = cycle else { return None };
                        let id=id as u32;
                        let step=scanned_cursor::Step::extract(&shape,id,tail)?;
                        Some((id, serde_json::json!({"reason":step.outstanding(),"inventory":step.resource_inventory(&facts,Some(&frames),id,&ResourceMembers { tables: &BTreeMap::new(), tallies: &BTreeMap::new(), phase_scopes: &BTreeMap::new() })})))
                    }).collect::<std::collections::BTreeMap<_,_>>();
                    serde_json::to_value(results).unwrap()
                }
            }
        }
    }
}
}
use mech_engine::CanonicalSourceFrontend;
use mech_engine::native_artifact::{NativeControlLoop, NativeIterationAction};
use mech_syntax::document::{AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot, parse_canonical_document};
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
    assert!(parsed.is_strictly_clean(), "{path}: {:?}", parsed.diagnostics);
    let syntax = DocumentSyntax::cast(parsed.syntax()).unwrap();
    let original = CanonicalSourceFrontend
        .compile_document_with_catalog(&syntax, catalog.clone())
        .unwrap().compile_artifact().unwrap();
    let bytes = mech_engine::encode_program_artifact_bytecode_v1(&original).unwrap();
    let decoded = mech_engine::decode_program_artifact_bytecode_v1(&bytes).unwrap();
    for (form, artifact) in [("source", original), ("decoded", decoded)] {
        let plan = mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
            &artifact, &catalog, 67108864,
        ).unwrap();
        println!("proof {form} {}", native_artifact::program::compact::checked_entry::nested_table::probe(&plan));
        let lo = std::env::args().nth(2).unwrap_or_default().parse::<usize>().unwrap_or(0);
        let hi = std::env::args().nth(3).unwrap_or_default().parse::<usize>().unwrap_or(plan.blocks().len());
        println!("{form}: inputs {:?}, exits {:?}", plan.inputs().iter().map(|port| port.value()).collect::<Vec<_>>(),plan.outputs().iter().map(|port| port.value()).collect::<Vec<_>>());
        for (id, cycle) in plan.iterations().iter().enumerate() {
            if let NativeControlLoop::Tail(tail) = cycle {
                println!("Tail {id}: header {} body {} init {} latch {} finish {} exit {} carrier {:?} seed {:?} next {:?} ret {:?} result {:?} parent {:?}", tail.header(), tail.body(), tail.initialize(), tail.latch(), tail.finish(), tail.exit(), tail.carrier(), tail.seed(), tail.next(), tail.returned(), tail.result(), tail.parent());
            }
        }
        for site in lo..hi {
            let row = &plan.blocks()[site];
            let action = match row.action() {
                NativeIterationAction::LibraryCall {template, operands, output} =>
                    format!("{:?} {operands:?} => {output:?}", template.primitive()),
                action => format!("{action:?}"),
            };
            println!("{site} {:?} {} {:?}", row.iteration(), action.replace("NativeMatchValue", ""), row.terminator());
        }
        for literal in plan.constants() {
            let v=literal.constant().data();
            if matches!(v, mech_core::ValueData::U64(_) | mech_core::ValueData::U8(_) | mech_core::ValueData::Bool(_)) {
                println!("literal {:?} {v:?}", literal.value());
            }
        }
    }
}
