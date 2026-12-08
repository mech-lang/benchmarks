"""Count leading lookahead candidates in the exact C comparator."""

from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run
import zlib


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    baseline = root / 'reference-four-exact'
    reference = lab.parent / 'level6-evidence/libdeflate-reference'
    suite = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip')
    allocator = suite / 'direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o'
    out = stage / 'census'
    out.mkdir()
    copytree(baseline / 'lib', out / 'lib')
    for name in ('common_defs.h', 'libdeflate.h', 'deploy.h'):
        copyfile(baseline / name, out / name)

    encoder = out / 'lib/deflate_compress.c'
    source = encoder.read_text()
    marker = 'static forceinline void\ndeflate_compress_lazy_generic('
    assert source.count(marker) == 1
    counters = """
static u64 census_probes, census_complete, census_leading;

__attribute__((destructor))
static void report_lookahead_census(void)
{
	fprintf(stderr, "lookahead-census %llu %llu %llu\\n",
		(unsigned long long)census_probes,
		(unsigned long long)census_complete,
		(unsigned long long)census_leading);
}

"""
    source = source.replace(marker, counters + marker)
    marker = '\t\t\tnext_len = hc_matchfinder_longest_match(\n'
    start = source.index(marker, source.index('deflate_compress_lazy_generic('))
    increment = """
			++census_probes;
			if (cur_len >= 4 && max_len >= 5) {
				++census_complete;
				const struct hc_matchfinder *mf = &c->p.g.hc_mf;
				mf_pos_t latest = hc_bucket_read(&mf->hash4_tab[next_hashes[1]]);
				ptrdiff_t gap = (in_next - in_cur_base) - latest;
				if (gap > 0 && gap < MATCHFINDER_WINDOW_SIZE &&
				    (u32)gap == cur_offset)
					++census_leading;
			}
"""
    encoder.write_text('#include <stdio.h>\n' + source[:start] + increment + source[start:])

    clang = ['/usr/bin/clang', '-arch', 'arm64', '-O2', '-std=gnu11', '-DNDEBUG',
             '-mmacosx-version-min=15.0', '-I', out]
    run([*clang, '-c', encoder, '-o', out / 'encoder.o'], check=True)
    worker = out / 'worker'
    run([*clang, '-Wl,-dead_strip', lab / 'fixture-host.o', out / 'encoder.o', baseline / 'driver.o',
         reference / 'libdeflate-alloc.o', reference / 'libdeflate-arm.o', allocator,
         '-o', worker], check=True)
    prefix = out / 'empty-prefix'
    prefix.write_bytes(b'')
    corpus = suite / 'silesia'
    manifest = (corpus / 'corpus.json').read_bytes()
    pinned = json.loads((root / 'sparse-suffix-seek/verified-seek-seek-deep.json').read_text())
    assert sha256(manifest).hexdigest() == pinned['corpus_sha256']
    per_file = {}
    for name in json.loads(manifest)['files']:
        input_file = corpus / name
        result = run([worker, input_file, prefix, '0', '--verify'], capture_output=True, check=True)
        expected = pinned['silesia'][name]['streams']['libdeflate']
        assert sha256(result.stdout).hexdigest() == expected['sha256'] and len(result.stdout) == expected['bytes']
        assert zlib.decompress(result.stdout, -15) == input_file.read_bytes()
        row, = (line.split() for line in result.stderr.splitlines() if line.startswith(b'lookahead-census '))
        probes, eligible, leading = map(int, row[1:])
        assert 0 <= leading <= eligible <= probes
        per_file[name] = {'probes': probes, 'eligible': eligible, 'leading': leading}
        print(name, probes, eligible, leading, flush=True)
    totals = {key: sum(row[key] for row in per_file.values()) for key in ('probes', 'eligible', 'leading')}
    report = {'corpus_sha256': pinned['corpus_sha256'], 'worker_sha256': sha256(worker.read_bytes()).hexdigest(),
              'per_file': per_file, 'totals': totals, 'eligible_share': totals['leading']/totals['eligible']}
    (out / 'counts.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report['totals'], report['eligible_share'])


if __name__ == '__main__':
    main()
