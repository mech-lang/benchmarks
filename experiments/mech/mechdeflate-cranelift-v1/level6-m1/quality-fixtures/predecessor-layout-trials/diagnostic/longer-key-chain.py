"""Measure size and candidate work with a short head and a longer hash chain."""

from argparse import ArgumentParser
from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy


GROUP_WIDTHS=(5,6)
DEPTHS=((1,2),(1,4),(2,4),(2,8),(4,8),(4,12),(4,16),(8,16))


def parse(data, minimum, width, short_depth, long_depth, skip_short):
    end=len(data)
    short_heads={}
    long_heads={}
    short_links={}
    long_links={}
    counts=Counter()

    def key(position, size):
        return int.from_bytes(data[position:position+size], 'little')

    def index(position):
        word=key(position,4)
        short_slot=0 if position==0 else ((word*506832829)&0xffffffff)>>16
        a=short_heads.get(short_slot,-1)
        short_heads[short_slot]=position
        short_links[position]=a
        b=-1
        if end-position>=width:
            suffix=key(position,width)
            long_slot=((suffix*11400714819323198485)&0xffffffffffffffff)>>48
            b=long_heads.get(long_slot,-1)
            long_heads[long_slot]=position
            long_links[position]=b
        counts['indexed']+=1
        return a,b

    def try_chain(position, node, links, checks, prefix_size, maximum, nice, best, distance, previous, label):
        query=data[position:position+prefix_size]
        seen=set()
        for _ in range(checks):
            if node < 0 or best >= nice:
                break
            counts[label]+=1
            if node not in previous and data[node:node+prefix_size]==query:
                seen.add(node)
                length=prefix_size
                while length<maximum and data[node+length]==data[position+length]:
                    length+=1
                if length>best or (length==best and distance and position-node<distance):
                    best,distance=length,position-node
            node=links[node]
        return best,distance,seen

    def probe(position, floor, lazy):
        available=end-position
        if available<5:
            return floor,0
        counts['probes']+=1
        maximum=min(available,258)
        nice=min(65,maximum)
        short,long=index(position)
        budget=long_depth if not lazy else max(1,long_depth//2)
        initial=short_depth if not lazy else max(1,short_depth//2)
        if skip_short and available>=width and floor+1>=width:
            best,distance,seen=floor,0,set()
            counts['long_only_probes']+=1
        else:
            best,distance,seen=try_chain(position,short,short_links,initial,4,maximum,nice,floor,0,(), 'short_visits')
        if available>=width:
            best,distance,_=try_chain(position,long,long_links,budget,width,maximum,nice,best,distance,seen,'long_visits')
        return best,distance

    tokens=[]
    position=0
    while end-position>=5:
        length,distance=probe(position,minimum-1,False)
        if not distance:
            position+=1
            continue
        while length<min(end-position,65):
            floor=length if distance<=4 and length!=4 else length-1
            alternative,nearby=probe(position+1,floor,True)
            if not nearby or alternative<length or 4*(alternative-length)+distance.bit_length()<=nearby.bit_length()+2:
                break
            position+=1
            length,distance=alternative,nearby
        tokens.append([position,length,distance])
        stop=position+length
        if end-stop>=5:
            for previously in range(position+1+int(length<min(end-position,65)),stop):
                index(previously)
        position=stop
    return tokens,dict(counts)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('inventory',type=Path)
    cli.add_argument('victories',type=Path)
    args=cli.parse_args()
    here=Path(__file__).resolve().parent
    reference=runpy.run_path(str(here/'medium-reference-cost.py'))
    encode=runpy.run_path(str(here/'short-encoding-cost.py'))['encode_cost']
    pinned=json.loads(args.victories.read_text())
    report={}
    for case in json.loads(args.inventory.read_text()):
        name=case['name']
        if not 2048<case['input_bytes']<10000:
            continue
        data=Path(case['input']).read_bytes()
        minimum=reference['initial_floor'](data)
        ref,work=reference['parse'](data,True)
        size=(sum(encode(data,ref))+7)//8
        limit=pinned[name]['libdeflate']['bytes']
        results=[]
        for width,(short,long),skip in product(GROUP_WIDTHS,DEPTHS,(False,True)):
            tokens,detailed=parse(data,minimum,width,short,long,skip)
            compressed=(sum(encode(data,tokens))+7)//8
            visits=detailed.get('short_visits',0)+detailed.get('long_visits',0)
            results.append({'width':width,'short_depth':short,'long_depth':long,'skip_short':skip,'bytes':compressed,
                            'visits':visits,'work':detailed})
        report[name]={'reference_bytes':limit,'modeled_reference_bytes':size,'reference_work':work,'options':results}
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
