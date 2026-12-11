
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import sys
import time

base = Path(__file__).parent
out = base / "prepared-packets-live"
out.mkdir()
gpu_tree = out / "gpu"
shutil.copytree("hosts/gpu/src", gpu_tree / "src")
emit = gpu_tree / "src/native_artifact/program/compact/emit.rs"
code = emit.read_text()
needle = "                // Source location is needed only after a reached operation fails.\n"
assert code.count(needle) == 1
code = code.replace(needle, """                if route_locations && !shared.checked && worker.is_none() && site == 26130 {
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
                    let cold = b.create_block();
                    let resume = b.create_block();
                    let loaded = b.create_block();
                    let size = words.read(&mut b, input + 1);
                    let large = b.ins().icmp_imm(
                        cranelift_codegen::ir::condcodes::IntCC::UnsignedGreaterThan, size, 1 << 20,
                    );
                    b.ins().brif(large, cold, &[], resume, &[]);
                    b.switch_to_block(cold);
                    let loan = [
                        input, input + 1, through, position, begin, limit, floor,
                        tokens, tokens + 1, tokens + 2, tokens + 5,
                        tally, tally + 1, tally + 2, tally + 5, observations,
                    ];
                    let packet = b.create_sized_stack_slot(cranelift_codegen::ir::StackSlotData::new(
                        cranelift_codegen::ir::StackSlotKind::ExplicitSlot,
                        (loan.len() * 8) as u32,
                        3,
                    ));
                    let response = b.create_sized_stack_slot(cranelift_codegen::ir::StackSlotData::new(
                        cranelift_codegen::ir::StackSlotKind::ExplicitSlot, 24, 3,
                    ));
                    for (at, slot) in loan.into_iter().enumerate() {
                        let value = words.read(&mut b, slot);
                        b.ins().stack_store(value, packet, offset(at)?);
                    }
                    let packet = b.ins().stack_addr(types::I64, packet, 0);
                    let ptr = b.ins().stack_addr(types::I64, response, 0);
                    let mut sig = module.make_signature();
                    sig.params.extend([AbiParam::new(types::I64); 2]);
                    sig.returns.push(AbiParam::new(types::I64));
                    let process = module.declare_function(
                        "mech_diagnostic_consume_grouped_matches", Linkage::Import, &sig,
                    ).map_err(backend)?;
                    let process = module.declare_func_in_func(process, b.func);
                    let call = b.ins().call(process, &[packet, ptr]);
                    let ok = b.inst_results(call)[0];
                    b.ins().brif(ok, loaded, &[], resume, &[]);
                    b.switch_to_block(loaded);
                    let at = b.ins().stack_load(types::I64, response, 0);
                    let count = b.ins().stack_load(types::I64, response, 8);
                    let seen = b.ins().stack_load(types::I64, response, 16);
                    for (slot, value) in [
                        (position, at), (tokens + 1, count), (tokens + 4, count), (observations, seen),
                    ] {
                        words.write(&mut b, slot, value);
                    }
                    b.ins().jump(resume, &[]);
                    b.switch_to_block(resume);
                }
""" + needle)
emit.write_text(code)
prior = base / "native-source-phase"
gpu = shlex.split((prior/"gpu.command").read_text())
gpu[-3] = str(gpu_tree/"src/lib.rs")
gpu[-1] = str(out/"libmech_gpu.rlib")
shutil.copytree(prior/"cli",out/"cli")
shutil.copy2(prior/"query.rs",out/"query.rs")
cli = shlex.split((prior/"frontier.command").read_text())
cli = [f"mech_gpu={gpu[-1]}" if a.startswith("mech_gpu=") else a for a in cli]
cli[-3] = str(out/"query.rs")
cli[-1] = str(out/"compiler")
source = shlex.split((prior/"source.command").read_text())
source[0] = cli[-1]
source[-2] = str(out)
env = {**os.environ, "CARGO_PKG_VERSION":"0.3.5",
       "CARGO_MANIFEST_DIR":str(Path.cwd()/"hosts/gpu"),
       "MECH_INLINE_OWNER_RECORDS":"12"}
for name, args in [("gpu",gpu),("frontier",cli),("source",source)]:
    (out/(name+".command")).write_text(shlex.join(args)+"\n")
    now = time.monotonic()
    with (out/(name+".log")).open("wb") as log:
        r = subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT)
    print(name,r.returncode,round(time.monotonic()-now,2),flush=True)
    if r.returncode:
        print((out/(name+".log")).read_text()[-2700:])
        sys.exit(r.returncode)
