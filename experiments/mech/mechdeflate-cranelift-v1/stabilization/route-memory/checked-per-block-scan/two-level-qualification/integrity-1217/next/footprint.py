"""Rebuild per-call work and memory counters from the instrumented diagnostic files."""
from pathlib import Path
import sys,csv

def require(value,what):
    if not value:
        raise ValueError(what)

def recount(base):
    totals={}
    for name in ('observed','direct'):
        folder=base/'probes'/name
        seen=set()
        with (folder/'counts.csv').open() as f:
            for r in csv.DictReader(f):
                k=tuple(r[x] for x in ('level','group','name','bytes'))
                prefix='-'.join(k)
                require(prefix not in seen,'duplicate point')
                seen.add(prefix)
                vals=(folder/(prefix+'.raw')).read_text().split()
                require(vals==[r[x] for x in ('output','src','prefix','compressed','faults','rss')],'changed output or input')
                *buffers,tail=(folder/(prefix+'.mem')).read_text().splitlines()
                require(tail.split()==['heap']+[r[k] for k in ('parallel_batches','workers','allocations','requested_bytes','zero_bytes','peak_payload','copied','work')],'accounting')
                mapped=0
                for item in buffers:
                    tag,size,stride,zero,pages=item.split()
                    require(tag=='backing' and int(size)>0 and int(stride)>0 and zero in ('false','true') and pages in ('false','true'),'backing')
                    if pages=='true':mapped+=int(size)
                require(mapped==int(r['mapped']),'mapped allocation')
                if name=='observed':
                    totals[k]=r
                else:
                    prior=totals.pop(k)
                    for field in ('src','prefix','output','compressed'):
                        require(r[field]==prior[field],field)
                    for field in ('work','copied','allocations','requested_bytes','peak_payload'):
                        require(int(r[field])<=int(prior[field]),field)
        require(len(seen)==354,'probe coverage')
        for ext in ('raw','mem'):
            require({x.stem for x in folder.glob('*.'+ext)}==seen,'extra or missing probes')
    require(not totals,'unmatched record')
    print('354 paired traces, identical inputs and streams, no increase in work, payload, allocations or copied bytes')
if __name__=='__main__':
    recount(Path(sys.argv[1]))
