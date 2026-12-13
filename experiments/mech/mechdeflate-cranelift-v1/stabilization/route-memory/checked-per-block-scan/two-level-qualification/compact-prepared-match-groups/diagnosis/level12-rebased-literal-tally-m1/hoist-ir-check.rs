#![allow(dead_code)]
use cranelift_codegen::{Context, cursor::{Cursor, FuncCursor}, ir::{Block, Function, Inst, InstBuilder, InstructionData as Data, MemFlags, Opcode as Op, Value, ValueDef, types, condcodes::IntCC}};
use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext};
use cranelift_codegen::ir::AbiParam;
use cranelift_jit::{JITBuilder, JITModule};
use cranelift_module::{Linkage, Module, default_libcall_names};
use std::collections::BTreeMap;
#[derive(Clone, Copy)]
struct Group { header: Block, cursor: Value, end: Value, top: Value, nodes: Value }
struct View { array: usize, pointer_word: usize, length_word: usize, width: usize, literal: Option<u64> }
#[derive(Clone, Copy)]
enum Operand {
    Value(Value),
    Immediate(u64),
}

fn definition(f: &Function, value: Value) -> Option<Data> {
    let ValueDef::Result(inst, 0) = f.dfg.value_def(f.dfg.resolve_aliases(value)) else {
        return None;
    };
    Some(f.dfg.insts[inst])
}
fn rebase_single_cursor(context: &mut Context, group: Group) -> Option<Value> {
    enum Incoming {
        Position(Value),
        Advance(Operand),
    }

    let f = &context.func;
    let entry = f.layout.entry_block()?;
    let entry_end = f.layout.last_inst(entry)?;
    if entry == group.header
        || [group.end, group.top, group.nodes]
            .into_iter()
            .any(
                |value| match f.dfg.value_def(f.dfg.resolve_aliases(value)) {
                    ValueDef::Result(inst, _) => {
                        f.layout.inst_block(inst) != Some(entry) || inst == entry_end
                    }
                    ValueDef::Param(block, _) => block != entry,
                    ValueDef::Union(..) => true,
                },
            )
    {
        return None;
    }
    let mut incoming = Vec::new();
    for edge in context.cfg.pred_iter(group.header) {
        let inst = edge.inst;
        let calls = match &f.dfg.insts[inst] {
            Data::Jump { destination, .. } => core::slice::from_ref(destination),
            Data::Brif { blocks, .. } => blocks.as_slice(),
            _ => return None,
        };
        for (index, call) in calls.iter().enumerate() {
            if call.block(&f.dfg.value_lists) != group.header {
                continue;
            }
            let mut args = call.args(&f.dfg.value_lists);
            let value = f.dfg.resolve_aliases(args.next()?.as_value()?);
            if args.next().is_some() {
                return None;
            }
            let next = if value == group.cursor {
                Incoming::Advance(Operand::Immediate(0))
            } else {
                match definition(f, value) {
                    Some(Data::BinaryImm64 {
                        opcode: Op::IaddImm,
                        arg,
                        imm,
                    }) if f.dfg.resolve_aliases(arg) == group.cursor => {
                        Incoming::Advance(Operand::Immediate(imm.bits() as u64))
                    }
                    Some(Data::Binary {
                        opcode: Op::Iadd,
                        args,
                    }) => {
                        let [left, right] = args.map(|arg| f.dfg.resolve_aliases(arg));
                        match (left == group.cursor, right == group.cursor) {
                            (true, false) => Incoming::Advance(Operand::Value(right)),
                            (false, true) => Incoming::Advance(Operand::Value(left)),
                            _ => Incoming::Position(value),
                        }
                    }
                    _ => Incoming::Position(value),
                }
            };
            incoming.push((inst, index, next));
        }
    }
    let uses = f
        .layout
        .blocks()
        .flat_map(|block| f.layout.block_insts(block))
        .filter_map(|inst| {
            let aliases: Vec<_> = f
                .dfg
                .inst_values(inst)
                .filter(|&value| f.dfg.resolve_aliases(value) == group.cursor)
                .collect();
            (!aliases.is_empty()).then_some((inst, aliases))
        })
        .collect::<Vec<_>>();

    let mut c = FuncCursor::new(&mut context.func).at_inst(entry_end);
    let origin = c.ins().iadd_imm(group.end, -1);
    let bias = c.ins().isub(group.top, origin);
    let bytes = c.ins().ishl_imm(bias, 3);
    let base = c.ins().iadd(group.nodes, bytes);
    c.goto_first_inst(group.header);
    let position = c.ins().isub(origin, group.cursor);
    for (inst, aliases) in uses {
        c.func.dfg.map_inst_values(inst, |value| {
            if aliases.contains(&value) {
                position
            } else {
                value
            }
        });
    }
    for (inst, index, next) in incoming {
        c.goto_inst(inst);
        let next = match next {
            Incoming::Position(value) => c.ins().isub(origin, value),
            Incoming::Advance(Operand::Value(value)) => c.ins().isub(group.cursor, value),
            Incoming::Advance(Operand::Immediate(value)) => c
                .ins()
                .iadd_imm(group.cursor, (value as i64).wrapping_neg()),
        };
        let dfg = &mut c.func.dfg;
        let call = &mut dfg.insts[inst]
            .branch_destination_mut(&mut dfg.jump_tables, &mut dfg.exception_tables)[index];
        call.update_args(&mut dfg.value_lists, |_| next.into());
    }
    Some(base)
}
type Run = unsafe extern "C" fn(u64, *const u64, *mut u64) -> u64;
type Fixture = (
    Context,
    Block,
    BTreeMap<Value, (Inst, usize)>,
    Vec<View>,
    Vec<View>,
);

