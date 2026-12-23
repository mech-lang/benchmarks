"""Relocate native Blood artifacts for the public release packet and bind relocated references."""
import argparse
import json
from pathlib import Path
from blood_evidence import PACKET, validate_report
from lean_run import ROOT, atom, sha


def publish(source):
    target = ROOT / PACKET / 'native-v1/ranked'
    source = source.resolve()
    full = json.loads((source / 'full.json').read_text())
    assert full['status'] == 'PASSED'
    for key in ('toolchain','bounded','inputs'):
        assert full[key + '_sha256'] == sha(source / (key + '.json'))
    compiler = json.loads((source / 'toolchain.json').read_text())['compiler']
    target.mkdir(exist_ok=False)
    for key in ('toolchain','bounded','inputs','full'):
        text = (source / (key + '.json')).read_text()
        text = text.replace(str(source / '.build'), '$BUILD').replace(compiler, '$BLOOD/blood')
        record = json.loads(text)
        for field in ('toolchain','bounded','inputs'):
            if field + '_sha256' in record:
                assert record[field + '_sha256'] == sha(source / (field + '.json'))
                record[field + '_sha256'] = sha(target / (field + '.json'))
        atom(target / (key + '.json'), record)
    results = validate_report(ROOT, True)
    print('Validated', len(results), 'programs and', sum(len(r['samples']) for r in results.values()), 'ranked observations')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    publish(parser.parse_args().source)

