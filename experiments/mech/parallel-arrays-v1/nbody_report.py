"""Pair only validated, equal-size local measurements, always with Mech at 1."""
import csv
import json
import math
import statistics

from upstream import PROGRAMS

LANGUAGES = {'mech': 'Mech', 'futhark': 'Futhark', 'dace': 'DaCe', 'sac': 'SaC',
             'accelerate': 'Accelerate', 'apl': 'GNU APL'}
STUDY = {1000: 100000, 10000: 1000, 100000: 10}


def relative_speed(mech_seconds, other_seconds):
    if not all(math.isfinite(t) and t > 0 for t in (mech_seconds, other_seconds)):
        raise ValueError('invalid elapsed time')
    return mech_seconds / other_seconds


def same_problem(report, trial, reference):
    n = reference['n']
    steps = reference['steps']
    return (report['workers'] == reference['workers']
            and report['system'] == reference['system']
            and report['reference_sha256'] == PROGRAMS['nbody'][1]
            and trial['n'] == n and trial['steps'] == steps
            and trial['input_sha256'] == reference['input_sha256']
            and trial['reference_output_sha256'] == reference['reference_output_sha256']
            and trial['cells'] == 3*n and trial['status'] == 'passed'
            and math.isfinite(trial['max_abs_error'])
            and (trial['max_abs_error'] != 0
                 or trial['output_sha256'] == reference['reference_output_sha256']))


def collect(directory):
    def read(file):
        return json.loads((directory / file).read_text())

    def observations(lang, ref, full):
        file = f'{lang}.json' if full else f'{lang}-control.json'
        if not (directory / file).exists():
            return []
        run = read(file)
        if run['language'] != lang:
            raise ValueError(f'wrong language in {file}')
        values = []
        for trial in run['runs']:
            if (trial['full'] != full or trial['n'] != ref['n'] or trial['steps'] != ref['steps']
                    or trial['status'] != 'passed'):
                continue
            if not same_problem(run, trial, ref):
                raise ValueError(f'unmatched inputs, output or hardware in {file}')
            relative_speed(1, trial['seconds'])
            values.append(trial['seconds'])
        return values

    rows = []
    for n, steps in STUDY.items():
        files = [f'{prefix}-{n}.json' for prefix in ('dest','repeat')
                 if (directory / f'{prefix}-{n}.json').exists()]
        # Never blend measurements from the manual and compiler schedules.
        automatic = f'array-{n}.json'
        if (directory / automatic).exists():
            files = [automatic]
            first = f'array-first-{n}.json'
            if (directory / first).exists():
                files.append(first)
        if not files:
            continue
        reference = read(files[0])
        times = {'mech': [], 'futhark': []}
        for file in files:
            data = read(file)
            result, = data['runs']
            if (data['n'] != n or data['steps'] != steps or data['schedule'] != ('auto' if file.startswith('array-') else 'destination')
                    or data['workers'] != 4 or data['futhark_sha256'] != PROGRAMS['nbody'][1]
                    or result['profile'] != 'strict' or result['status'] != 'passed'
                    or result['cells'] != n*3 or result['max_abs_error'] != 0
                    or result['output_sha256'] != reference['reference_output_sha256']
                    or any(data[k] != reference[k] for k in ('system','input_sha256','reference_output_sha256'))):
                raise ValueError(f'unmatched Mech run in {file}')
            mech, = result['samples_seconds']
            fut, = data['futhark_multicore_samples_seconds']
            relative_speed(mech, fut)
            times['mech'].append(mech)
            times['futhark'].append(fut)
        for lang in ('dace', 'sac', 'accelerate'):
            times[lang] = observations(lang, reference, True)
        base = statistics.mean(times['mech'])
        for lang, samples in times.items():
            if not samples:
                continue
            mean = statistics.mean(samples)
            source = ' '.join(files) if lang in ('mech','futhark') else f'{lang}.json'
            rows.append(dict(language=LANGUAGES[lang], n=n, steps=steps, workers=4, calls=len(samples),
                             seconds=mean, relative_to_mech=relative_speed(base, mean),
                             nominal_gflops=(19*n*n+12*n)*steps/mean/1e9, evidence=source))
    single = directory / 'array-control.json'
    if not single.exists():
        single = directory / 'destinations.json'
    if single.exists():
        data = read(single.name)
        result, = [r for r in data['runs'] if r['threads'] == 1 and r['profile'] == 'strict']
        if (result['status'] != 'passed' or result['max_abs_error'] != 0
                or result['case'] != '1000x3' or result['cells'] != 3000):
            raise ValueError("invalid single-worker reference")
        reference = dict(workers=1, n=1000, steps=3, system=data['system'],
                         input_sha256=result['input_sha256'], reference_output_sha256=result['output_sha256'])
        for lang in LANGUAGES:
            if lang == 'mech':
                samples = result['samples_seconds']
            elif lang == 'futhark':
                samples = result['futhark_c_samples_seconds']
            else:
                samples = observations(lang, reference, False)
            if samples:
                mean = statistics.mean(samples)
                source = single.name if lang in ('mech','futhark') else f'{lang}-control.json'
                rows.append(dict(language=LANGUAGES[lang], n=1000, steps=3, workers=1, calls=len(samples),
                                 seconds=mean, relative_to_mech=relative_speed(result['mean_seconds'], mean),
                                 nominal_gflops=(19*1000**2+12*1000)*3/mean/1e9, evidence=source))
    return rows


