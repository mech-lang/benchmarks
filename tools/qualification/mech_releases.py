"""Pinned whole-process releases, in catalogue admission order."""
from dataclasses import dataclass
from pathlib import Path

from .mech_aot_build import VERSIONS


@dataclass(frozen=True)
class Release:
    folder: Path
    snapshot: str
    source_revision: str
    trials: int
    variants: tuple[str, ...]

    @property
    def revision(self):
        return VERSIONS[self.snapshot][0]

    @property
    def label(self):
        return 'Mech AOT · ' + self.revision[:10]

    @property
    def date(self):
        return self.folder.name.split('-')[0]

    @property
    def protocol(self):
        return 'mech_aot_' + self.date

    def directory(self, variant):
        return self.folder if variant == 'fast' else self.folder / variant


ARCHIVE = Path('experiments/mech/native-aot')
RELEASES = (
    Release(ARCHIVE / '20261223-08', '20261223-07', '768852c40a5c5a3ec6a7bfa3d0cf0c0028d7818d',
            8, ('fast', 'compact', 'short')),
    Release(ARCHIVE / '20261224-01', '20261224-01', '598be667e894a49f6cb8de7a220468206d5e3c96',
            12, ('fast',)),
)
REPORTS = {str(release.directory(variant) / 'runs.json'): release
           for release in RELEASES for variant in release.variants}
