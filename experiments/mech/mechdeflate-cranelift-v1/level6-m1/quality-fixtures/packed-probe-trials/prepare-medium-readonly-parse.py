"""Keep precomputed history separate from the consumed frequency buffer."""

from pathlib import Path
import sys


def replace_once(source,old,new):
    assert source.count(old)==1,old
    return source.replace(old,new)


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    first=source.index('<level6-medium-probe> :=')
    end=source.index('// Heads use the original 16-bit hash.',first)
    source=source[:first]+source[end:]
    first=source.index('level6-medium-increment(')
    end=source.index('// The query and its predecessor',first)
    counts=source[first:end].replace('[u16]:1,75856','[u16]:1,320').replace('75537u64','1u64')
    counts='''level6-medium-empty-counts() => (out<[u16]:1,320>) :=
  out := [0u16 | i <- 0u64..=319u64].

'''+counts
    source=source[:first]+counts+source[end:]
    source=replace_once(source,'attempts<u64>) => (out<level6-medium-probe>) :=',
                        'attempts<u64>) => (out<u64>) :=')
    source=replace_once(source,'  out := {history: history, word: match}.','  out := match.')

    first=source.index('<level6-medium-tallied>')
    end=source.index('level6-medium-empty-history()',first)
    parser=source[first:end]
    parser=parser.replace('{history<[u16]:1,75856> tokens<[u64]>','{counts<[u16]:1,320> tokens<[u64]>')
    parser=parser.replace('history<[u16]:1,75856>, input<[u8]>, tokens<[u64]>',
                          'history<[u16]:1,75856>, input<[u8]>, counts<[u16]:1,320>, tokens<[u64]>')
    parser=replace_once(parser,'    | false => {history: history, word: 0u64})','    | false => 0u64)')
    parser=parser.replace('probe.word','probe')
    parser=replace_once(parser,
        '  counted := (literal? | true => level6-medium-increment(probe.history, byte-readable(input, literal-at)) | false => probe.history)',
        '  counted := (literal? | true => level6-medium-increment(counts, byte-readable(input, literal-at)) | false => counts)')
    parser=parser.replace('{history: result, tokens: next','{counts: result, tokens: next')
    parser=parser.replace('level6-medium-turn(history, input, tokens,','level6-medium-turn(history, input, counts, tokens,')
    parser=parser.replace('{history: level6-medium-tally-tail(history,','{counts: level6-medium-tally-tail(counts,')
    parser=parser.replace('level6-medium-parse(step.history, input, step.tokens,','level6-medium-parse(history, input, step.counts, step.tokens,')
    parser=parser.replace('{history: step.history, tokens: step.tokens}','{counts: step.counts, tokens: step.tokens}')
    source=source[:first]+parser+source[end:]
    first=source.index('// The two 32-bit price lanes')
    end=source.index('level6-compress-medium(input',first)
    writer=source[first:end].replace('[u16]:1,75856','[u16]:1,320').replace('75537u64','1u64')
    source=source[:first]+writer+source[end:]
    source=replace_once(source,'  history := level6-medium-increment(indexed, 256u64)',
                        '  counts := level6-medium-increment(level6-medium-empty-counts(), 256u64)')
    source=replace_once(source,'  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum, 0u64)',
                        '  parsed := level6-medium-parse(indexed, input, counts, tokens, 0u64, length, minimum, 0u64)')
    source=replace_once(source,'parsed.tokens, parsed.history)','parsed.tokens, parsed.counts)')
    source=source.replace('[u16]:1,75856','[u16]:1,75536').replace('0u64..=75855u64','0u64..=75535u64')
    destination.write_text(source)


if __name__=='__main__':
    main()
