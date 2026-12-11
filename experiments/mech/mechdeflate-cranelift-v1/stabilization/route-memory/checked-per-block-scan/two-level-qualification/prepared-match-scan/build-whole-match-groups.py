from pathlib import Path
import shlex
import subprocess
import sys

root = Path(__file__).parent
prior = root / "prepared-packets-subrange"
out = root / "prepared-packets-whole-group"
out.mkdir(exist_ok=True)
packets = (root / "prepared-match-subrange.rs").read_text()
first = packets.index("        let (words, updates_raw) = tail.split_at(n);")
last = packets.index("        let update = |i: usize|", first)
packets = packets[:first] + """        let (words, updates_raw) = tail.split_at(n);
        let (skip, take, reached, added) = if offset == first && n <= room && end < stop {
            // Publication established the complete token chain and its count.
            (0, n, end, seen)
        } else {
            let mut cursor = first;
            let mut observations = 0;
            let mut prefix = None;
            let mut included = None;
            for (ordinal, &token) in words.iter().enumerate() {
                if cursor == offset {
                    prefix = Some((ordinal, observations));
                }
                let matched = Match::read(token, cursor, end)?;
                observations += 1 + (matched.at - cursor) as u64;
                cursor = matched.at + matched.width;
                if let Some((skip, _)) = prefix
                    && ordinal - skip < room
                    && cursor < stop
                {
                    included = Some((ordinal + 1, cursor, observations));
                }
            }
            if cursor != end || seen != observations {
                return None;
            }
            let (skip, previous) = prefix?;
            let (take, reached, through) = included?;
            (skip, take, reached, through - previous)
        };
        let ready = &words[skip..take];
        let size = state.tokens.checked_add(ready.len())?;
        let finish = self.base.checked_add(reached)?;
        if finish.checked_sub(scan.begin)? > (u64::MAX >> TOKEN_SHIFT) as usize {
            return None;
        }
        let observations = state.observations.checked_add(added)?;
""" + packets[last:]
old = """        for (slot, &token) in tokens[state.tokens..size].iter_mut().zip(ready) {
            let at = self.base + ((token >> TOKEN_SHIFT) as usize);
            slot.write((((at - scan.begin) as u64) << TOKEN_SHIFT) | (token & MATCH_MASK));
        }"""
new = """        // Rebasing the high field by a constant leaves both match fields untouched.
        let base = (self.base as u64).wrapping_sub(scan.begin as u64) << TOKEN_SHIFT;
        for (slot, &token) in tokens[state.tokens..size].iter_mut().zip(ready) {
            slot.write(token.wrapping_add(base));
        }"""
assert packets.count(old) == 1
(out / "packets.rs").write_text(packets.replace(old, new).replace(
    "const MATCH_MASK: u64 = (1 << TOKEN_SHIFT) - 1;\n", ""
))
(out / "windows.rs").write_bytes((prior / "windows.rs").read_bytes())
(out / "driver.rs").write_text((prior / "driver.rs").read_text().replace(
    "../prepared-match-subrange.rs", "packets.rs"
))
cmd = shlex.split((prior / "link.command").read_text())
(out / "link.command").write_text(shlex.join(cmd) + "\n")
with (out / "link.log").open("wb") as log:
    r = subprocess.run(cmd, cwd=out, stdout=log, stderr=subprocess.STDOUT)
if r.returncode:
    print((out / "link.log").read_text()[-4000:])
    sys.exit(r.returncode)
