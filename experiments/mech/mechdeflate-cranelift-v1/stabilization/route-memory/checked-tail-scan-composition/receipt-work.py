"""Independently price the fixed C witness from the emitted contract terms."""
import json
from pathlib import Path
import sys

package = Path(sys.argv[1])
manifest = json.loads((package / "manifest.json").read_text())
report = json.loads((package / "checked-compiler-report.json").read_text())
selected = report["object_attempts"][-1]["checked_resources"]
certificate = selected["collection_composition"]
scans = selected["scan_composition"]["scans"]
assert manifest["module"]["transport_version"] == 2
assert manifest["module"]["work_policy"] == 8
assert [scan["seed"] for scan in scans] == [[0,2],[0,1]]
assert [manifest["module"]["source_ports"][scan["input_port"]] for scan in scans] == ["input","output"]
visits = 3+2+3*3+2*2+13
pass_cost = certificate["F"]
metadata = 512 * (1 + 5*3 + 3 + 7*2 + 2)
copies = dict((row[0], row[3]) for row in certificate["builders"])
bytes_for_copy = copies[2]*3 + copies[3]*2 + copies[4]*13
fixed = 64 + 27*512 + 2*16 + metadata + pass_cost
assert fixed == manifest["module"]["fixed_work"] and metadata == certificate["P"]
print(f"{fixed + visits*pass_cost + 2*(visits+1)*bytes_for_copy}")
