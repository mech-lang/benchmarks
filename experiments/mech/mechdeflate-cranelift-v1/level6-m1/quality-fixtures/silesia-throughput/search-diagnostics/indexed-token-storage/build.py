"""Write match tokens into a bounded row using an explicit count."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copy2
from subprocess import STDOUT, run


BUFFER = """level6-initialize-tokens(capacity<u64>) => (out<[u64]>) :=
  out := [0u64 | i <- 0u64..=capacity, i < capacity].

level6-put-token(tokens<[u64]>, token-count<u64>, token<u64>) => (out<[u64]>) :=
  slot := token-count + 1u64
  ~words := tokens
  words[slot] = token
  out := words.

"""


WRAPPER = """level6-flush-adaptive(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, begin<u64>, end<u64>, tokens<[u64]>, freqs<[u32]>, fixed<[u32]>, final<u64>) => (out<path-written>) :=
  out := level6-flush-counted(bytes, bitbuf, bitcount, input, begin, end, tokens, sequence/length(tokens), freqs, fixed, final).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def transform(source):
    start_writer = source.index('level6-write-compressed(bytes<')
    end_writer = source.index('<level6-window-rows>', start_writer)
    writer = source[start_writer:end_writer]
    writer = once(writer, 'tokens<[u64]>, codes<optimal-parse-codes>',
                  'tokens<[u64]>, count<u64>, codes<optimal-parse-codes>')
    writer = once(writer, '  count := sequence/length(tokens)\n', '')
    writer = once(writer, 'level6-flush-adaptive(bytes<', 'level6-flush-counted(bytes<')
    writer = once(writer, 'tokens<[u64]>, freqs<[u32]>', 'tokens<[u64]>, count<u64>, freqs<[u32]>')
    writer = once(writer, 'sequence/length(tokens) == 0u64', 'count == 0u64')
    writer = once(writer, 'end, tokens, codes, fixed, final', 'end, tokens, count, codes, fixed, final')
    source = source[:start_writer] + writer + WRAPPER + source[end_writer:]

    start_records = source.index('<level6-parse-step>')
    end_records = source.index('level6-four-byte-minimum(', start_records)
    records = source[start_records:end_records]
    assert records.count('tokens<[u64]>') == 2
    source = source[:start_records] + BUFFER + records.replace(
        'tokens<[u64]>', 'tokens<[u64]> token-count<u64>') + source[end_records:]

    start_parse = source.index('level6-reference-record-literal(')
    end_parse = source.index('level6-alphabet-population(', start_parse)
    parse = source[start_parse:end_parse]
    parse = parse.replace('tokens<[u64]>, freqs', 'tokens<[u64]>, token-count<u64>, freqs')
    parse = parse.replace('tokens: tokens, frequencies:', 'tokens: tokens, token-count: token-count, frequencies:')
    parse = once(parse, 'tokens: sequence/append(tokens, token), frequencies:',
                 'tokens: level6-put-token(tokens, token-count, token), token-count: token-count + 1u64, frequencies:')
    for old, new in (
        (' tokens, freqs,', ' tokens, token-count, freqs,'),
        (' tokens, counted,', ' tokens, token-count, counted,'),
        ('literal.tokens, literal.frequencies', 'literal.tokens, literal.token-count, literal.frequencies'),
        ('step.tokens, step.frequencies', 'step.tokens, step.token-count, step.frequencies'),
        ('sequence/length(step.tokens)', 'step.token-count'),
        ('observations - sequence/length(tokens)', 'observations - token-count'),
    ):
        assert old in parse, old
        parse = parse.replace(old, new)
    parse = once(parse, 'tokens: step.tokens, frequencies:', 'tokens: step.tokens, token-count: step.token-count, frequencies:')
    source = source[:start_parse] + parse + source[end_parse:]

    start_block = source.index('level6-reference-blocks(input<')
    end_block = source.index('level6-sampled-anchor-count(', start_block)
    blocks = source[start_block:end_block]
    blocks = once(blocks, 'indexed-through, tokens, counted, old,', 'indexed-through, tokens, 0u64, counted, old,')
    blocks = once(blocks,
                  'level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, block.position, block.tokens,',
                  'level6-flush-counted(bytes, bitbuf, bitcount, input, begin, block.position, block.tokens, block.token-count,')
    blocks = once(blocks, 'sequence/clear(block.tokens)', 'block.tokens')
    blocks = once(blocks, 'sequence/with-capacity(0u64, bt-minimum(stop / 3u64, 50000u64))',
                  'level6-initialize-tokens(bt-minimum(stop / 3u64, 50000u64))')
    return source[:start_block] + blocks + source[end_block:]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("indexed",))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    current = json.loads((stage / "starting-qualification.json").read_text())
    control = Path(current["source"])
    driver = Path(current["compiler_driver"])
    settings = Path(current["artifact"]) / "compiler.mcfg"
    out = stage / args.mode
    out.mkdir()
    fragment = out / "fragment.mec"
    fragment.write_text(transform(control.read_text()))
    library = lab.parent / "compiler/libraries/mechdeflate"
    assemble = run_path(str(library / "assemble-level6.py"))["assemble"]
    encoder = out / "encoder.mec"
    encoder.write_bytes(assemble((library / "mechdeflate.mec").read_bytes(), fragment.read_bytes())
                        .replace(b"<[u8]>", b"<[u8]:1,_>"))
    copy2(settings, out / "compiler.mcfg")
    with (out / "plan.log").open("w") as log:
        run([lab / "quality-round/row-geometry/plan", encoder, out / "program.mecb"],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", out, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    allocator_home = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = allocator_home / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", out / "worker"], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    pins = {key: sha256(path.read_bytes()).hexdigest() for key, path in {
        "source": fragment, "source_control": control, "driver": driver, "settings": settings,
        "canonical": out / "program.mecb", "program": native / "program.o", "worker": out / "worker",
        "control": Path(current["worker"]) }.items()}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)


if __name__ == "__main__":
    main()
