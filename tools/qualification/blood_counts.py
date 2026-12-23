"""Reproduce the reviewed application LOC of the retained Blood sources.

The rules below cover the syntax in this packet, not an arbitrary Blood grammar.
See archive/validation/loc-normalization/20261012/PLAN.md for the common rule.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / 'experiments/blood/0.0.19'
REPORT = PACKET / 'source-counts.json'
RULE = 'canonical-source-units-20261012-approved-rule-v2'
WORKLOADS = ('binarytrees', 'fannkuchredux', 'fasta', 'knucleotide', 'mandelbrot',
             'nbody', 'pidigits', 'regexredux', 'revcomp', 'spectralnorm')
AUTHOR_WORKLOADS = ('binarytrees', 'fannkuchredux', 'mandelbrot', 'nbody', 'spectralnorm')
# Only this exact reusable service declaration was reviewed for exclusion.
GMP_HASH = 'dbd13e8f77526ce15c220657a8eb08ce26c55285c3ef3f670fd8acf0d117f539'
LITERAL = re.compile(r"""r"[^"]*"|b?"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|//.*""")
EFFECT = re.compile(r'\b(needs|fails|provide)\s*\{[^{}]*\}')
DIRECTIVE = re.compile(r'@\w+(?:\([^()]*\))?')
FIELD = re.compile(r'\b\w+\s*:')
ARM = re.compile(r'^(\s*)[\w.]+(?:\([^()]*\)|\s*\{[^{}]*\})?\s*=>')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def mask(line):
    # Keep one token even for literal-only rows. The interpolations in these
    # programs contain only value expressions, never statement blocks.
    code = LITERAL.sub(lambda m: ' ' * len(m[0]) if m[0].startswith('//')
                       else '_' + ' ' * (len(m[0]) - 1), line)
    if '"' in code or "'" in code:
        raise ValueError('Unrecognized literal: ' + line)
    return EFFECT.sub(lambda m: m[1].ljust(len(m[0])), code)


def owners(code, records, stack):
    """Produce (kind, column, units) events for a single original source line."""
    start = 0
    if code.lstrip().startswith('@'):
        if DIRECTIVE.sub('', code).strip():
            raise ValueError('Review same-line annotation and definition: ' + code)
        return [('directive', m.start() + 1, 1) for m in DIRECTIVE.finditer(code)]
    decl = re.fullmatch(r'\s*(?:priv|pub) struct \w+\s*\{([^{}]*)\}\s*', code)
    if stack and stack[-1] == 'enum':
        decl = re.fullmatch(r'\s*\w+\s*\{([^{}]*)\},?\s*', code)
    if decl:
        variant = stack and stack[-1] == 'enum'
        return ([('variant' if variant else 'struct', len(code) - len(code.lstrip()) + 1, 1)]
                + [('field', m.start() + 1, 1) for m in FIELD.finditer(code, decl.start(1))]
                + [('close', code.index('}') + 1, 1)])

    events = []
    # Match and catch patterns, including destructuring and `..`, belong to
    # one branch header. A braced arm already owns its opening delimiter.
    arm = ARM.match(code)
    if arm:
        col = len(arm[1]) + 1
        code = arm[1] + 'arm'.ljust(arm.end() - len(arm[1])) + code[arm.end():]
        if not code[arm.end():].lstrip().startswith('{'):
            events.append(('branch', col, 1))
            start = arm.end()

    def segment(end, header=False):
        part = code[start:end]
        text = part.strip()
        if not text:
            return
        if events and events[-1][0] == 'close' and re.fullmatch(r'[)\], ]+(?:\.to_u8\(\))?', text):
            return  # Suffix of a callback, parenthesized conditional or record.
        col = start + len(part) - len(part.lstrip()) + 1
        if header:
            # Continuation of the preceding wrapped function declaration.
            if text.startswith(('needs ', 'fails ')):
                events.append(('header-continuation', col, 0))
            else:
                events.append(('header', col, 1))
        else:
            # Tuple patterns bind together. Separate assignments do not.
            assignments = re.findall(r'(?<![=!<>])=(?![=>])', text)
            events.append(('statement', col, max(1, len(assignments))))

    for match in re.finditer(r'[{};\[\]]', code):
        index, token = match.start(), match[0]
        if token == '[':
            stack.append('array')
        elif token == ']':
            if stack.pop() != 'array':
                raise ValueError('Unbalanced array or slice: ' + code)
        elif token == ';':
            if stack and stack[-1] == 'array':
                continue  # [value; count] and [T; size]
            segment(index)
            start = index + 1
        elif token == '{':
            name = re.search(r'([\w.]+)\s*$', code[:index])
            prefix = code[:name.start()].rstrip() if name else ''
            if name and name[1] in records and not prefix.endswith(('->', 'struct')):
                stack.append('record')
                continue
            segment(index, header=True)
            stack.append('enum' if re.search(r'\benum\s+\w+\s*$', code[:index]) else 'block')
            start = index + 1
        else:
            kind = stack.pop()
            if kind == 'array':
                raise ValueError('Unbalanced brace: ' + code)
            if kind == 'record':
                # Retain the constructor but ignore its structural punctuation.
                if not code[:index].strip():
                    events.append(('literal-continuation', index + 1, 1))
                code = code[:index] + ' ' + code[index + 1:]
                continue
            segment(index)
            events.append(('close', index + 1, 1))
            start = index + 1
    segment(len(code))
    return events


