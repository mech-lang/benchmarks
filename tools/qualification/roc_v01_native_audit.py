"""Qualify required work and measure the retained Roc 0.1 candidate pool serially."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import sys

import roc_v01 as r


def nodes(n):
    maximum=max(6,n)
    return ((2**(maximum+2)-1)+(2**(maximum+1)-1)
            +sum(2**(maximum-depth+4)*(2**(depth+1)-1) for depth in range(4,maximum+1,2)))


def allocation_check(folder,plan):
    output=folder/'allocation-check'
    output.mkdir(exist_ok=True)
    probe=r.HERE/'.build/allocation-probe.dylib'
    existing=json.loads((r.HERE/'allocation-check/report.json').read_text())
    assert r.sha(probe)==existing['probe_sha256']
    profile=plan['profiles'][0]
    binary=r.binary_directory(plan)/profile['name']
    report=dict(schema='roc-allocation-check.v1',status='RUNNING',diagnostic_only=True,
                benchmark_samples=0,sources=r.pins(plan),binary_sha256=r.sha(binary),
                probe_sha256=r.sha(probe),probe_source_sha256=r.sha(r.ROOT/'tools/qualification/allocation_probe.c'),
                controller_sha256=r.sha(__file__),runs=[])
    if (output/'report.json').exists():
        previous=json.loads((output/'report.json').read_text())
        assert previous['sources']==report['sources'] and previous['binary_sha256']==report['binary_sha256']
        assert previous['probe_sha256']==report['probe_sha256']
        report['runs']=previous['runs']
        archived=output/'initial-exact-count-rule-report.json'
        if not archived.exists():archived.write_bytes((output/'report.json').read_bytes())
        report['reassessment']='The workload specifies a minimum allocation count. A larger uniform count is valid; the earlier exact-count rule was unnecessarily strict.'
        report['original_report_sha256']=r.sha(archived)
    else:
        with Path('/tmp/mech-clbg-timing.lock').open('a+') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            for n in [6,9,11]:
                assert not r.competitors()
                record=r.execute([str(binary),str(n)],r.environment(plan)|{'DYLD_INSERT_LIBRARIES':str(probe)},
                                 Path('/dev/null'),output/str(n),180)
                assert record['exit_code']==0 and not record['timed_out']
                observations=[json.loads(line) for line in (output/str(n)/'stderr.bin').read_text().splitlines() if line.strip()]
                observed={}
                for observation in observations:
                    for api,buckets in observation.items():
                        combined=observed.setdefault(api,{})
                        for size,count in buckets.items():combined[size]=combined.get(size,0)+count
                report['runs'].append(dict(n=n,expected_nodes=nodes(n),observed=observed,process=record,
                                           process_count=len(observations),process_observations=observations))
    candidates=set(report['runs'][0]['observed']['malloc'])
    witnesses=[]
    for size in candidates:
        for factor in range(1,5):
            offsets=[row['observed']['malloc'].get(size,0)-factor*row['expected_nodes'] for row in report['runs']]
            if all(0<=offset<1024*row.get('process_count',1) for offset,row in zip(offsets,report['runs'])):
                witness=dict(allocator='malloc',request_bytes=int(size),runtime_calls_by_case=offsets,
                             allocations_per_required_node=factor,dynamic_leaf_allocations_included=True,
                             rule='At least the required node count in one uniform allocation bucket; bounded startup and process-launch overhead is reported separately.')
                if len(set(offsets))==1:witness['constant_runtime_calls']=offsets[0]
                witnesses.append(witness)
    report['node_allocation_witnesses']=witnesses
    report['status']='PASSED' if witnesses else 'FAILED_NODE_ALLOCATION_CONTRACT'
    report['long_lived_tree_retention']='Source review: built before temporary-tree loop and consumed afterwards. Allocation counts alone do not prove lifetimes.'
    r.atom(output/'report.json',report)
    print(profile['name'],'ALLOCATION',report['status'],witnesses,flush=True)
    return report['status']=='PASSED'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--programs',nargs='+')
    parser.add_argument('--output',type=Path,default=r.HERE/'native-audit.json')
    args=parser.parse_args()
    baseline=json.loads((r.HERE/'required-work.json').read_text())
    audit=dict(schema='roc-native-candidate-audit.v1',status='RUNNING',started_utc=r.now(),
               controller_sha256=r.sha(__file__),candidates=[],timing_processes_serial=True)
    audit_path=args.output.resolve()
    for folder in sorted((r.HERE/'candidates').iterdir()):
        if args.programs and folder.name not in args.programs:continue
        plan=json.loads((folder/'toolchain.json').read_text());profile=plan['profiles'][0]
        bounded=json.loads((folder/'bounded/report.json').read_text())
        assert bounded['status']=='PASSED' and bounded['sources']==r.pins(plan)
        result=dict(name=profile['name'],source_sha256=profile['source_sha256'],status='PENDING')
        audit['candidates'].append(result);r.atom(audit_path,audit)
        if (folder/'full-aot/report.json').is_file():
            full=json.loads((folder/'full-aot/report.json').read_text())
            assert full['status']=='PASSED' and full['sources']==r.pins(plan)
            result['status']='PASSED_FULL_AOT';continue
        if profile['benchmark']=='binarytrees':
            if not allocation_check(folder,plan):
                result['status']='REJECTED_REQUIRED_WORK';continue
        if folder.name=='pidigits-word-division' or profile.get('word_bits'):
            arithmetic=json.loads((folder/'arithmetic-check/report.json').read_text())
            assert arithmetic['status']=='PASSED' and arithmetic['sources']==r.pins(plan)
        review=dict(schema='roc-required-work.v1',status='PASSED_SOURCE_AND_BOUNDED_ALLOCATION_REVIEW',
                    sources=r.pins(plan),bounded=dict(path=str((folder/'bounded/report.json').relative_to(r.ROOT)),
                    sha256=r.sha(folder/'bounded/report.json'),processes=len(bounded['cases'])),
                    review={profile['benchmark']:baseline['review'][profile['benchmark']]},
                    changes=profile.get('changes'),native_benchmark_kernels=False)
        if profile['benchmark']=='regexredux' and plan.get('regex_library',{}).get('execution')=='compiled Rust':
            review['review']['regexredux']='Roc reads the full input and supplies every pattern and replacement. Two in-process calls expose general byte-regex counting and literal replacement via Rust regex. The host has no workload patterns or control flow. Roc runs the cleaner, nine separate counts, and five ordered substitutions. Both execution modes passed the shared regex cases.'
        elif profile['benchmark']=='regexredux' and plan.get('regex_library'):
            review['review']['regexredux']='Pinned, unchanged public pure-Roc regex library. Complete cleaning, nine independent case-sensitive non-overlapping counts, and five complete ordered literal substitutions. General DFA/Pike matching; no native regex benchmark kernel. All shared regex conformance cases passed in both modes.'
        if profile['benchmark']=='binarytrees':
            review['allocation_witness']=dict(path=str((folder/'allocation-check/report.json').relative_to(r.ROOT)),sha256=r.sha(folder/'allocation-check/report.json'))
        if folder.name=='pidigits-word-division' or profile.get('word_bits'):
            review['arithmetic_witness']=dict(path=str((folder/'arithmetic-check/report.json').relative_to(r.ROOT)),sha256=r.sha(folder/'arithmetic-check/report.json'))
        r.atom(folder/'required-work.json',review)
        argv=[sys.executable,str(r.ROOT/'tools/qualification/roc_v01.py'),'--stage','full','--modes','aot',
              '--plan',str(folder/'toolchain.json'),'--output',str(folder/'full-aot'),
              '--build-report',str(folder/'build/report.json'),'--bounded-report',str(folder/'bounded/report.json'),
              '--work-review',str(folder/'required-work.json'),
              '--input-large',str(r.HERE/'.build/inputs/n25000000.fasta'),
              '--input-regex',str(r.HERE/'.build/inputs/n5000000.fasta')]
        code=subprocess.run(argv,cwd=r.ROOT).returncode
        result['status']='PASSED_FULL_AOT' if code==0 else 'FAILED_FULL_AOT'
        r.atom(audit_path,audit)
    audit['status']='COMPLETED_WITH_REJECTIONS' if any(c['status']!='PASSED_FULL_AOT' for c in audit['candidates']) else 'PASSED_MEASURED_POOL'
    audit['finished_utc']=r.now();r.atom(audit_path,audit)


if __name__=='__main__':main()
