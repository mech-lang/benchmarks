"""Recompute the original public scores from raw, ordered, positive timings."""
import gzip,json,math,statistics
from itertools import permutations
from record_io import same,need,unique,canonical,load

def positive(ns):
    need(type(ns) in (int,float) and math.isfinite(ns) and ns>0,'invalid duration')
    return ns

def ratio(values):
    return statistics.geometric_mean(values)

def summary(times):
    return dict(wins=sum(r<1 for r in times.values()),total=len(times),
                misses={name:r for name,r in times.items() if r>=1})

def close(a,b):
    need(math.isclose(positive(a),positive(b),rel_tol=1e-13),'raw score disagreement')

def scores(root,refs,historical):
    results={}
    actors=['archive','candidate','libdeflate']
    def grab(level,kind,name,lines=False):
        if historical:
            path=root/f'level{level}-{kind}{name}.gz'
            with gzip.open(path) as f:raw=f.read()
        else:
            path=root/(f'warmed-{level}/'+name if kind=='batched-' else f'direct-{level}.json')
            raw=path.read_bytes()
        if lines:
            need(raw.endswith(b'\n'),'truncated warmed results')
            return [json.loads(r,object_pairs_hook=unique) for r in raw.splitlines()]
        return json.loads(raw,object_pairs_hook=unique)
    for level in [6,12]:
        def expected(group):
            return {r['case']:r for r in refs if int(r['level'])==level and r['group']==group}
        direct=grab(level,'','direct.json')
        same(direct['level'],level,'wrong direct level')
        results[level]=result={}
        for group,count in [('fixtures',81),('silesia',12)]:
            frozen=expected(group)
            rows=direct['suites'][group]['rows']
            same(len(rows),count,'direct coverage')
            same(set(rows)==set(frozen),True,'direct identities')
            times={}
            for i,(name,row) in enumerate(rows.items()):
                same([row['name'],row['first'],row['inflated']],[name,['mech','libdeflate'][i%2],True],'direct order')
                for role,prefix in [('mech','mech'),('libdeflate','c')]:
                    ref=frozen[name]
                    same([row[role]['bytes'],row[role]['sha256']],[int(ref[prefix+'_bytes']),ref[prefix+'_sha']],'direct stream')
                t=positive(row['mech']['ns'])/positive(row['libdeflate']['ns'])
                close(t,row['time_ratio'])
                times[name]=t
            result['direct_'+group]=summary(times)
        refs6=grab(level,'batched-','verified.json') if level==6 else None
        frozen=expected('fixtures')
        if refs6 is not None:
            same(sorted(refs6),sorted(frozen),'verified fixtures')
            for n,r in frozen.items():
                same(refs6[n],{a:dict(bytes=int(r[k+'_bytes']),sha256=r[k+'_sha']) for a,k in zip(actors,['mech','mech','c'])},'warmed streams')
        for reverse,direction in enumerate(['forward','reverse']):
            if level==6:
                data=grab(level,'batched-',direction+'.json')
                rows=list(data.items())
            else:
                rows=[(r['case'],r) for r in grab(level,'batched-',direction+'.jsonl',True)]
            names=list(direct['suites']['fixtures']['rows'])
            same([k for k,v in rows],names[::-1] if reverse else names,'warmed identities/order')
            times={}
            for name,row in rows:
                ref=frozen[name]
                index=names.index(name)
                order=actors.copy()
                n=int(ref['input_bytes'])
                if level==6:
                    if reverse:order.reverse()
                    calls=min(512,max(1,262144//max(1,n)))
                    same(sorted(row['warmup_ns']),sorted(actors),'warmup roles')
                    for v in row['warmup_ns'].values():positive(v)
                else:
                    if bool(index%2)!=bool(reverse):order.reverse()
                    calls=64 if n<=1024 else 1
                    def valid(r,actor,num):
                        profile=num==6*calls+1
                        need(r['warmup']==(num==0) and r['profile']==profile,'sample type')
                        same([r[k] for k in ('sample','case','input_bytes','prefix_bytes','raw_bytes')],
                             [num,name,n,int(ref['prefix_bytes']),int(ref['mech_bytes'])],'sample identity')
                        for k in ('input_alias_unchanged','borrowed_output_alias_unchanged','independent_inflation'):
                            need(r[k]==1,'invalid output')
                        if actor=='libdeflate':
                            need(r['version']=='1.26' and r['level']==12 and r['matches_reference_bytes'],'wrong reference')
                        else:
                            need(r['exact_reference'] and r['capacity']==int(ref['capacity']),'wrong candidate')
                        return positive(r['seconds'])
                    for actor in actors:
                        w=row['warmups'][actor]
                        need(w['calls']>0 and w['seconds']>=0.2,'incomplete warmup')
                        valid(w['observation'],actor,0)
                        valid(row['checks'][actor],actor,6*calls+1)
                same(row['calls_per_block'],calls,'calls')
                orders=list(map(list,permutations(order)))
                orders=orders[index%6:]+orders[:index%6]
                same([b['order']for b in row['blocks']],orders,'block rotation')
                ratios={actor:[] for actor in actors}
                for i,block in enumerate(row['blocks']):
                    if level==6:
                        ns=block['ns']
                    else:
                        obs=block['observations']
                        same(sorted(obs),sorted(actors),'actors')
                        ns={}
                        for a in actors:
                            same(len(obs[a]),calls,'observations')
                            ns[a]=statistics.median(valid(r,a,1+i*calls+j) for j,r in enumerate(obs[a]))
                        same(ns,block['medians'],'medians')
                    same(sorted(ns),sorted(actors),'roles')
                    for a in actors:ratios[a].append(positive(ns[a])/positive(ns['libdeflate']))
                saved=row['paired_time_over_libdeflate' if level==6 else 'ratio']
                for a in actors[:2]:close(ratio(ratios[a]),saved[a])
                times[name]=ratio(ratios['candidate'])
            result['warmed_'+direction]=summary(times)
    return results
