"""The published M1 comparison can be checked without rerunning the workloads."""

import hashlib
import itertools
import json
import math
import shutil
import statistics
import tempfile
import unittest
from pathlib import Path

from baseline_cpu import framed_source
from baseline_report import FILES, collect, generate, key, verify
from multigrid_controls import controls
from multigrid_report import FOLLOWUP, compare
from portability import datasets
from run import ROOT

ARCHIVE = ROOT / "results/apple-m1-baselines"


def read(kernel):
    return json.loads((ARCHIVE / FILES[kernel]).read_text())


class BaselineTests(unittest.TestCase):
    def test_full_calls_and_normalization(self):
        observed = collect(ARCHIVE)
        primary = [r for r in observed if r["variant"] == "optimized"]
        self.assertEqual(
            [(r["workload"], r["dataset"]) for r in primary],
            [(r["workload"], r["dataset"]) for r in datasets(True)],
        )
        self.assertEqual(len(primary), 13)
        for row in observed:
            kernel = row["workload"]
            (src,) = [r for r in read(kernel)["runs"] if key(kernel, r) == row["dataset"]]
            self.assertEqual(row["workers"], 4 if kernel == "nbody" else 1)
            self.assertEqual(row["calls"], 2)
            self.assertEqual(row["mech_relative_to_mech"], 1)
            self.assertAlmostEqual(
                row["baseline_relative_to_mech"],
                statistics.mean(src["mech"]) / statistics.mean(src[row["variant"]]),
            )

    def test_multigrid_compiler_followup(self):
        current = json.loads((FOLLOWUP / FILES["mg"]).read_text())
        codegen = json.loads((FOLLOWUP / "codegen.json").read_text())
        self.assertIn(compare(current, codegen), (FOLLOWUP / "README.md").read_text())
        maps = codegen["range_run_maps"]
        self.assertEqual(len(set(m["header"] for m in maps)), 20)
        long_maps = [m for m in maps if m["steps"] > 64]
        self.assertEqual(len(long_maps), 6)
        self.assertTrue(all(m["reads"] == 22 for m in long_maps))
        first = current["runs"][0]
        for field, value in (
            ("input_sha256", "f" * 64),
            ("mech_residual", math.nextafter(first["mech_residual"], 0)),
        ):
            with self.subTest(field=field):
                changed = {**current, "runs": [dict(first, **{field: value}), *current["runs"][1:]]}
                with self.assertRaises(ValueError):
                    compare(changed, codegen)
        with self.assertRaises(ValueError):
            compare(current, dict(codegen, object_sha256="0" * 64))

    def test_multigrid_periodic_compiler_followup(self):
        folder = ROOT / "results/apple-m1-periodic"
        data = json.loads((folder / FILES["mg"]).read_text())
        codegen = json.loads((folder / "codegen.json").read_text())
        self.assertIn(compare(data, codegen, FOLLOWUP), (folder / "README.md").read_text())
        maps = codegen["range_run_maps"]
        self.assertEqual(len({m["header"] for m in maps}), 20)
        self.assertEqual(sum(m["periodic_dimensions"] == 3 for m in maps), 5)
        self.assertEqual(sum(m["pointwise"] for m in maps), 3)
        (loan,) = [m for m in maps if m["reuse"]]
        self.assertTrue(loan["pointwise"])
        self.assertEqual(loan["periodic_dimensions"], 3)
        prior = json.loads((FOLLOWUP / FILES["mg"]).read_text())
        for row, old in zip(data["runs"], prior["runs"], strict=True):
            self.assertLess(row["peak_payload_bytes"], old["peak_payload_bytes"])

    def test_multigrid_partial_sums(self):
        folder = ROOT / "results/apple-m1-partial-sums"
        data = json.loads((folder / FILES["mg"]).read_text())
        codegen = json.loads((folder / "codegen.json").read_text())
        prior = ROOT / "results/apple-m1-periodic"
        self.assertIn(compare(data, codegen, prior), (folder / "README.md").read_text())
        maps = codegen["range_run_maps"]
        self.assertEqual(len({m["header"] for m in maps}), 20)
        self.assertEqual(
            sorted((m["shared_expressions"], m["saved_vector_ops"]) for m in maps),
            [(0, 0)] * 15 + [(1, 6)] * 2 + [(2, 9)] * 3,
        )
        for m in maps:
            self.assertGreater(m["code_bytes"], 0)
            self.assertGreaterEqual(m["stack_bytes"], m["rolling_scratch_bytes"])
            self.assertEqual(m["rolling_scratch_bytes"], 65536 if m["shared_expressions"] else 0)
            if m["shared_expressions"]:
                self.assertEqual(m["periodic_dimensions"], 3)
        records = json.loads((folder / "controls.json").read_text())
        expected = {
            (n, kind, cycles): hashlib.sha256(buf).hexdigest()
            for n in (4, 8, 16, 32, 64)
            for kind, buf in controls(n)
            for cycles in (1, 2, 4, 7)
        }
        for row in records:
            key = row["n"], row["kind"], row["cycles"]
            self.assertEqual(row["input_sha256"], expected.pop(key))
            self.assertTrue(math.isfinite(float.fromhex(row["previous"])))
            self.assertEqual(row["previous"], row["current"])
        self.assertFalse(expected)
        checks = json.loads((folder / "order.json").read_text())
        for case in ("A", "B"):
            runs = [r for r in checks if r["dataset"] == case]
            names = ("previous", "current", "nas")
            self.assertCountEqual((tuple(r["order"]) for r in runs), itertools.permutations(names))
            for run in runs:
                self.assertEqual(list(run["seconds"]), run["order"])
                self.assertTrue(all(math.isfinite(t) and t > 0 for t in run["seconds"].values()))
            old, now, nas = (statistics.mean(r["seconds"][k] for r in runs) for k in names)
            self.assertIn(
                f"| {case} | {old:.3f} | {now:.3f} | {nas:.3f} | {old/now:.2f}× | {now/nas:.2f}× |",
                (folder / "README.md").read_text(),
            )

    def test_fast_math_failures_remain_visible(self):
        rows = collect(ARCHIVE)
        self.assertEqual(
            [
                (r["workload"], r["dataset"], r["variant"])
                for r in rows
                if r["validation"] == "timing only"
            ],
            [("nbody", "1k", "optimized"), ("nbody", "10k", "optimized")],
        )
        self.assertEqual(
            [r["dataset"] for r in rows if r["variant"] == "strict"], ["1k", "10k", "100k"]
        )

    def test_validated_outputs_required(self):
        changes = {
            "mg": ("mech_residual", math.nan),
            "attention": ("input_sha256", "0" * 64),
            "quickhull": ("mech_sha256", "0" * 64),
            "nbody": ("optimized_max_abs_error", 0),
        }
        for kernel, (field, value) in changes.items():
            with self.subTest(kernel=kernel):
                report = read(kernel)
                first = dict(report["runs"][0])
                first[field] = value
                with self.assertRaises(ValueError):
                    verify(kernel, report, first, "optimized")

    def test_rebuild_and_reject_mismatched_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for file in FILES.values():
                shutil.copyfile(ARCHIVE / file, tmp / file)
            generate(tmp)
            for file in ("comparison.csv", "comparison.md"):
                self.assertEqual((tmp / file).read_bytes(), (ARCHIVE / file).read_bytes())
            path = tmp / FILES["nbody"]
            for change in ("workers", "count", "duplicate", "nan", "version"):
                with self.subTest(change=change):
                    data = read("nbody")
                    if change == "workers":
                        data["workers"] = 1
                    if change == "count":
                        data["runs"][0]["mech"].pop()
                    if change == "duplicate":
                        data["runs"].append(data["runs"][0])
                    if change == "nan":
                        data["runs"][0]["optimized"][0] = math.nan
                    if change == "version":
                        data["mech_revision"] = "other"
                    path.write_text(json.dumps(data))
                    with self.assertRaises(ValueError):
                        collect(tmp)

    def test_frame_expansion_has_dynamic_fallback(self):
        text = framed_source(16)
        self.assertEqual(text.count("part := #Walk("), 1)
        self.assertEqual(text.count("part := #Level"), 16)
        self.assertIn("part := #LevelP(l, r, side)", text)
        self.assertIn("-> :Edge(a, pivot, left, push(", text)
