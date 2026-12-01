"""Check the candidate's actual bigint helpers against Python integer arithmetic."""
import fcntl
import hashlib
import argparse
import json
from pathlib import Path
import random
import sys

import roc_v01 as r

WORD_BITS=32


def encode(value):
    words=[]
    magnitude=abs(value)
    while magnitude:
        words.append(str(magnitude & ((1<<WORD_BITS)-1)))
        magnitude >>= WORD_BITS
    return ','.join([str(int(value<0)),*words])


def fixtures():
    rng=random.Random(20261201)
    cases=[]
    for bits in [1,2,31,32,33,63,64,65,96,127,128,129,256,512,1024]:
        for divisor in [1,(1<<bits)-1,1<<(bits-1),(1<<(bits-1))+1]:
            for quotient in [0,1,0xffffffff,0x100000001]:
                numerator=divisor*quotient+rng.randrange(divisor)
                cases.append((numerator,divisor,rng.choice([0,1,0xffffffff,0x100000000,0xffffffffffffffff])))
    for _ in range(240):
        a=rng.getrandbits(rng.choice([1,32,64,128,256,512,1024]))
        b=rng.getrandbits(rng.choice([1,32,64,128,256,512])) or 1
        cases.append((a*rng.choice([-1,1]),b*rng.choice([-1,1]),rng.getrandbits(64)))
    return cases


def main():
    global WORD_BITS
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',default='pidigits-word-division')
    args=parser.parse_args()
    root=r.ROOT
    here=r.HERE
    folder=here/'candidates'/args.candidate
    plan=json.loads((folder/'toolchain.json').read_text())
    WORD_BITS=plan['profiles'][0].get('word_bits',32)
    source=root/plan['profiles'][0]['source']
    text=source.read_text()
    helpers=text[text.index('get ='):text.index('extract =')]
    work=here/'.build/probes'/args.candidate
    work.mkdir(parents=True,exist_ok=False)
    probe=work/'source.roc'
    probe.write_text('app [main!] { pf: platform "../../../.build/platform/main.roc" }\nimport pf.Stdout\nimport pf.Stdin\n'+helpers+'''
parse = |text| {
    words = text.split_on(",").map(|word| U64.from_str(word).ok_or(0))
    big(words.first().ok_or(0) == 1, words.drop_first(1))
}
render = |value| {
    sign = if value.negative { "1" } else { "0" }
    words = Str.join_with(value.digits.map(U64.to_str), ",")
    if value.digits.is_empty() { sign } else { "${sign},${words}" }
}
main! = |_args| {
    input = Stdin.read_to_end!()?
    rows = Str.from_utf8_lossy(input).split_on("\\n").keep_if(|line| line.count_utf8_bytes() > 0)
    for row in rows {
        fields = row.split_on("|")
        a = parse(get(fields, 0))
        b = parse(get(fields, 1))
        factor = U64.from_str(get(fields, 2)).ok_or(0)
        quotient = big_floor(a, b)
        product = big_mul(a, factor)
        Stdout.write!("${render(quotient)}|${render(product)}\\n")?
    }
    Ok({})
}
''')
    output=folder/'arithmetic-check'
    output.mkdir(exist_ok=False)
    cases=fixtures()
    stdin=output/'input.txt'
    stdin.write_text(''.join(f'{encode(a)}|{encode(b)}|{factor}\n' for a,b,factor in cases))
    expected=output/'expected.txt'
    expected.write_text(''.join(f'{encode(a//b)}|{encode(a*factor)}\n' for a,b,factor in cases))
    binary=work/'probe'
    report=dict(schema='roc-bigint-check.v1',status='RUNNING',diagnostic_only=True,word_bits=WORD_BITS,
                benchmark_samples=0,sources=r.pins(plan),fixture_seed=20261201,
                helper_source_sha256=hashlib.sha256(helpers.encode()).hexdigest(),
                probe_source_sha256=r.sha(probe),controller_sha256=r.sha(__file__),cases=len(cases),
                expected_sha256=r.sha(expected),input_sha256=r.sha(stdin),reference='Python arbitrary-precision signed // and *')
    with Path('/tmp/mech-clbg-timing.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert not r.competitors()
        record=r.execute([plan['compiler'],'build','--opt=speed','--jobs=1','--output='+str(binary),str(probe)],
                         r.environment(plan),Path('/dev/null'),output/'build',180)
        report['build']=record
        if record['exit_code'] or record['timed_out']:
            report['status']='BUILD_FAILED';r.atom(output/'report.json',report)
            print((output/'build/stderr.bin').read_text());raise SystemExit(1)
        assert not r.competitors()
        record=r.execute([str(binary)],r.environment(plan),stdin,output/'native',180)
        report['native']=record
        valid=record['exit_code']==0 and not record['timed_out'] and r.sha(output/'native/stdout.bin')==r.sha(expected)
        report['status']='PASSED' if valid else 'FAILED'
        report['binary_sha256']=r.sha(binary)
        r.atom(output/'report.json',report)
        print('BIGINT',report['status'],len(cases),'signed division and multiplication cases',flush=True)
        if not valid:raise SystemExit(1)


if __name__=='__main__':main()
