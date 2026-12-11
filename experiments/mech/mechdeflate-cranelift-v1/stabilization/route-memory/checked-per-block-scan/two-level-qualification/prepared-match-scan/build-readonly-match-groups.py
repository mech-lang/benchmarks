from pathlib import Path
import shlex
import shutil
import subprocess
import sys

root = Path(__file__).parent
prior = root / "prepared-packets-whole-group"
out = root / "prepared-packets-readonly"
out.mkdir(exist_ok=True)
for name in ("packets.rs", "driver.rs"):
    shutil.copyfile(prior / name, out / name)
body = (prior / "windows.rs").read_text()
body = body.replace(
    "const SCRATCH_WORDS: usize = ROW / 2;",
    "const HISTORY_WORDS: usize = ROW / 2;\n"
    "const SCRATCH_WORDS: usize = HISTORY_WORDS + CHUNK / 3 + 1;",
)
body = body.replace("            let budget = budget.clone();\n            let task = move || produce(data, worker, shared, refill, words, &budget);",
    "            let task = move || produce(data, worker, shared, refill, words);")
body = body.replace(
    "fn produce(data: &[u8], worker: usize, shared: &Shared<'_>, refill: Fill, words: &mut [u64], budget: &ManagedMemoryBudget) {\n",
    "fn produce(data: &[u8], worker: usize, shared: &Shared<'_>, refill: Fill, words: &mut [u64]) {\n"
    "    let (words, tokens) = words.split_at_mut(HISTORY_WORDS);\n",
)
body = body.replace("prepare_page(data, heads, links, begin, through, budget, page)",
                    "prepare_page(data, links, begin, through, tokens, page)")
start = body.index("    fn mech_probe_prepared_phase(")
end = body.index("fn phase_floor(", start)
body = body[:start] + """    fn mech_compact_closed_v1(packet: *const u64, out: *mut u64) -> NativeStatus;
    fn mech_window_phase(heap: *mut c_void, packet: *const u64, out: *mut u64) -> NativeStatus;
}

fn row<T>(data: &[T]) -> View {
    let n = data.len() as u64;
    [data.as_ptr() as u64, n, n, 1, n, 0]
}

""" + body[end:]
start = body.index("fn prepare_page(")
end = body.index("#[derive(Default, Clone, Copy)]", start)
body = body[:start] + """fn prepare_page(
    data: &[u8], links: &[u16], begin: usize, through: usize, tokens: &mut [u64],
    page: &mut [u64],
) -> Option<()> {
    let input = &data[begin..through];
    let floor = phase_floor(input);
    let mut packet = [0; 15];
    packet[..6].copy_from_slice(&row(data));
    packet[6..12].copy_from_slice(&row(links));
    packet[13] = through as u64;
    packet[14] = floor - 1;
    let mut out = [0u64; 2];
    let stop = through - prepared_match_packets::GUARD;
    let mut position = begin;
    let mut used = 0;
    while position < stop {
        packet[12] = position as u64;
        // The read-only Mech entry has the exact borrowed input and current link bank.
        let status = unsafe { mech_compact_closed_v1(packet.as_ptr(), out.as_mut_ptr()) };
        if status.status != 0 {
            return None;
        }
        let [at, word] = out;
        let at = usize::try_from(at).ok()?;
        let width = usize::try_from(word >> 16).ok()?;
        let distance = word & 65535;
        if at >= stop || word == 0 || at.checked_add(width)? > stop {
            break;
        }
        if at < position || !(3..=258).contains(&width) || !(1..32768).contains(&distance) {
            return None;
        }
        *tokens.get_mut(used)? = ((at - begin) as u64) << 25 | distance << 9 | width as u64;
        used += 1;
        position = at + width;
    }
    prepared_match_packets::prepare(page, input, &tokens[..used], floor)?;
    Some(())
}

""" + body[end:]
body = body.replace("    Heap, NativeStatus, Owner, OwnerStorage, View, mech_compact_allocate,",
                    "    NativeStatus, Owner, View,")
(out / "windows.rs").write_text(body)
cmd = shlex.split((prior / "link.command").read_text())
cmd = [("-Clink-arg=" + sys.argv[1]) if arg == f"-Clink-arg={root}/native-source-phase/diagnostic.o" else arg for arg in cmd]
(out / "link.command").write_text(shlex.join(cmd) + "\n")
with (out / "link.log").open("wb") as log:
    r = subprocess.run(cmd, cwd=out, stdout=log, stderr=subprocess.STDOUT)
if r.returncode:
    print((out / "link.log").read_text()[-4000:])
    sys.exit(r.returncode)
