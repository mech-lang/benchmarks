"""Use the packed rejection loops with the sliding reference dictionary."""

from pathlib import Path
import runpy
import sys


def replace_once(source,old,new):
    assert source.count(old)==1,old
    return source.replace(old,new)


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    medium=runpy.run_path(str(Path(__file__).with_name('prepare-medium-split-search.py')))['HELPERS']
    helpers=medium.replace('level6-medium-', 'level6-reference-').replace('[u16]:1,75856','[u16]:1,98304')
    first=helpers.index('level6-reference-wide-candidate(')
    end=helpers.index('level6-reference-wide-walk(',first)
    finders=helpers[:first]
    finders=finders.replace('position<u64>, query<u64>', 'base<u64>, cutoff<u64>, query<u64>')
    finders=finders.replace('  live := node != 0u64 && node <= position\n','')
    finders=finders.replace('bits/wrapping-sub(node, 1u64)', 'bits/wrapping-add(base, node)')
    finders=replace_once(finders,
        '  difference := (live? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)',
        '  difference := bits/xor(query, word-readable(input, prior))')
    finders=replace_once(finders,'  matched := live && bits/and(difference, required) == 0u64',
                         '  matched := bits/and(difference, required) == 0u64')
    finders=replace_once(finders,
        '  near := (live? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)',
        '  near := prefix-readable(input, bits/wrapping-add(prior, tail)) == ending')
    finders=finders.replace('follow := live && !matched','follow := !matched')
    finders=finders.replace('history, input, position, query','history, input, base, cutoff, query')
    finders=finders.replace('next != 0u64','next > cutoff')
    finders=finders.replace('bits/wrapping-add(65536u64, node)','bits/wrapping-add(level6-chain-slot(node), 1u64)')

    project=helpers[first:end]
    project=replace_once(project,'position<u64>, query<u64>, node<u64>',
                         'position<u64>, base<u64>, cutoff<u64>, query<u64>, node<u64>')
    project=project.replace('history, input, position, query','history, input, base, cutoff, query')

    walker=helpers[end:]
    walker=replace_once(walker,'position<u64>, query<u64>', 'position<u64>, current<u64>, query<u64>')
    walker=replace_once(walker,'  visiting := node != 0u64 && best < nice',
                        '''  cutoff := current - 32768u64
  base := bits/wrapping-sub(position, current)
  visiting := node > cutoff && attempts != 0u64 && best < nice''')
    walker=replace_once(walker,'level6-reference-wide-candidate(history, input, position, query',
                        'level6-reference-wide-candidate(history, input, position, base, cutoff, query')
    walker=replace_once(walker,'bits/wrapping-sub(ordinal, 1u64)','bits/wrapping-add(base, ordinal)')
    walker=replace_once(walker,'level6-reference-wide-walk(history, input, position, query',
                        'level6-reference-wide-walk(history, input, position, current, query')
    walker=walker.replace('bits/wrapping-add(65536u64, ordinal)','bits/wrapping-add(level6-chain-slot(ordinal), 1u64)')
    walker=walker.replace('next != 0u64','next > cutoff')
    adapter="""level6-reference-paired-word(history<[u16]:1,98304>, input<[u8]>, position<u64>, current<u64>, query<u64>, maximum<u64>, nice<u64>, node<u64>, attempts<u64>, floor<u64>) => (out<level6-search-result>) :=
  word := level6-reference-wide-walk(history, input, position, current, query, maximum, nice, node, attempts, floor, 0u64)
  out := {history: history, length: bits/shift-right-wrap(word, 16u64), distance: bits/and(word, 65535u64)}.

"""
    marker='level6-reference-search(history<'
    source=replace_once(source,marker,finders+project+walker+adapter+marker)
    a=source.index(marker)
    b=source.index('level6-reference-probe(history<',a)
    body=source[a:b]
    body=replace_once(body,'  key := prefix-readable(input, position)',
                      '''  wide := maximum >= 8u64
  query := (wide? | true => word-readable(input, position) | false => bt-word32(prefix-readable(input, position)))
  key := bt-narrow32(query)''')
    body=replace_once(body,
        '  match := level6-reference-chain(history, input, position, current, key, bt-word16(head), attempts, floor, 0u64, maximum, nice)',
        '''  match := (wide?
    | true => level6-reference-paired-word(history, input, position, current, query, maximum, nice, bt-word16(head), attempts, floor)
    | false => level6-reference-chain(history, input, position, current, key, bt-word16(head), attempts, floor, 0u64, maximum, nice))''')
    destination.write_text(source[:a]+body+source[b:])


if __name__=='__main__':
    main()
