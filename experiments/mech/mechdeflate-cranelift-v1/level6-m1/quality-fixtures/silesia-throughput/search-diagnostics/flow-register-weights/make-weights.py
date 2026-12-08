"""Propagate observed register weights through mandatory control-flow edges."""

from hashlib import sha256
from heapq import heapify, heappop, heappush
import json
from pathlib import Path
import re


def mandatory_successors(graph):
    incoming = [set() for _ in graph]
    forced = [set() for _ in graph]
    for node, children in enumerate(graph):
        for child in children:
            incoming[child].add(node)
        if len(children) == 1:
            forced[node].update(children)
    for node, parents in enumerate(incoming):
        if len(parents) == 1:
            forced[node].update(parents)
    return forced


def propagate(values, graph):
    result = values.copy()
    pending = [(-weight, i) for i, weight in enumerate(values) if weight]
    heapify(pending)
    while pending:
        negative, index = heappop(pending)
        weight = -negative
        if result[index] != weight:
            continue
        for other in graph[index]:
            if result[other] < weight:
                result[other] = weight
                heappush(pending, (-weight, other))
    return result


def main():
    stage = Path(__file__).resolve().parent
    original = stage.parent / 'sampled-register-weights'
    frozen = json.loads((stage/'starting-qualification.json').read_text())
    original_pins = json.loads((original/'weights-summary.json').read_text())
    expected = {}
    for role in ('sample-time','sample-visits'):
        source = original / f'{role}.json'
        assert sha256(source.read_bytes()).hexdigest() == original_pins['profiles'][role]['sha256']
        expected[role] = json.loads(source.read_text())
    assert sha256(Path(frozen['register_weight_profile']).read_bytes()).hexdigest() == original_pins['profiles']['sample-time']['sha256']
    mapping = (original/'capture/mapping/native-vcode.asm').read_text()
    code, footer = mapping.split(';; REGALLOC_INPUT_BEGIN\n',1)[1].split(';; REGALLOC_INPUT_END\n',1)
    assert sha256(code.encode()).hexdigest() == original_pins['vcode_sha256']
    assert all(profile['expected_vcode'] == code for profile in expected.values())
    rows = re.findall(r'^;; REGALLOC_BLOCK (\d+) offset=\d+ ir=\S+ successors=\[([^\]]*)\]$', footer, re.M)
    assert [int(idx) for idx,_ in rows] == list(range(original_pins['blocks']))
    graph = [set(map(int, re.findall(r'Block\((\d+)\)', destinations))) for _,destinations in rows]
    mandatory = mandatory_successors(graph)
    time = expected['sample-time']['block_frequencies']
    visits = expected['sample-visits']['block_frequencies']
    assert len(time) == len(visits) == len(graph)
    floor = min(visits)
    assert floor == min(time)
    inherited = [floor + weight for weight in propagate([weight-floor for weight in visits], mandatory)]
    mixed = [(a + b) // 2 for a,b in zip(time, inherited, strict=True)]
    profiles = {}
    for mode, values in (('flow-visits', inherited), ('flow-blend', mixed)):
        path = stage/f'{mode}.json'
        path.write_text(json.dumps({'expected_vcode':code,'block_frequencies':values})+'\n')
        profiles[mode] = {'profile_sha256':sha256(path.read_bytes()).hexdigest(),
                          'non_floor_blocks':sum(value>floor for value in values)}
    stats = {'blocks':len(rows), 'mandatory_edges':sum(map(len, mandatory)),
             'raised_visit_estimates':sum(a>b for a,b in zip(inherited,visits,strict=True)),
             'weight_floor':floor, 'vcode_sha256':original_pins['vcode_sha256'],
             'profiles':profiles}
    (stage/'weights-summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2),flush=True)


if __name__ == '__main__':
    main()
