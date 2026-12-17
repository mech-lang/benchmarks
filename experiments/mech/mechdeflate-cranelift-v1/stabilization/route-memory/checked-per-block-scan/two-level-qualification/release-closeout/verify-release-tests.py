#!/usr/bin/env python3
"""Exercise the same executable under -O with copy-on-write retained evidence."""
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from support import HERE, PHASES, read, require, same, sha, write

ZERO = '0'*64


def check(folder, label, why):
    proc = subprocess.run([sys.executable,'-B','-O',HERE/'verify-release.py',folder],
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    result = read(folder/'verdict.json')
    if why is None:
        # Performance failure is not an integrity failure. Never promote it.
        if result['states']['integrity']=='failed' and 'zero individual timing' in result.get('reason',''):
            same(proc.returncode,1,'zero-tick refusal')
            print('unmodified rejected:',result['reason'],flush=True)
            return result
        same(result['states']['integrity'],'passed',proc.stdout[-1500:])
        same(proc.returncode,0 if result['overall']=='accepted' else 2,label)
    else:
        require(proc.returncode==1 and result['overall']=='rejected' and why in result.get('reason',''),
                f'{label}: unexpected result {proc.stdout[-1200:]}')
    print(label,proc.returncode,result['overall'],why or result['states'],flush=True)
    return result


def main(root):
    original = check(root,'unmodified',None)
    with tempfile.TemporaryDirectory(prefix='release-negatives-',dir=root.parent) as tmp:
        base = Path(tmp)/'copy'
        # No writes to shared files. All mutations below replace directory
        # entries. Use fresh inodes for verdicts and for the altered files.
        shutil.copytree(root,base,symlinks=True,copy_function=os.link,
                        ignore=shutil.ignore_patterns('link-target','unit-target','verdict.json'))
        bad = 'performance file inventory'
        def case(label, changes, why=bad):
            write(base/'verdict.json',dict(overall='accepted'))
            for name,data in changes.items():
                target = base/name
                if target.exists():
                    target.unlink()
                if data is not None:
                    target.write_bytes(data)
            check(base,label,why)
            for name in changes:
                (base/name).unlink(missing_ok=True)
                if (root/name).exists():
                    os.link(root/name,base/name)

        # Change the actual relocated bytes even with a consistent metadata
        # chain. All modifications use new inodes in the temporary copy.
        fake = Path(tmp)/'relocated'
        info = read(root/'identity.json')
        shutil.copytree(info['paths']['relocated'],fake)
        archive = fake/'lib/libmechdeflate.a'
        archive.unlink()
        archive.write_bytes(b'!<arch>\n')
        info['paths'].update(run=str(base),relocated=str(fake))
        write(base/'identity.json',info)
        prior = {}
        for phase in PHASES[:-1]:
            name = phase+'.receipt.json'
            data = read(base/name)
            data.update(identity=sha(base/'identity.json'),prior=prior.copy())
            write(base/name,data)
            prior[phase]=sha(base/name)
        write(base/'verdict.json',dict(overall='accepted'))
        check(base,'changed actual archive with consistent receipt chain','relocation differs')
        for name in ['identity.json',*(phase+'.receipt.json' for phase in prior)]:
            (base/name).unlink()
            os.link(root/name,base/name)

        case('changed archived package',{'mechdeflate.tar.gz':b'invalid'},'functional file inventory')
        for key in ('candidate_archive','driver_sha256'):
            edited = {}
            for phase in ('functional','smoke','performance'):
                name = phase+'.receipt.json'
                obj = read(root/name)
                result = obj['result']
                bindings = [result['drivers']] if phase=='functional' else [r['links'] for r in result]
                for record in bindings:
                    for row in record['links'].values():
                        if key in row:
                            row[key] = ZERO
                edited[name] = json.dumps(obj).encode()
                if phase=='functional':
                    case('zero '+key,dict(edited),'prerequisites')
            case('same wrong '+key+' in all bindings',edited,'prerequisites')
        for name in ('production-consumer','production-consumer.map','observe.dylib'):
            case('changed '+name,{name:b'invalid'},'functional file inventory')
        for name in ('fixture-worker','level6-actor','silesia-worker','level6-link-map.txt','fixture-link-map.txt'):
            case('changed '+name,{'public-drivers/'+name:b'invalid'},'functional file inventory')
        for name in ('level6-binding.json','level12-binding.json'):
            spec = read(root/'public-drivers'/name)
            spec['archive']['sha256'] = ZERO
            case('archive '+name,{'public-drivers/'+name:json.dumps(spec).encode()},'functional file inventory')
        binding = read(root/'public-drivers/level12-binding.json')
        binding['level'] = 6
        case('wrong worker level',{'public-drivers/level12-binding.json':json.dumps(binding).encode()},
             'functional file inventory')
        for key in ('fixture_cases','fixture_oracle_sha256','silesia_inputs','schedule','smoke'):
            name = 'level12-full/inputs.json'
            obj = read(root/name)
            if key=='schedule':
                obj[key]['session-2'].pop()
            elif key=='smoke':
                obj[key]=True
            elif isinstance(obj[key],dict):
                obj[key].pop(next(iter(obj[key])))
            else:
                obj[key]=ZERO
            case('changed '+key,{name:json.dumps(obj).encode()})
        name = 'level6-full/session-01.jsonl.gz'
        case('missing session',{name:None})
        for label in ('missing case','duplicate','bad ratio','negative','zero','nan','infinity','missing slot'):
            rows = [json.loads(line) for line in gzip.decompress((root/name).read_bytes()).splitlines()]
            row = rows[1]['row']
            if label=='missing case':
                rows.pop(1)
            elif label=='duplicate':
                rows[2] = rows[1]
            elif label=='bad ratio':
                row['paired_time_over_libdeflate']['mech'] += 0.01
            elif label=='missing slot':
                row['blocks'].pop()
            else:
                row['blocks'][0]['ns']['mech'] = {'negative':-1,'zero':0,'nan':float('nan'),
                                                   'infinity':float('inf')}[label]
            case(label,{name:gzip.compress(('\n'.join(map(json.dumps,rows))+'\n').encode())})
        leg = 'level12-full/session-1/forward-A/'
        for name in ('archive','F','roc','libdeflate','binding.json'):
            case('changed batch '+name,{'batch-v2/'+name:b'invalid'},'functional file inventory')
        case('missing batch observations',{leg+'fixtures/empty/raw.tsv.gz':None})
        case('missing L12 leg',{leg+'completed.json':None})
        case('missing L12 warmup',{leg+'fixtures/empty/warmups.json':None})
        for level in ('6','12'):
            name = 'level'+level+'-full/summary.json'
            obj = read(root/name)
            if level=='6':
                obj['simultaneous_coverage_lower_bound']=1
            else:
                obj['performance_passed']=not obj['performance_passed']
            case('summary '+level,{name:json.dumps(obj).encode()})
    same(read(root/'verdict.json'),original,'original verdict changed')
    require(original['overall']=='accepted','unmodified run did not qualify')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(strict=True))