fn fixture(module: &JITModule, shift: u32, key_mask: u32) -> Fixture {
    let mut ctx = module.make_context();
    ctx.func.signature.params = vec![AbiParam::new(types::I64); 3];
    ctx.func.signature.returns = vec![AbiParam::new(types::I64); 2];
    let mut fc = FunctionBuilderContext::new();
    let mut b = FunctionBuilder::new(&mut ctx.func, &mut fc);
    let [
        entry,
        header,
        body,
        yes,
        no,
        join,
        selected,
        update,
        skip,
        done,
        error,
    ] = [(); 11].map(|()| b.create_block());
    b.append_block_params_for_function_params(entry);
    let at = b.append_block_param(header, types::I64);
    let raw = b.append_block_param(join, types::I64);
    b.switch_to_block(entry);
    let packet = b.block_params(entry)[1];
    let mut loads = BTreeMap::new();
    let fields: [Value; 7] = core::array::from_fn(|word| {
        let value = b
            .ins()
            .load(types::I64, MemFlags::new(), packet, (word * 8) as i32);
        loads.insert(value, (b.func.dfg.value_def(value).unwrap_inst(), word));
        value
    });
    let [nodes, node_len, bins, bin_len, top, end, start] = fields;
    b.ins().jump(header, &[start.into()]);
    b.switch_to_block(header);
    let finished = b.ins().icmp(IntCC::Equal, at, end);
    b.ins().brif(finished, done, &[], body, &[]);
    b.switch_to_block(body);
    let ordinal = b.ins().isub(top, at);
    let readable = b.ins().icmp(IntCC::UnsignedLessThan, ordinal, node_len);
    b.ins().brif(readable, yes, &[], no, &[]);
    b.switch_to_block(yes);
    let offset = b.ins().ishl_imm(ordinal, 3);
    let address = b.ins().iadd(nodes, offset);
    let word = b.ins().load(types::I64, MemFlags::new(), address, 0);
    b.ins().jump(join, &[word.into()]);
    b.switch_to_block(no);
    let zero = b.ins().iconst(types::I64, 0);
    b.ins().jump(join, &[zero.into()]);
    b.switch_to_block(join);
    let high = b.ins().ushr_imm(raw, 32);
    let packed = b.ins().band_imm(high, u32::MAX as i64);
    let length = b.ins().band_imm(packed, 0x1ff);
    let literal = b.ins().icmp_imm(IntCC::Equal, length, 1);
    b.ins().brif(literal, selected, &[], skip, &[]);
    b.switch_to_block(selected);
    let shifted = b.ins().ushr_imm(packed, i64::from(shift));
    let key = b.ins().band_imm(shifted, i64::from(key_mask));
    let fits = b.ins().icmp(IntCC::UnsignedLessThan, key, bin_len);
    b.ins().brif(fits, update, &[], error, &[]);
    b.switch_to_block(update);
    let offset = b.ins().ishl_imm(key, 2);
    let address = b.ins().iadd(bins, offset);
    let count = b.ins().uload32(MemFlags::new(), address, 0);
    let sum = b.ins().iadd_imm(count, 1);
    let wrapped = b.ins().band_imm(sum, u32::MAX as i64);
    let value = b.ins().ireduce(types::I32, wrapped);
    b.ins().store(MemFlags::new(), value, address, 0);
    let next = b.ins().iadd_imm(at, 1);
    b.ins().jump(header, &[next.into()]);
    b.switch_to_block(skip);
    let next = b.ins().iadd_imm(at, 1);
    b.ins().jump(header, &[next.into()]);
    for (block, status) in [(done, 0), (error, 1)] {
        b.switch_to_block(block);
        let status = b.ins().iconst(types::I64, status);
        b.ins().return_(&[status, at]);
    }
    b.seal_all_blocks();
    b.finalize();
    let view = |array, pointer_word, width| View {
        array,
        pointer_word,
        length_word: pointer_word + 1,
        width,
        literal: None,
    };
    (ctx, header, loads, vec![view(0, 0, 8)], vec![view(1, 2, 4)])
}
fn compile(shift: u32, key_mask: u32, rebased: bool) -> (JITModule, Run) {
    let mut module = JITModule::new(
        JITBuilder::with_flags(
            &[("opt_level", "speed"), ("regalloc_checker", "true")],
            default_libcall_names(),
        )
        .unwrap(),
    );
    let (mut ctx, header, loads, _nodes, _bins) = fixture(&module, shift, key_mask);
    if rebased {
        let fixed = |word| *loads.iter().find(|(_, (_, index))| *index == word).unwrap().0;
        let group = Group {
            header,
            cursor: ctx.func.dfg.block_params(header)[0],
            nodes: fixed(0),
            top: fixed(4),
            end: fixed(5),
        };
        ctx.compute_cfg();
        ctx.compute_domtree();
        let base = rebase_single_cursor(&mut ctx, group).expect("rebased admitted node view");
        let node_len = fixed(1);
        let f = &mut ctx.func;
        let join = f.layout.blocks().nth(5).expect("fixture read join");
        let boundary = f.layout.last_inst(group.header).expect("fixture loop boundary");
        let original_branch = f.dfg.insts[boundary];
        let original = f.dfg.make_inst(original_branch);
        let slow = f.dfg.make_block();
        f.layout.append_block(slow);
        f.layout.append_inst(original,slow);
        let direct = f.dfg.make_block();
        f.layout.append_block(direct);
        let mut c = FuncCursor::new(f).at_inst(boundary);
        let within = c.ins().icmp(IntCC::UnsignedLessThan, group.cursor, group.end);
        let top_valid = c.ins().icmp(IntCC::UnsignedLessThan, group.top, node_len);
        let last = c.ins().iadd_imm(group.end, -1);
        let lower_valid = c.ins().icmp(IntCC::UnsignedGreaterThanOrEqual, group.top, last);
        let extent = c.ins().band(top_valid, lower_valid);
        let allowed = c.ins().band(within, extent);
        c.func.dfg.replace(boundary).brif(allowed,direct,&[],slow,&[]);
        c.goto_bottom(direct);
        let offset = c.ins().ishl_imm(group.cursor, 3);
        let address = c.ins().iadd(base, offset);
        let raw = c.ins().load(types::I64, MemFlags::new().with_notrap(), address, 0);
        c.ins().jump(join, &[raw.into()]);
        c.func.aarch64_hoist_wide_load_bases = true;
        ctx.flowgraph();
        let mut check = ctx.clone_for_recompile();
        check.optimize(module.isa(), &mut cranelift_control::ControlPlane::default()).unwrap();
        let f = &check.func;
        let mut loop_analysis = cranelift_codegen::loop_analysis::LoopAnalysis::new();
        loop_analysis.compute(f, &check.cfg, &check.domtree);
        let mut checked = false;
        for block in f.layout.blocks() {
            for inst in f.layout.block_insts(block) {
                let Data::Load { opcode: Op::Load, arg, flags, .. } = f.dfg.insts[inst] else { continue };
                if flags != MemFlags::new().with_notrap() { continue }
                let lp = loop_analysis.innermost_loop(block).expect("checked wide load in the loop");
                let Some(Data::Binary { opcode: Op::Iadd, args }) = definition(f, arg) else { panic!("missing indexed address") };
                let invariant = args.iter().any(|&candidate| {
                    if !matches!(definition(f,candidate), Some(Data::Binary { opcode: Op::Iadd, .. })) { return false; }
                    let definition = f.dfg.value_def(candidate).inst().unwrap();
                    let owner = f.layout.inst_block(definition).unwrap();
                    !loop_analysis.is_in_loop(owner, lp)
                });
                assert!(invariant, "indexed base is computed before the loop:\n{}", f.display());
                checked = true;
            }
        }
        assert!(checked, "retained the checked wide load");
    }
    ctx.verify(module.isa()).unwrap();
    let id = module
        .declare_function("phase", Linkage::Local, &ctx.func.signature)
        .unwrap();
    module.define_function(id, &mut ctx).unwrap();
    // Adapt two native return words explicitly, keeping the Rust ABI scalar.
    let mut wrapper = module.make_context();
    wrapper.func.signature.params = vec![AbiParam::new(types::I64); 3];
    wrapper.func.signature.returns = vec![AbiParam::new(types::I64)];
    let call = module.declare_func_in_func(id, &mut wrapper.func);
    let mut fc = FunctionBuilderContext::new();
    let mut b = FunctionBuilder::new(&mut wrapper.func, &mut fc);
    let entry = b.create_block();
    b.append_block_params_for_function_params(entry);
    b.switch_to_block(entry);
    let args = b.block_params(entry).to_vec();
    let called = b.ins().call(call, &args);
    let result = b.inst_results(called).to_vec();
    b.ins().store(MemFlags::new(), result[1], args[2], 0);
    b.ins().return_(&[result[0]]);
    b.seal_all_blocks();
    b.finalize();
    let id = module
        .declare_function("entry", Linkage::Local, &wrapper.func.signature)
        .unwrap();
    module.define_function(id, &mut wrapper).unwrap();
    module.finalize_definitions().unwrap();
    // The wrapper's declared three-word ABI returns one word; the module stays live.
    let run = unsafe { core::mem::transmute::<*const u8, Run>(module.get_finalized_function(id)) };
    (module, run)
}
fn oracle(
    nodes: &[u64],
    bins: &mut [u32],
    top: u64,
    end: u64,
    mut at: u64,
    shift: u32,
    key_mask: u32,
) -> (u64, u64) {
    while at != end {
        let packed = nodes
            .get(top.wrapping_sub(at) as usize)
            .copied()
            .unwrap_or(0)
            >> 32;
        if packed & 0x1ff == 1 {
            let key = ((packed >> shift) & u64::from(key_mask)) as usize;
            let Some(count) = bins.get_mut(key) else {
                return (1, at);
            };
            *count = count.wrapping_add(1);
        }
        at = at.wrapping_add(1);
    }
    (0, at)
}