def generate_m1(directory):
    rows = collect(directory)
    if not rows:
        return
    with (directory / 'nbody-m1.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    lookup = {(r['language'], r['n']):r for r in rows if r['workers'] == 4}
    lines = ['# Full N-body on Apple M1', '',
             '**Mech = 1.000×** at each size. Divide Mech time by the other time.',
             'Higher is faster. Each call computes 100 billion ordered interactions.',
             'Full measurements use four CPU workers on this M1. No paper timing enters a ratio.',
             'A dash means no validated full run in this configuration.', '',
             '[Download the local CSV](nbody-m1.csv) · [Methods and validation](README.md) · [Other local timings](mech.md)']
    for key, title, fmt in [('relative_to_mech','Speed relative to Mech','.3f'),
                             ('seconds','Elapsed seconds','.3f'), ('nominal_gflops','Nominal GFLOP/s','.2f')]:
        lines += ['', '## '+title, '', '| Implementation | 1,000 × 100,000 | 10,000 × 1,000 | 100,000 × 10 |',
                  '|---|---:|---:|---:|']
        for lang in LANGUAGES.values():
            cells = []
            for n in STUDY:
                r = lookup.get((lang, n))
                if r:
                    value = format(r[key],fmt) + ('×' if key == 'relative_to_mech' else '')
                    cells.append(f"[{value}]({r['evidence'].split()[0]})")
                else:
                    cells.append('—')
            lines.append('| ' + lang + ' | ' + ' | '.join(cells) + ' |')
    lines += ['', 'Scores divide mean Mech seconds by mean seconds for each implementation.',
              'The CSV gives the number of calls and source files for each result.',
              'SaC, Accelerate and DaCe use one call per full input. Timing excludes compilation and result checks.',
              'GNU APL uses one interpreter worker. It has no four-worker result in this experiment.',
              'The [CPU adapters](../../m1/README.md) align the initial conditions and update order.',
              'The [study](https://doi.org/10.1016/j.jpdc.2026.105375) counts (19N² + 12N) × steps operations.',
              'These local CPU runs cannot establish GPU portability.']
    small = [r for r in rows if r['workers'] == 1]
    if small:
        lines += ['', '## One-worker control, 1,000 bodies for three steps', '',
                  'This short run checks the same input and output across implementations.',
                  'It includes only three million interactions. No control is extrapolated to full size.',
                  'Each ratio uses mean elapsed times from this section only.', '',
                  '| Implementation | Calls | Mean ms | Speed relative to Mech |',
                  '|---|---:|---:|---:|']
        for r in small:
            lines.append(f"| [{r['language']}]({r['evidence']}) | {r['calls']} | "
                         f"{1000*r['seconds']:.3f} | {r['relative_to_mech']:.4f}× |")
    (directory / 'nbody-m1.md').write_text('\n'.join(lines)+'\n')
