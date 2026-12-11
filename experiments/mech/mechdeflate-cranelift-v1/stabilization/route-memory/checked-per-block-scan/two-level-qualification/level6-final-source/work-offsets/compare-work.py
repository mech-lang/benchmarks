import hashlib, json, struct, subprocess, sys
from pathlib import Path

package = Path(sys.argv[1])
manifest = json.loads((package / 'manifest.json').read_bytes())
report = json.loads((package / 'checked-compiler-report.json').read_bytes())
selection = report['object_attempts'][-1]['checked_resources']['production_selected']
module = manifest['module']
archive = package / 'lib' / ('lib' + manifest['library'] + '.a')
obj = subprocess.check_output(['ar', 'p', str(archive), 'program.o'])
assert hashlib.sha256(obj).hexdigest() == module['sha256']
assert obj.count(b'MCCTRT09') == 1
offset = obj.index(b'MCCTRT09')
count, root, selected = struct.unpack_from('<QQQ', obj, offset + 136)
assert 0 < count <= 2048 and root == count - 1 and selected == selection['fixed']
fixed = struct.unpack_from('<Q', obj, offset + 112)[0]
assert fixed == module['fixed_work'] == selected + 16 * 2 + 64 + 512 * 27 + 16 + 64 * count
records = list(struct.iter_unpack('<QQQ', obj[offset + 160:offset + 160 + 24 * count]))
limit = 2**64 - 1

def reachable(rows, last):
    live = {last}
    for i in range(last, -1, -1):
        if i not in live:
            continue
        op, x, y = rows[i]
        assert 0 <= op <= 7
        if op >= 2:
            assert x < i
            live.add(x)
        if 2 <= op < 6:
            assert y < i
            live.add(y)
    return [(i, *rows[i]) for i in sorted(live)]

def evaluate(nodes, lengths):
    values = {}
    for i, op, x, y in nodes:
        a = values[x] if op >= 2 else x
        b = values[y] if 2 <= op < 6 else y
        if op == 0:
            value = x
        elif op == 1:
            assert y == 5
            value = lengths[x]
        elif op == 2:
            value = a + b
        elif op == 3:
            value = a * b
        elif op == 4:
            value = min(a, b)
        elif op == 5:
            value = max(a, b)
        elif op == 6:
            value = a // b
        else:
            value = max(0, a - b)
        if value > limit:
            return None
        values[i] = value
    return value

before = reachable(selection['expressions'], selection['root'])
after = reachable(records, root)
assert len(after) == count
checks = []
for prefix in (0, 7, 6000, 65536, 2**32, limit):
    lo, hi = 0, limit
    assert module['input_index'] == 0 and module['prefix_index'] == 1
    if evaluate(before, [lo, prefix]) is not None:
        while hi - lo > 1:
            middle = (lo + hi) // 2
            if evaluate(before, [middle, prefix]) is None:
                hi = middle
            else:
                lo = middle
    for size in sorted({0, 1, 2, 3, 4, 32767, 32768, 32769, 65535, 65536, 200003,
                        1000000, 50000000, lo, hi, limit}):
        lengths = [0, 0]
        lengths[module['input_index']] = size
        lengths[module['prefix_index']] = prefix
        original = evaluate(before, lengths)
        emitted = evaluate(after, lengths)
        assert original == emitted, (size, prefix, original, emitted)
        checks.append(dict(input=size, prefix=prefix, dynamic=emitted))
assert any(row['dynamic'] is None for row in checks)
assert any(row['dynamic'] is not None for row in checks)
print(json.dumps(dict(object_sha256=module['sha256'], selected_fixed=selected, fixed=fixed,
                      live_before=len(before), emitted=count, comparisons=len(checks),
                      overflow_refusals=sum(row['dynamic'] is None for row in checks),
                      cases=checks), indent=2))
