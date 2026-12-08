"""Freeze the qualified comparison and the exact source to sample."""

from hashlib import sha256
import json
from pathlib import Path


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    old = (root / 'latest-qualified.json').read_text()
    reference = json.loads(old)
    source = root / 'window-result-guards/early-advance'
    expected = json.loads((source/'build-pins.json').read_text())
    assert sha256(Path(reference['source']).read_bytes()).hexdigest() == expected['source_control']
    for path, key in ((source/'worker','worker'), (source/'program.mecb','canonical'),
                      (source/'compiler.mcfg','settings')):
        assert sha256(path.read_bytes()).hexdigest() == expected[key]
    (stage/'starting-qualification.json').write_text(old)
    (stage/'source-build.json').write_text(json.dumps({
        **reference,
        'qualified_worker': reference['worker'],
        'source': str(source/'fragment.mec'),
        'worker': str(source/'worker'),
        'artifact': str(source),
    }, indent=2)+'\n')


if __name__ == '__main__':
    main()