fn main() {
    let mut observations = 0;
    for shift in [0, 9, 31] {
        let (_old, old) = compile(shift, 255, false);
        let (_rebased, rebased) = compile(shift, 255, true);
        let nodes: Vec<_> = (0..96u64).map(|i| {
            let key = if i % 4 == 0 { 17 } else { (i * 197 + 3) & 255 };
            let tag = if i % 7 == 0 { i % 3 } else { 1 };
            ((0xff00_0000 | key << 9 | tag) << 32) | (i * 0xabcdef01 & u32::MAX as u64)
        }).collect();
        for len in [0, 1, 3, 15, 16, 32, 63, 96] {
            for (start, end) in [(0,0),(0,1),(0,2),(0,17),(0,96),(2,39),(u64::MAX-7,9),(u64::MAX-20,u64::MAX)] {
                for top in [0, 3, 15, 63, 95, u64::MAX] {
                    for cells in [0, 1, 17, 255, 256] {
                        let mut expected = vec![u32::MAX - 1; cells];
                        let status = oracle(&nodes[..len], &mut expected, top, end, start, shift, 255);
                        for actor in [old,rebased] {
                            let mut actual = vec![u32::MAX - 1; cells+2];
                            let packet = [nodes.as_ptr() as u64,len as u64,actual[1..].as_mut_ptr() as u64,cells as u64,top,end,start];
                            let mut at=0;
                            let value=unsafe{ actor(0,packet.as_ptr(),&mut at) };
                            assert_eq!((value,at),status);
                            assert_eq!(&actual[1..cells+1], &expected);
                            assert_eq!(actual[0],u32::MAX-1);
                            assert_eq!(actual[cells+1],u32::MAX-1);
                            observations+=1;
                        }
                    }
                }
            }
        }
    }
    println!("{observations} native observations matched the independent tally and preserved adjacent storage.");
}
