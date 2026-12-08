"""Find hot loop regions with a single normal continuation."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import re


def load_graph(text, costs):
    parts = re.split(r'^block(\d+)(?:\([^\n]*\))?(?: cold)?:\n', text, flags=re.M)
    blocks = {int(i): body for i, body in zip(parts[1::2], parts[2::2], strict=True)}
    edges = {}
    returns = set()
    for i, body in blocks.items():
        last = [line for line in body.splitlines() if re.search(r'^\s*(jump|brif|br_table|return)\b', line)]
        assert len(last) == 1, (i, last)
        edges[i] = set(map(int, re.findall(r'\bblock(\d+)\b', last[0].split(';')[0])))
        if last[0].lstrip().startswith('return'):
            returns.add(i)
    assert set(costs).issubset(edges)
    return edges, returns


def reverse_postorder(graph, entry):
    seen = {entry}
    post = []
    frames = [(entry, iter(graph[entry]))]
    while frames:
        node, edges = frames[-1]
        child = next(edges, None)
        if child is None:
            post.append(node)
            frames.pop()
        elif child not in seen:
            seen.add(child)
            frames.append((child, iter(graph[child])))
    return post[::-1]


def dominators(rpo, incoming):
    rank = {node: i for i, node in enumerate(rpo)}
    parent = {rpo[0]: rpo[0]}

    def intersect(a, b):
        while a != b:
            if rank[a] > rank[b]:
                a = parent[a]
            else:
                b = parent[b]
        return a

    changed = True
    while changed:
        changed = False
        for node in rpo[1:]:
            first, *other = (p for p in incoming[node] if p in parent)
            for p in other:
                first = intersect(first, p)
            if parent.get(node) != first:
                parent[node] = first
                changed = True
    return parent, rank


def is_dominated(node, ancestor, parent, rank):
    while rank[node] > rank[ancestor]:
        node = parent[node]
    return node == ancestor


def natural_loops(rpo, outgoing, incoming, parent, rank):
    latches = defaultdict(set)
    for node in rpo:
        for child in outgoing[node]:
            if rank[child] <= rank[node] and is_dominated(node, child, parent, rank):
                latches[child].add(node)
    for header, tails in latches.items():
        loop = {header}
        todo = list(tails)
        while todo:
            node = todo.pop()
            if node in loop:
                continue
            loop.add(node)
            todo.extend(p for p in incoming[node] if p in rank)
        yield header, loop


def closure(start, stop, graph):
    nodes = set()
    pending = [start]
    reached = False
    while pending:
        node = pending.pop()
        if node == stop:
            reached = True
        elif node not in nodes:
            nodes.add(node)
            if len(nodes) > 12288:
                return None
            pending.extend(graph[node])
    return nodes if reached else None


def main():
    stage = Path(__file__).resolve().parent
    baseline = stage.parent/'sampled-match-advance'
    mapping = baseline/'capture/mapping'
    mass = json.loads((baseline/'sample-time.json').read_text())
    footer = (mapping/'native-vcode.asm').read_text().split(';; REGALLOC_INPUT_END\n',1)[1]
    rows = re.findall(r'^;; REGALLOC_BLOCK (\d+) offset=(\d+) ir=Some\(block(\d+)\)',footer,re.M)
    weights = mass['block_frequencies']
    floor = min(weights)
    per_pc = {}
    for native, offset, block in rows:
        weight = max(0,weights[int(native)]-floor)
        if weight:
            per_pc[int(offset)] = (int(block),weight)
    costs = Counter()
    for block,weight in per_pc.values():
        costs[block] += weight
    graph, returns = load_graph((mapping/'after-cleanup.clif').read_text(),costs)
    incoming = defaultdict(set)
    for node, successors in graph.items():
        for other in successors:
            incoming[other].add(node)
    entry = next(iter(graph))
    rpo = reverse_postorder(graph, entry)
    parent, rank = dominators(rpo,incoming)
    loops = []
    for head, members in natural_loops(rpo,graph,incoming,parent,rank):
        weight = sum(costs[i] for i in members)
        if weight:
            exits = {q for p in members for q in graph[p] - members}
            loops.append((head,members,exits,weight))
    loops.sort(key=lambda x: x[3], reverse=True)
    candidates = []
    for head,members,exits,weight in loops[:50]:
        for exit_node in sorted(exits-returns):
            region = closure(head,exit_node,graph)
            if not region or entry in region or not incoming[head]-region:
                continue
            if any(incoming[i]-region for i in region if i!=head):
                continue
            candidates.append({'entry':head,'normal_exit':exit_node,'blocks':len(region),
                               'weight':sum(costs[i] for i in region),
                               'loop_blocks':len(members),'loop_weight':weight})
    (stage/'region-candidates.json').write_text(json.dumps({
        'lowered_blocks':len(graph),'sample_weight':costs.total(),
        'loops':[{'entry':h,'blocks':len(m),'weight':w,'normal_exits':list(sorted(e-returns))[:16]}
                 for h,m,e,w in loops[:24]],
        'possible_regions':sorted(candidates,key=lambda x:(-x['weight'],x['blocks']))[:30],
    },indent=2)+'\n')
    for h,m,e,w in loops[:15]:
        print(h,len(m),w,list(sorted(e-returns))[:10])
    print('region candidates',len(candidates))
    for region in sorted(candidates,key=lambda x:(-x['weight'],x['blocks']))[:18]:
        print(region)


if __name__ == '__main__':
    main()
