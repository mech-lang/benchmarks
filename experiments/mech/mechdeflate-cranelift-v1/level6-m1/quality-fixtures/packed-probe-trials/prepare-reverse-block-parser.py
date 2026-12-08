"""Use the cheaper reverse path recurrence on a 32 KiB block."""

from pathlib import Path
import runpy
import sys


origin,destination=map(Path,sys.argv[1:])
source=origin.read_text()
huff=runpy.run_path(str(Path(__file__).with_name('diagnostic')/'short-encoding-cost.py'))
values=[max(0,i*6-huff['LENGTH_EXTRA'][huff['length_slot'][i]]) for i in range(259)]
assert len(values)==259
table='level6-reverse-length-gain := ['+' '.join(f'{n}u16' for n in values)+']\n\n'
parser=Path(__file__).with_name('reverse-block-parser.mec').read_text()
marker='level6-reference-compress-mixed(input<'
assert source.count(marker)==1
source=source.replace(marker,table+parser+marker)
old='        | false => level6-reference-compress(input, output)))).'
new='''        | false => ((length >= 32768u64 && length <= 4294967294u64)?
          | true => level6-reverse-compress(input, output, length)
          | false => level6-reference-compress(input, output))))).'''
assert source.count(old)==1
destination.write_text(source.replace(old,new))
