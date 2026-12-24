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
    refinements: tuple[str, ...] = ()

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
        suffix = '' if 'fast' in self.variants else '_' + self.variants[0]
        return 'mech_aot_' + self.date + suffix

    def directory(self, variant):
        return self.folder / variant if variant in ('compact', 'short') else self.folder

    @property
    def refinement_report(self):
        return self.folder / 'refined/observations.json'

    def reports(self, variant):
        yield self.directory(variant) / 'runs.json'
        if self.refinements:
            yield self.refinement_report

    def report(self, variant, benchmark):
        if benchmark in self.refinements:
            return self.refinement_report
        return self.directory(variant) / 'runs.json'


ARCHIVE = Path('experiments/mech/native-aot')
RELEASES = (
    Release(ARCHIVE / '20261223-08', '20261223-07', '768852c40a5c5a3ec6a7bfa3d0cf0c0028d7818d',
            8, ('fast', 'compact', 'short')),
    Release(ARCHIVE / '20261224-01', '20261224-01', '598be667e894a49f6cb8de7a220468206d5e3c96',
            12, ('fast',)),
    Release(ARCHIVE / '20261224-02', '20261224-02', 'd264c914a313d343e34cebd02fc574cc16429b33',
            12, ('idiomatic',), ('binarytrees', 'fannkuchredux', 'fasta')),
)
REPORTS = {str(path): release for release in RELEASES for variant in release.variants
           for path in release.reports(variant)}
