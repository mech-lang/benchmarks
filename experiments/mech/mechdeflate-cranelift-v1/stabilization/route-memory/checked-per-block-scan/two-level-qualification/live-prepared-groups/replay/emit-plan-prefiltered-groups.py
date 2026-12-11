
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import sys
import time

base = Path(__file__).parent
prior = base / "prepared-packets-live"
out = base / "prepared-packets-prefilter"
out.mkdir()
tree = out / "gpu"
shutil.copytree(prior/"gpu/src",tree/"src")
emit = tree/"src/native_artifact/program/compact/emit.rs"
code = emit.read_text()
anchor = "            eprintln!(\"compact-stage: source CFG\");"
assert code.count(anchor) == 1
code = code.replace(anchor, """            let match_index = (route_locations && !shared.checked && worker.is_none()).then(|| {
                b.create_sized_stack_slot(cranelift_codegen::ir::StackSlotData::new(
                    cranelift_codegen::ir::StackSlotKind::ExplicitSlot, 16, 3,
                ))
            });
""" + anchor)
start = code.index("                if route_locations && !shared.checked && worker.is_none() && site == 26130 {")
stop = code.index("                    let loan = [",start)
body = """                if let Some(index_state) = match_index && site == 26129 {
                    let mech_engine::native_artifact::NativeControlLoop::Tail(tail) = &plan.iterations()[280] else {
                        unreachable!("expected the pinned prepared scan start")
                    };
                    assert_eq!(tail.initialize() as usize, site);
                    let seed = tail.seed().get();
                    let base = layout.slot(seed);
                    let slot = |field| -> Result<usize, NativeCompileError> {
                        Ok(base + layout.ty(seed).at_path(&[field])?.0)
                    };
                    let raw = slot(0)?;
                    let through = words.read(&mut b, slot(3)?);
                    let position = words.read(&mut b, slot(7)?);
                    let floor = words.read(&mut b, slot(11)?);
                    let data = words.read(&mut b, raw);
                    let length = words.read(&mut b, raw + 1);
                    let call_block = b.create_block();
                    let ready = b.create_block();
                    let index = b.append_block_param(ready, types::I64);
                    let active = b.ins().icmp_imm(
                        cranelift_codegen::ir::condcodes::IntCC::UnsignedGreaterThan, length, 1 << 20,
                    );
                    b.ins().brif(active,call_block,&[],ready,&[zero.into()]);
                    b.switch_to_block(call_block);
                    let mut sig = module.make_signature();
                    sig.params.extend([AbiParam::new(types::I64); 5]);
                    sig.returns.push(AbiParam::new(types::I64));
                    let probe = module.declare_function(
                        "mech_diagnostic_pin_match_page", Linkage::Import, &sig,
                    ).map_err(backend)?;
                    let probe = module.declare_func_in_func(probe, b.func);
                    let call = b.ins().call(probe, &[data,length,through,position,floor]);
                    let pinned = b.inst_results(call)[0];
                    b.ins().jump(ready,&[pinned.into()]);
                    b.switch_to_block(ready);
                    b.ins().stack_store(index,index_state,0);
                    b.ins().stack_store(through,index_state,8);
                }
                if let Some(index_state) = match_index && site == 26130 {
                    let mech_engine::native_artifact::NativeControlLoop::Tail(tail) = &plan.iterations()[280] else {
                        unreachable!("expected the pinned prepared scan in the diagnostic plan")
                    };
                    assert_eq!(tail.header() as usize, site);
                    let carrier = tail.carrier().get();
                    let base = layout.slot(carrier);
                    let slot = |field| -> Result<usize, NativeCompileError> {
                        Ok(base + layout.ty(carrier).at_path(&[field])?.0)
                    };
                    let input = slot(0)?;
                    let through = slot(3)?;
                    let tokens = slot(4)?;
                    let tally = slot(5)?;
                    let observations = slot(6)?;
                    let position = slot(7)?;
                    let begin = slot(8)?;
                    let limit = slot(9)?;
                    let floor = slot(11)?;
                    let lookup = b.create_block();
                    let cold = b.create_block();
                    let resume = b.create_block();
                    let loaded = b.create_block();
                    let pointer = b.ins().stack_load(types::I64,index_state,0);
                    let pinned = b.ins().stack_load(types::I64,index_state,8);
                    let live_end = words.read(&mut b,through);
                    let at = words.read(&mut b,position);
                    let first = b.ins().iadd_imm(pinned,-16384);
                    let delta = b.ins().isub(at,first);
                    let same = b.ins().icmp(cranelift_codegen::ir::condcodes::IntCC::Equal,live_end,pinned);
                    let in_page = b.ins().icmp_imm(
                        cranelift_codegen::ir::condcodes::IntCC::UnsignedLessThan,delta,16384,
                    );
                    let ready = b.ins().band(same,in_page);
                    let ready = b.ins().band(pointer, b.ins().ineg(ready));
                    b.ins().brif(ready,lookup,&[],resume,&[]);
                    b.switch_to_block(lookup);
                    let byte_offset = b.ins().ishl_imm(delta,1);
                    let addr = b.ins().iadd(pointer,byte_offset);
                    let group = b.ins().load(types::I16,cranelift_codegen::ir::MemFlags::new(),addr,0);
                    b.ins().brif(group,cold,&[],resume,&[]);
                    b.switch_to_block(cold);
"""
body=body.replace(
    "                    let ready = b.ins().band(pointer, b.ins().ineg(ready));",
    """                    let has_pointer = b.ins().icmp_imm(
                        cranelift_codegen::ir::condcodes::IntCC::NotEqual, pointer, 0,
                    );
                    let ready = b.ins().band(ready,has_pointer);""")
code=code[:start]+body+code[stop:]
emit.write_text(code)
gpu=shlex.split((prior/"gpu.command").read_text())
gpu[-3]=str(tree/"src/lib.rs")
gpu[-1]=str(out/"libmech_gpu.rlib")
shutil.copytree(prior/"cli",out/"cli")
shutil.copy2(prior/"query.rs",out/"query.rs")
cli=shlex.split((prior/"frontier.command").read_text())
cli=[f"mech_gpu={gpu[-1]}" if a.startswith("mech_gpu=") else a for a in cli]
cli[-3]=str(out/"query.rs")
cli[-1]=str(out/"compiler")
source=shlex.split((prior/"source.command").read_text())
source[0]=str(out/"compiler")
source[-2]=str(out)
env={**os.environ,"CARGO_PKG_VERSION":"0.3.5",
    "CARGO_MANIFEST_DIR":str(Path.cwd()/"hosts/gpu"),"MECH_INLINE_OWNER_RECORDS":"12"}
for name,cmd in [("gpu",gpu),("frontier",cli),("source",source)]:
    (out/(name+".command")).write_text(shlex.join(cmd)+"\n")
    start=time.monotonic()
    with (out/(name+".log")).open("wb") as log:
        r=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
    print(name,r.returncode,round(time.monotonic()-start,2),flush=True)
    if r.returncode:
        print((out/(name+".log")).read_text()[-3000:])
        sys.exit(r.returncode)
