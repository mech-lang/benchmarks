
from pathlib import Path
import json
import subprocess
import sys

root = Path(__file__).parent
out = root / "native-source-query"
report = json.loads((out / "metadata.json").read_text())
specs = [
    ("mech_probe_primary", 15, "primary"),
    ("mech_probe_lazy", 16, "lazy"),
]
summary = []
for selected, (symbol, width, role) in zip(report["queries"], specs, strict=True):
    assert selected["symbol"] == symbol
    assert selected["input_words"] == width and selected["output_words"] == 1
    assert not selected["concrete_heap_context"]
    assert not selected["calls"]
    summary.append({"role": role, "body_bytes": selected["code_bytes"],
        "stack_bytes": selected["stack_bytes"], "words": width})
(out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
assert not subprocess.check_output(["nm", "-u", str(out / "diagnostic.o")]).strip()

prev = (root / "source-derived-page" / "check.rs").read_text()
body = prev.replace("fn mech_compact_closed_v1(input: *const u64, output: *mut u64) -> Status;",
    """fn mech_probe_primary(input: *const u64, output: *mut u64) -> Status;
    fn mech_probe_lazy(input: *const u64, output: *mut u64) -> Status;""")
start = body.index("fn next_match(")
end = body.index("fn selected_tokens(", start)
body = body[:start] + """
fn fields(data: &[u8], links: &[u16], through: usize, position: usize) -> [u64; 16] {
    assert_eq!(links.len(), ROW);
    let length = data.len() as u64;
    let row = ROW as u64;
    [
        data.as_ptr() as u64, length, length, 1, length, 0,
        links.as_ptr() as u64, row, row, 1, row, 0,
        through as u64, position as u64, 0, 0,
    ]
}

#[inline]
fn next_match(data: &[u8], links: &[u16], mut position: usize, through: usize, floor: u64)
    -> (usize, u64)
{
    let stop = through - LOOKAHEAD;
    // This is the complete portion of an actual prepared page. Both
    // captured source regions have only immutable byte and U16 row loans.
    assert!(through % PAGE == 0 && through <= data.len());
    assert!((through - PAGE..stop).contains(&position) && position >= 32_768);
    let mut args = fields(data, links, through, position);
    args[14] = floor;
    let mut word = 0;
    while position < stop {
        args[13] = position as u64;
        let status = unsafe { mech_probe_primary(args.as_ptr(), &mut word) };
        assert_eq!((status.code, status.origin), (0, 0));
        let width = word >> 16;
        let distance = word & 65535;
        if distance != 0 && !(width == 3 && distance > 8192) {
            while position < stop {
                args[13] = position as u64;
                args[14] = word >> 16;
                args[15] = word & 65535;
                let mut next = 0;
                let status = unsafe { mech_probe_lazy(args.as_ptr(), &mut next) };
                assert_eq!((status.code, status.origin), (0, 0));
                let next_width = next >> 16;
                let next_distance = next & 65535;
                if next_width < args[14]
                    || next_distance == 0
                    || 4 * (next_width - args[14]) + u64::from(next_distance.leading_zeros())
                        <= u64::from(args[15].leading_zeros()) + 2
                {
                    return (position, word);
                }
                position += 1;
                word = next;
            }
            return (position, 0);
        }
        position += 1;
    }
    (position, 0)
}

""" + body[end:]
(out / "check.rs").write_text(body)
args = [
    "rustc", "+nightly-2026-03-03", "--edition=2024", "-Awarnings", "-O",
    "-C", "link-arg=diagnostic.o", "-C", "link-arg=../compiled-fill-transfer/kernels.o",
    "check.rs", "-o", "check",
]
with (out / "check-build.log").open("wb") as log:
    result = subprocess.run(args, cwd=out, stdout=log, stderr=subprocess.STDOUT)
if result.returncode:
    print((out / "check-build.log").read_text()[-3000:])
    sys.exit(result.returncode)
print(json.dumps(summary))
