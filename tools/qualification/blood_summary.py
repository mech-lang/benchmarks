"""Compare the exact Blood cohort with the catalog's fastest Rust and Mech AOT programs."""
from pathlib import Path
import json
from blood_evidence import validate_report

ROOT = Path(__file__).resolve().parents[2]


def table():
    data = json.loads((ROOT / 'data/benchmarks.json').read_bytes())
    print('# Blood compared with Mech AOT and Rust\n')
    ranked = bool(next(l for l in data['languages'] if l['key']=='blood')['timed_benchmarks'])
    results = validate_report(ROOT, ranked)
    if ranked:
        print('Blood medians from eight full processes per speed-oriented program and three per other program. References are retained medians. Lower ratios are faster.')
    else:
        print('Unranked Blood checks on battery power, one full process per program. References are retained medians on AC power.')
    print()
    print('| Workload | Blood program | App LOC | Blood (s) | Mech AOT (s) | × Mech AOT | Rust (s) | × Rust |')
    print('| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |')
    for bench in data['benchmarks']:
        def reference(language):
            key = next(g['fast'] for g in bench['groups'] if g['language'] == language)
            return data['programs'][key]['seconds']
        mech, rust = reference('mech'), reference('rust')
        b = bench['key']
        for variant in ['fast', 'compact', 'author']:
            name = variant + '-' + b
            if name not in results:
                continue
            row = data['program_inventory'][f'{b}:blood-{b}-{variant}']
            field = 'seconds' if ranked else 'preflight_seconds'
            t = results[name][field]
            assert t == row[field] and row['samples'] == results[name]['samples']
            print(f"| {bench['title']} | {row['preview_label']} | {row['loc']} | {t:.6f} | {mech:.6f} | {t/mech:.3f}× | {rust:.6f} | {t/rust:.3f}× |")


if __name__ == '__main__':
    table()