def count(source):
    rows = [mask(line) for line in source.splitlines()]
    records = {'regex.CompileOptions', 'Tree.Node'}
    records.update(re.findall(r'\bstruct\s+(\w+)', '\n'.join(rows)))
    stack, counts, expansions = [], {}, []
    for number, (original, code) in enumerate(zip(source.splitlines(), rows), 1):
        if not code.strip():
            continue
        events = owners(code, records, stack)
        units = sum(n for _, _, n in events)
        counts[number] = units
        if units != 1:
            expansions.append(dict(line=number, units=units, extra_lines=units - 1,
                                   original=original, reason=', '.join(k for k, _, _ in events)
                                   or 'Standalone opening delimiter',
                                   events=[dict(kind=k, column=c, units=u) for k, c, u in events]))
    if stack:
        raise ValueError('Unclosed delimiter: ' + repr(stack))
    return counts, expansions


def unit(variant, benchmark):
    path = PACKET / 'source' / variant / (benchmark + '.blood')
    raw = path.read_bytes()
    source = raw.decode('utf-8')
    counts, expansions = count(source)
    result = dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(raw),
                  normalized_loc=sum(counts.values()), physical_loc=len(counts),
                  expansions=expansions, normalizer_review_status='source-specific-review')
    if (variant, benchmark) == ('fast', 'pidigits'):
        lines = raw.splitlines(keepends=True)
        first = lines.index(b'priv extern service Gmp {\n')
        last = lines.index(b'}\n', first)
        if sha(b''.join(lines[first:last + 1])) != GMP_HASH:
            raise ValueError('GMP binding changed, review application boundary')
        support = [counts[i] for i in range(first + 1, last + 2)]
        result.update(full_normalized_loc=result['normalized_loc'], full_physical_loc=len(counts),
                      support_line_ranges=[dict(start=first + 1, end=last + 1)],
                      support_loc=sum(support), support_physical_loc=len(support),
                      source_specific_review='Only the reusable GMP service declarations are excluded. '
                      'Initialization, resource cleanup, arithmetic and output all count.')
        result['normalized_loc'] = result['application_loc'] = sum(counts.values()) - sum(support)
        result['physical_loc'] = result['application_physical_loc'] = len(counts) - len(support)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify the retained report without writing')
    args = parser.parse_args()
    examples = [
        ('// no tokens\nlet s = "x; // { }" // comment', 1),
        ('let x = [0u8; 16]', 1), ('let (a, b) = f()', 1),
        ('x = 1; y = 2', 2), ('for i in 0..n { sum += i }', 3),
        ('if x {\n a()\n} else {\n b()\n}', 6),
        ('let a = if x { 1 } else { 2 }', 6),
        ('priv struct Node { l: Id, r: Id }\nlet n = Node { l, r }', 5),
        ('priv struct Id { raw: u64 }\npriv fn make() -> Id { Id { raw: 1 } }', 6),
        ('let result = provide { Gmp } { digits(n) }', 3),
        ('pub fn f()\n needs { Env } fails { Error } { use(x) }', 3),
        ('freq.with_value_mut(i) { mut n => n += 1 }', 3),
        ('@inline(always) @overflow(wrap)', 2),
        ('pub enum Tree {\n Empty,\n Node { left: Tree, right: Tree },\n}', 7),
        ('match t {\n Tree.Node { left, .. } => check(left),\n Tree.Empty => 0,\n}', 6),
        ('try {\n print()?\n} catch {\n std.sys.IoError { .. } => 1,\n}', 7),
        ('match x {\n .Some(s) => parse(s) catch {\n std.Overflow { .. } => { return 2 },\n },\n}', 8),
        ('pub struct S {\n a: u64,\n}\nfn make() -> S {\n S {\n a: 7,\n }\n}', 8),
        ('fn f(i: u64) -> f64 requires i < MAX {\n i.to_f64()\n}', 3),
    ]
    for source, expected in examples:
        if sum(count(source)[0].values()) != expected:
            raise ValueError('Source accounting fixture failed: ' + source)
    units = {f'{v}-{b}': unit(v, b) for v in ('compact', 'fast') for b in WORKLOADS}
    units.update({f'author-{b}': unit('author', b) for b in AUTHOR_WORKLOADS})
    report = dict(schema='blood-source-counts.v1', status='REVIEWED_EXACT_SOURCES', rule=RULE,
                  counter_sha256=sha(Path(__file__).read_bytes()), fixtures_verified=len(examples),
                  scope='Exact retained Blood sources. Physical and normalized LOC are application counts. '
                  'Written block headers, executable closing braces, independent statements, field declarations '
                  'and compiler directives count. Match and catch arm headers count separately from their bodies. '
                  'Pattern braces, effect lists, record construction and array separators are structural. '
                  'Original literal wrapping is retained. No native formatter or general grammar is certified.',
                  units=units)
    rendered = json.dumps(report, indent=2) + '\n'
    if args.check:
        if REPORT.read_text() != rendered:
            raise SystemExit('Blood source-count report differs from current sources or counter')
    else:
        REPORT.write_text(rendered)
    for key, entry in units.items():
        print(key, entry['normalized_loc'], entry['physical_loc'])


if __name__ == '__main__':
    main()
