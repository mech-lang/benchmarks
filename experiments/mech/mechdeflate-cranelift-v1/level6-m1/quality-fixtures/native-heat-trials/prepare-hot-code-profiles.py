"""Derive the compiler profiles for the sampled Level 6 loops."""

from argparse import ArgumentParser
from pathlib import Path
import re


PROFILES = {
    'hot-arithmetic': {'MECH_COMPACT_FOLD_PHASE_CHECKED_ARITHMETIC': 'all'},
    'hot-addresses': {'MECH_COMPACT_NORMALIZE_INDEXED_ADDRESSES': 'hoisted',
                      'MECH_COMPACT_NORMALIZE_COMPOSED_ADDRESSES': 'hoisted',
                      'MECH_COMPACT_HOIST_INDEXED_LOAD_BASES': 'all'},
    'hot-branch-flags': {'MECH_COMPACT_FOLD_INVERTED_CSET': 'select',
                         'MECH_COMPACT_BRANCH_ON_ZERO': '1',
                         'MECH_COMPACT_PHASE_BRANCH_ON_ZERO': 'all',
                         'MECH_COMPACT_FOLD_SINGLE_USE_CSET': 'all'},
}
PROFILES['hot-addresses-and-flags'] = PROFILES['hot-addresses'] | PROFILES['hot-branch-flags']
PROFILES['hot-late-routes'] = PROFILES['hot-addresses-and-flags'] | {
    'MECH_COMPACT_FORWARD_PHASE_ROUTES': 'all',
    'MECH_COMPACT_REFINE_PHASE_PREDICATES': 'all',
    'MECH_COMPACT_CARRY_BRANCH_OUTCOMES': 'thread:all',
}


def extend_profile(text, settings):
    marker = '  legacy: [\n'
    assert text.count(marker) == 1
    existing = set(re.findall(r'\bname:\s*"([^"]+)"', text))
    assert not existing.intersection(settings)
    rows = ''.join(f'    {{ name: "{name}" value: "{value}" }}\n' for name,value in settings.items())
    return text.replace(marker,marker + rows)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('profile',type=Path)
    cli.add_argument('destination',type=Path)
    args = cli.parse_args()
    text = args.profile.read_text()
    args.destination.mkdir(exist_ok=True)
    for variant,settings in PROFILES.items():
        (args.destination/f'{variant}.mcfg').write_text(extend_profile(text,settings))


if __name__ == '__main__':
    main()
