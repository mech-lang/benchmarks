
mod cfg_cleanup {
    pub mod word_ranges {
        use cranelift_codegen::ir::{Function, InstructionData as Data, Opcode as Op, Value, ValueDef};
        use cranelift_codegen::ir::condcodes::IntCC;
        #[derive(Clone, Copy, Debug, Eq, PartialEq)]
        pub struct Range(pub u64,pub u64);
        fn word_mask(function: &Function, value: Value) -> Option<u64> {
    let ty = function.dfg.value_type(value);
    (ty.is_int() && !ty.is_vector() && ty.bits() > 0 && ty.bits() <= 64)
        .then(|| u64::MAX >> (64 - ty.bits()))
}

pub(super) fn literal(function: &Function, value: Value) -> Option<u64> {
    let value = function.dfg.resolve_aliases(value);
    let ValueDef::Result(inst, 0) = function.dfg.value_def(value) else {
        return None;
    };
    let Data::UnaryImm {
        opcode: Op::Iconst,
        imm,
    } = function.dfg.insts[inst]
    else {
        return None;
    };
    Some(imm.bits() as u64 & word_mask(function, value)?)
}

/// Normalize integer addition modulo the word width. Callers use I64 words.
pub(super) fn constant_offset(f: &Function, mut value: Value) -> (Value, u64) {
    let mut offset = 0u64;
    loop {
        value = f.dfg.resolve_aliases(value);
        let step = match f.dfg.value_def(value) {
            ValueDef::Result(inst, 0) => match f.dfg.insts[inst] {
                Data::BinaryImm64 {
                    opcode: Op::IaddImm,
                    arg,
                    imm,
                } => Some((arg, imm.bits() as u64)),
                Data::Binary {
                    opcode: Op::Iadd,
                    args: [left, right],
                } => literal(f, right)
                    .map(|constant| (left, constant))
                    .or_else(|| literal(f, left).map(|constant| (right, constant))),
                _ => None,
            },
            _ => None,
        };
        let Some((next, constant)) = step else {
            return (value, offset);
        };
        offset = offset.wrapping_add(constant);
        value = next;
    }
}


        pub(super) fn compare(cc: IntCC, a: Range, b: Range) -> Option<bool> {
    use IntCC::*;
    match cc {
        Equal | NotEqual => {
            let equal = if a.1 < b.0 || b.1 < a.0 {
                Some(false)
            } else if a.0 == a.1 && b.0 == b.1 {
                Some(a.0 == b.0)
            } else {
                None
            };
            equal.map(|v| if cc == Equal { v } else { !v })
        }
        UnsignedLessThan => {
            if a.1 < b.0 {
                Some(true)
            } else if a.0 >= b.1 {
                Some(false)
            } else {
                None
            }
        }
        UnsignedLessThanOrEqual => {
            if a.1 <= b.0 {
                Some(true)
            } else if a.0 > b.1 {
                Some(false)
            } else {
                None
            }
        }
        UnsignedGreaterThan => compare(UnsignedLessThan, b, a),
        UnsignedGreaterThanOrEqual => compare(UnsignedLessThanOrEqual, b, a),
        // Signed/float interpretations never inherit unsigned source facts.
        _ => None,
    }
}


    }
    pub mod current_predicates {
        pub mod relations {
            #[path = "/private/tmp/mechdeflate-quick-20261211/native-bit-extract-trial/source/hosts/gpu/src/native_artifact/program/codegen/cfg_cleanup/current_predicates/relations/biased_bounds.rs"]
            mod biased_bounds;
            use cranelift_codegen::ir::{Function,Value};
            use super::super::word_ranges::Range;
            use biased_bounds::Comparison;
            pub fn compare_instructions(f: &Function, yes: Value, count: Value, other: Value,
                wrap: Value, signed: Value, shift: Value) {
                let test = |v| Comparison::of(f,f.dfg.value_def(v).unwrap_inst()).unwrap();
                let original = test(yes);
                let proven = original.admitted_source(true).unwrap();
                assert_eq!(proven, Range(3,258));
                assert!(original.admitted_source(false).is_none());
                assert_eq!(test(count).source, original.source);
                assert_eq!(test(count).outcome(proven), Some(true));
                assert_ne!(test(other).source, original.source);
                assert!(test(wrap).admitted_source(true).is_none());
                assert!(test(signed).admitted_source(true).is_none());
                assert!(test(shift).outcome(proven).is_none());
                for length in (0..=65535u64).chain(u64::MAX-255..=u64::MAX) {
                    if length.wrapping_sub(3) <= 255 {
                        assert!((3..=258).contains(&length));
                        assert!(length.wrapping_sub(2) < 65536);
                    }
                }
            }
        }
    }
}

#[test]
fn proves_the_packed_match_count_and_declines_wrapping_intervals() {
    use cranelift_codegen::ir::{AbiParam, Function, InstBuilder, types, condcodes::IntCC};
    use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext};
    use self::cfg_cleanup::current_predicates::relations::compare_instructions;

    let mut function = Function::new();
    function.signature.params = vec![AbiParam::new(types::I64); 2];
    let mut state = FunctionBuilderContext::new();
    let (match_guard, count_check, other_check, wrapped_guard, signed_guard, shifted_query) = {
        let mut b = FunctionBuilder::new(&mut function, &mut state);
        let entry = b.create_block();
        b.append_block_params_for_function_params(entry);
        b.switch_to_block(entry);
        let [length, other] = b.block_params(entry).try_into().unwrap();
        let m = b.ins().iadd_imm(length, -3);
        let g = b.ins().icmp_imm(IntCC::UnsignedLessThanOrEqual, m, 255);
        let two = b.ins().iconst(types::I64, 2);
        let stop = b.ins().isub(length, two);
        let count = b.ins().icmp_imm(IntCC::UnsignedLessThan, stop, 65536);
        let other_stop = b.ins().isub(other, two);
        let other_count = b.ins().icmp_imm(IntCC::UnsignedLessThan, other_stop, 65536);
        let adjusted = b.ins().iadd_imm(length, 10);
        let wrapped_guard = b.ins().icmp_imm(IntCC::UnsignedLessThan, adjusted, 20);
        let signed_guard = b.ins().icmp_imm(IntCC::SignedLessThan, m, 255);
        let shifted = b.ins().iadd_imm(length, -20);
        let shifted_query = b.ins().icmp_imm(IntCC::UnsignedLessThan, shifted, 65536);
        b.ins().return_(&[]);
        b.seal_all_blocks();
        b.finalize();
        (g, count, other_count, wrapped_guard, signed_guard, shifted_query)
    };
    compare_instructions(&function, match_guard, count_check, other_check, wrapped_guard, signed_guard, shifted_query);
}
