"""Insert the bounded medium-text parser while retaining all dispatch paths."""

from pathlib import Path
import sys


origin, destination = map(Path, sys.argv[1:])
source = origin.read_text()
helpers = Path(__file__).with_name('medium-reference-parser.mec').read_text()
marker = 'level6-reference-compress-mixed(input<[u8]>'
fallback = '      | false => level6-reference-compress(input, output))).'
assert source.count(marker) == source.count(fallback) == 1
source = source.replace(marker, helpers + marker)
source = source.replace(fallback, '''      | false => (length < 10000u64?
        | true => level6-compress-medium(input, output, length)
        | false => level6-reference-compress(input, output)))).''')
destination.write_text(source)
