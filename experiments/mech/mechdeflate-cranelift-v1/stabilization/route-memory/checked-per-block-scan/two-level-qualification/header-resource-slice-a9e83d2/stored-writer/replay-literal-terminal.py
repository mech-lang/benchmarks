#!/usr/bin/env python3
"""Replay the literal token terminal and initialized-prefix recurrence."""
import argparse
import json
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LITERAL = runpy.run_path(str(HERE / 'replay-literal-quad-writer.py'))
COMMON = LITERAL['COMMON']
PRECODE = LITERAL['PRECODE']


def terminal_probe():
    source = LITERAL['literal_probe']()
    module = '                mod literal_quad;'
    quad = '                    let quads = literal_quad::derive(&shape, &stored, &phases, &runs);'
    output = '                        "literal_quads": quads})'
    if any(source.count(marker) != 1 for marker in (module, quad, output)):
        raise ValueError('The literal-quad probe has changed')
    path = '$MECH/' + str(PRECODE['NESTED_TABLE'])
    source = source.replace(module, module + f'''
                #[path = "{path}/literal_terminal.rs"]
                mod literal_terminal;''')
    source = source.replace(quad, quad + '''
                    let items = header_runs::writer::derive(&shape, &phases, &runs, &codes, &widths, &lengths);
                    let precode = header_runs::precode::derive(&shape, &phases, &runs);
                    let header_lengths = header_runs::precode::writer::derive(&shape, &phases, &precode, &items);
                    let (terminals, prefixes) = literal_terminal::derive(&shape, &quads, &stored, &header_lengths);''')
    return source.replace(output, '''                        "literal_quads": quads,
                        "terminals": terminals,
                        "prefixes": prefixes})''')


def positive(record, blocks, quad, token, outer, word, append, flush, edge, overhead, fixed, dynamic, coded):
    frames = (record['literal_quads'], record['terminals'], record['prefixes'])
    if record['blocks'] != blocks or [list(frame) for frame in frames] != [[str(quad)], [str(token)], [str(outer)]]:
        raise ValueError(f'Unexpected literal terminal inventory: {record}')
    terminal = record['terminals'][str(token)]
    prefix = record['prefixes'][str(outer)]
    terminal_expected = {
        'literal_quad': quad,
        'end_symbol': word,
        'end_symbol_append': append,
        'final_flush': flush,
        'maximum_visits': 1,
        'maximum_byte_growth': 16,
    }
    prefix_expected = {
        'backedge': edge,
        'input_port': 0,
        'initial_prefix_port': 1,
        'token_terminal': token,
        'minimum_nonterminal_advance': 4096,
        'maximum_growth_per_input_byte': 2,
        'maximum_growth_per_block': overhead,
        'stored_maximum_overhead': 6,
        'fixed_header_append': fixed,
        'fixed_maximum_header_growth': 8 if fixed is not None else 0,
        'dynamic_header_writer': dynamic,
        'dynamic_maximum_header_growth': 575 if dynamic is not None else None,
        'inactive_coded_branch': coded,
    }
    if {name: terminal.get(name) for name in terminal_expected} != terminal_expected:
        raise ValueError(f'Changed terminal certificate: {terminal}')
    if {name: prefix.get(name) for name in prefix_expected} != prefix_expected:
        raise ValueError(f'Changed initialized-prefix certificate: {prefix}')


def production_probe(checkout, output, catalog_path, files):
    """Use the actual compiler and its local inventories after production integration."""
    harness = runpy.run_path(str(HERE.parent / "regression-harness/run-regressions.py"))
    catalog, native = harness["load_artifacts"](catalog_path)
    for name in ("mech_gpu", "mech_runtime"):
        files[name] = harness["select"](catalog, name)
    if harness["select"](catalog, "mech_engine") != files["mech_engine"]:
        raise ValueError("Literal probe engine differs from the release catalog")
    probe = HERE.parents[1] / "selected-frozen-forms-v9/frontier.rs"
    config = Path("src/cli/commands/build_compact/config.rs")
    (output / "cli/command").mkdir(parents=True)
    shutil.copyfile(checkout / config, output / "cli/command/config.rs")
    shutil.copyfile(probe, output / "frontier.rs")
    binary = output / "literal-terminal-probe"
    command = [*harness["RUSTC"], "-C", "opt-level=1"]
    for parent in sorted({path.parent for path in files.values()}):
        command.extend(("-L", f"dependency={parent}"))
    for location in sorted(native):
        command.extend(("-L", location))
    for name, library in sorted(files.items()):
        command.extend(("--extern", f"{name}={library}"))
    command.extend((str(output / "frontier.rs"), "-o", str(binary)))
    (output / "build.command").write_text(shlex.join(command) + "\n")
    subprocess.run(command, check=True)
    return binary, {str(config): COMMON["digest"](checkout / config)}


