"""Count the pinned reference's match attempts independently of the timer."""

from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import check_output, run


root = Path(__file__).resolve().parents[1]
reference = root.parent / 'level6-evidence/libdeflate-reference'
repository = root.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1'
fixtures = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
allocator = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o')
stage = root / 'quality-round/reference-fifth-counts'
stage.mkdir()
copytree(reference / 'lib', stage / 'lib')
for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
    copyfile(reference / name, stage / name)


def replace(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


header = stage / 'lib/hc_matchfinder.h'
original = header.read_text()
source = replace(original, '/*\n * Find the longest match longer', 'extern unsigned long long l6_counts[47];\n\n/*\n * Find the longest match longer')
source = replace(source, '\tu32 depth_remaining = max_search_depth;', '\t++l6_counts[0];\n\tu32 depth_remaining = max_search_depth;')
source = replace(source, '\t/* Get the precomputed hash codes.  */', '\t++l6_counts[1];\n\t/* Get the precomputed hash codes.  */')
source = replace(source, '\t\t\tif (load_u32_unaligned(matchptr) == seq4)', '\t\t\t++l6_counts[2];\n\t\t\tif (load_u32_unaligned(matchptr) == seq4)')
source = replace(source, '\t\tbest_len = lz_extend(in_next, best_matchptr, 4, max_len);', '\t\tbest_len = lz_extend(in_next, best_matchptr, 4, max_len);\n\t\t++l6_counts[3];\n\t\tif (max_search_depth - depth_remaining < 36)\n\t\t\t++l6_counts[10 + max_search_depth - depth_remaining];')
source = replace(source, '\t\t\t/* Already found a length 4 match.', '\t\t\t++l6_counts[4];\n\t\t\tif (load_u32_unaligned(matchptr) == load_u32_unaligned(in_next)) {\n\t\t\t\t++l6_counts[5];\n\t\t\t\tif (matchptr[4] == in_next[4])\n\t\t\t\t\t++l6_counts[46];\n\t\t\t}\n\n\t\t\t/* Already found a length 4 match.')
source = replace(source, '\t\tlen = lz_extend(in_next, matchptr, len, max_len);', '\t\t++l6_counts[6];\n\t\tlen = lz_extend(in_next, matchptr, len, max_len);')
source = replace(source, '\t\t\t/* This is the new longest match.  */', '\t\t\t++l6_counts[7];\n\t\t\tif (max_search_depth - depth_remaining < 36)\n\t\t\t\t++l6_counts[10 + max_search_depth - depth_remaining];\n\t\t\t/* This is the new longest match.  */')
source = replace(source, '\t*offset_ret = in_next - best_matchptr;', '\tif (!depth_remaining)\n\t\t++l6_counts[8];\n\t*offset_ret = in_next - best_matchptr;')
source = replace(source, '\tif (unlikely(count + 5 > in_end - in_next))\n\t\treturn;', '\tif (unlikely(count + 5 > in_end - in_next))\n\t\treturn;\n\tl6_counts[9] += count;')
header.write_text(source)

driver = (repository / 'level6-m1/fixture-parity/libdeflate-fixture.c').read_text()
driver = replace(driver, '#include <string.h>', '#include <stdio.h>\n#include <string.h>\n\nunsigned long long l6_counts[47];')
driver = replace(driver, '    libdeflate_free_compressor(encoder);', '''    libdeflate_free_compressor(encoder);
    for (unsigned i = 0; i < 47; ++i) {
        fprintf(stderr, "%llu%c", l6_counts[i], i == 46 ? '\\n' : ' ');
    }''')
(stage / 'driver.c').write_text(driver)
compiler = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG', '-I', stage]
run([*compiler, '-c', stage / 'lib/deflate_compress.c', '-o', stage / 'encoder.o'], check=True)
run([*compiler, '-c', stage / 'driver.c', '-o', stage / 'driver.o'], check=True)
worker = stage / 'worker'
run([*compiler, '-Wl,-dead_strip', root / 'fixture-host.o', stage / 'encoder.o', stage / 'driver.o', reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator, '-o', worker], check=True)

focus = {'prefix-natural-1024', 'prefix-natural-4096', 'prefix-natural-8192', 'prefix-natural-65536', 'prefix-natural-1048576', 'heldout-mixed-131073'}
names = ['probe_calls', 'indexed_probes', 'prefix_nodes', 'first_extensions', 'tail_nodes', 'tail_nodes_with_same_prefix', 'later_extensions', 'later_improvements', 'depth_exhaustions', 'indexed_skips']
records = {}
for case in json.loads(fixtures.read_bytes()):
    if case['name'] not in focus:
        continue
    arguments = [case['input'], case['prefix'], str(case['capacity']), '--verify']
    pins = check_output([root / 'libdeflate', *arguments])
    observed = run([worker, *arguments], capture_output=True, check=True)
    assert observed.stdout == pins
    values = list(map(int, observed.stderr.split()))
    records[case['name']] = {
        'source_bytes': case['input_bytes'],
        'output_sha256': sha256(pins).hexdigest(),
        'counts': dict(zip(names, values[:10], strict=True)),
        'improvements_by_zero_based_probe_depth': values[10:46],
        'tail_nodes_with_same_five_bytes': values[46],
    }
(stage / 'counts.json').write_text(json.dumps(records, indent=2) + '\n')
for name, result in records.items():
    print(name, result['counts'], 'same five bytes:', result['tail_nodes_with_same_five_bytes'])
