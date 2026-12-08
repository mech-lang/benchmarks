"""Measure how many reference scans reach frequently repeated hash buckets."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import runpy


THRESHOLDS=(4,8,12,16,24,32)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('inventory',type=Path)
    args=cli.parse_args()
    parse=runpy.run_path(str(Path(__file__).with_name('medium-reference-cost.py')))['parse']
    report={}
    for case in json.loads(args.inventory.read_text()):
        if not 2048 < case['input_bytes'] < 10000:
            continue
        data=Path(case['input']).read_bytes()
        counters={name:Counter() for name in ('insertions','probes','visits','buckets')}
        tokens,base=parse(data,True)
        measured,total=parse(data,True,bucket_profile=counters)
        assert measured==tokens and total==base
        assert sum(counters['probes'].values())==base['probes']
        assert sum(counters['insertions'].values())==base['probes']+base.get('refill',0)
        assert sum(counters['visits'].values())==base.get('predecessors',0)
        thresholds={}
        for threshold in THRESHOLDS:
            thresholds[threshold]={
                'buckets_reaching_threshold':counters['insertions'][threshold-1],
                'hot_insertions':sum(count for depth,count in counters['insertions'].items() if depth>=threshold),
                'hot_probes':sum(count for depth,count in counters['probes'].items() if depth>=threshold),
                'visits_to_hot_buckets':sum(count for depth,count in counters['visits'].items() if depth>=threshold),
            }
        report[case['name']]={'reference':base,'thresholds':thresholds,'busiest_buckets':counters['buckets'].most_common(16)}
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