def inventory_proofs(checkout, probe, source):
    library = checkout / "libraries/mechdeflate"
    frozen = source.name == "frozen-level6.mec"
    config = library / "level6.mcfg" if frozen else HERE.parents[2] / "entry-composition/compiler.mcfg"
    limits = library / ("level6-native-compile-limits.json" if frozen else "native-compile-limits.json")
    case = probe.parent / "forms" / source.stem
    case.mkdir(parents=True)
    canonical = case / ("mechdeflate_level6.mec" if frozen else source.name.replace("-", "_"))
    shutil.copyfile(source, canonical)
    evidence = {}
    for form, label in (("source", "source"), ("bytecode", "decoded")):
        stage = case / form
        stage.mkdir()
        command = [str(item) for item in (probe, config, canonical, limits, stage, form)]
        (stage / "command").write_text(shlex.join(command) + "\n")
        with (stage / "stderr").open("w") as error:
            result = subprocess.run(command, stderr=error)
        (stage / "exit").write_text(f"{result.returncode}\n")
        negative = source.parent.name == "mutations"
        if result.returncode != int(negative) or (stage / "diagnostic.o").exists() == negative:
            raise ValueError(f"{source.name} {form}: unexpected checked emission result")
        report = json.loads((stage / "report.json").read_bytes())
        inventory = report["checked_admission_inventory"]
        tables = inventory["nested_byte_tables"]

        def proofs(name):
            records = tables.get(name, [])
            mapped = {str(entry["iteration"]): entry["proof"] for entry in records}
            if len(mapped) != len(records):
                raise ValueError(f"Duplicate {name} certificate")
            return mapped

        evidence[label] = {
            "blocks": inventory["total_blocks"],
            "stored_writers": list(proofs("stored_block_writers")),
            "literal_quads": proofs("literal_quad_writers"),
            "terminals": proofs("literal_token_terminals"),
            "prefixes": proofs("literal_output_prefixes"),
        }
    if evidence["source"] != evidence["decoded"]:
        raise ValueError(f"{source.name}: local certificates differ across source and bytecode")
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Compiler checkout containing the literal terminal proof')
    parser.add_argument('release_deps', type=Path, help='Target release/deps from the standard M1 CLI build')
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--engine', help='Exact mech_engine rlib basename if release/deps holds multiple builds')
    parser.add_argument('--artifacts', type=Path, help='Standard release Cargo artifact catalog')
    opts = parser.parse_args()
    checkout, deps, output = (path.resolve() for path in (opts.checkout, opts.release_deps, opts.output))
    files = COMMON['release_libraries'](deps, opts.engine)
    output.mkdir()
    catalog = opts.artifacts or output.parent / "standard-artifacts.jsonl"
    integrated = (checkout / PRECODE["NESTED_TABLE"].parent / "production_phase_packet.rs").is_file()
    if integrated and catalog.is_file():
        probe, imported = production_probe(checkout, output, catalog, files)
        def proofs(binary, source):
            return inventory_proofs(checkout, binary, source)
    else:
        probe, imported = COMMON['build_probe'](
            checkout, output, deps, files, name='literal-terminal-probe', template=terminal_probe(),
        )
        proofs = COMMON['proofs']
    digest = COMMON['digest']
    for source in ('header_precode.rs', 'header_pricing.rs', 'header_writer.rs', 'header_length_writer.rs'):
        relative = PRECODE['NESTED_TABLE'] / source
        imported[str(relative)] = digest(checkout / relative)

    python = [sys.executable, '-B']
    reduced = output / 'literal-quad-writer-frontier.mec'
    frozen = output / 'frozen-level6.mec'
    subprocess.run(python + [HERE / 'reduce-literal-quad-writer.py', checkout, reduced], check=True)
    with frozen.open('wb') as dest:
        subprocess.run(python + [checkout / 'libraries/mechdeflate/assemble-level6.py'], stdout=dest, check=True)
    sources = {reduced.name: LITERAL['REDUCED_DIGEST'], frozen.name: PRECODE['FROZEN_DIGEST']}
    for source in (reduced, frozen):
        if digest(source) != sources[source.name]:
            raise ValueError(f'{source}: frozen source identity changed')
    evidence = {source.name: proofs(probe, source) for source in (reduced, frozen)}
    positive(evidence[reduced.name]['source'], 749, 9, 8, 0, 675, 694, 723, [22, 21], 22, None, None, None)
    positive(evidence[frozen.name]['source'], 21059, 60, 59, 17, 4891, 4910, 4939, [1150, 1149], 597, 3808, 53, 4152)
    print(f'{reduced.name}: literal terminal and outer prefix certified in both forms', flush=True)
    print(f'{frozen.name}: all three literal arms and outer prefix certified in both forms', flush=True)

    mutations = output / 'mutations'
    subprocess.run(python + [HERE / 'literal-terminal-mutations.py', reduced, mutations], check=True)
    cases = sorted(mutations.glob('*.mec'))
    if len(cases) != 5:
        raise ValueError(f'Expected five negative fixtures, found {len(cases)}')
    for case in cases:
        result = proofs(probe, case)
        original = result['source']
        if (not original['stored_writers'] or not original['literal_quads'] or original['prefixes']
                or bool(original['terminals']) != (case.stem == 'stale-outer-result')):
            raise ValueError(f'{case.stem}: unexpected acceptance or refusal: {result}')
        evidence[case.name] = result
        sources[case.name] = digest(case)
        print(f'{case.stem}: expected refusal in both forms with the quad proof retained', flush=True)
    read = COMMON['read']
    revision, tree = read(['git', 'show', '-s', '--format=%H %T', 'HEAD'], cwd=checkout).split()
    receipt = {
        'compiler_checkout': {'commit': revision, 'tree': tree, 'imported_source_sha256': imported},
        'rustc': read(COMMON['RUSTC'] + ['-vV']),
        'release_dependencies': {crate: {'basename': path.name, 'sha256': digest(path)} for crate, path in files.items()},
        'probe_sha256': digest(probe),
        'source_sha256': sources,
        'proofs': evidence,
    }
    (output / 'proof-receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
