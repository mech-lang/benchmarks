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
from multigrid_report import FOLLOWUP, compare, input_blocks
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
        self.check_grid_controls(folder)

    def test_multigrid_block_and_row_reuse(self):
        folder = ROOT / "results/apple-m1-row-reuse"
        data = json.loads((folder / FILES["mg"]).read_text())
        codegen = json.loads((folder / "codegen.json").read_text())
        prior = ROOT / "results/apple-m1-partial-sums"
        self.assertIn(compare(data, codegen, prior), (folder / "README.md").read_text())
        maps = codegen["range_run_maps"]
        shared = [m for m in maps if m["repeated_input"] is not None]
        self.assertEqual(len(shared), 2)
        for m in shared:
            self.assertEqual(m["periodic_dimensions"], 3)
            self.assertEqual(m["shared_expressions"], 2)
        views = codegen["internal_row_views"]
        self.assertEqual(len(views["prepend_sites"]), 1)
        self.assertCountEqual(
            views["slice_headers"], [m["header"] for m in maps if m["steps"] == 1]
        )
        self.assertEqual(len(views["slice_headers"]), 2)
        self.assertGreaterEqual(codegen["stack_bytes"], 8200)
        old = json.loads((prior / FILES["mg"]).read_text())
        for row, previous in zip(data["runs"], old["runs"], strict=True):
            self.assertEqual(row["peak_payload_bytes"], previous["peak_payload_bytes"])
            self.assertEqual(row["mech_residual"].hex(), previous["mech_residual"].hex())
        blocks = json.loads((folder / "blocks.json").read_text())
        for record, row in zip(blocks, data["runs"], strict=True):
            self.assertEqual(record["dataset"], row["dataset"])
            self.assertEqual(record["block_bytes"], 128 * 1024)
            self.assertEqual(record["total"] * record["block_bytes"], row["n"] ** 3 * 8)
            self.assertEqual(record["repeated"], record["total"] - 21)
        counters = json.loads((folder / "diagnostics.json").read_text())
        for key, run in (("previous", old), ("current", data)):
            self.assertEqual(counters[key]["revision"], run["mech_revision"])
            for record, row in zip(counters[key]["runs"], run["runs"][1:], strict=True):
                self.assertEqual(record["dataset"], row["dataset"])
                self.assertEqual(record["result_hex"], row["mech_residual"].hex())
                for field in ("page_reclaims", "instructions_retired", "solver_s"):
                    self.assertGreater(record[field], 0)
        self.check_grid_controls(folder, pair_c=True)

    def test_multigrid_tiled_ranges_match_untiled_results(self):
        self.check_tiled_maps("apple-m1-tiled-maps", "apple-m1-row-reuse")

    def test_multigrid_overlapping_reads_preserve_ordered_tiled_results(self):
        maps = self.check_tiled_maps("apple-m1-overlapping-reads", "apple-m1-tiled-maps", c_pairs=3)
        guarded = [m for m in maps if m["overlapping_reads"]]
        self.assertEqual(len(guarded), 2)
        for m in guarded:
            self.assertEqual(m["reads"], 3)
            self.assertFalse(m.get("windowed"))
            self.assertFalse(m["paired_expansion"])
            self.assertIsNone(m["periodic_dimensions"])

    def test_multigrid_single_class_comparison_keeps_all_runs(self):
        folder = ROOT / "results/apple-m1-overlapping-reads"
        records = json.loads((folder / "class-b.json").read_text())
        self.assertEqual(len(records), 24)
        for index, record in enumerate(records):
            self.assertEqual(record["dataset"], "B")
            expected = ["nas", "current"] if index % 2 else ["current", "nas"]
            self.assertEqual(record["order"], expected)
            self.assertEqual(list(record["seconds"]), expected)
            self.assertTrue(all(math.isfinite(t) and t > 0 for t in record["seconds"].values()))

    def test_multigrid_single_class_rejects_conflicting_orders(self):
        from multigrid_order_check import measure

        for options in (
            dict(head_to_head="B", pair_c=True),
            dict(head_to_head="B", pairs=0),
            dict(head_to_head="X"),
            dict(pairs=2),
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                measure(ROOT, ROOT, **options)

    def check_tiled_maps(self, current, previous, *, c_pairs=1):
        folder = ROOT / "results" / current
        prior = ROOT / "results" / previous
        data = json.loads((folder / FILES["mg"]).read_text())
        old = json.loads((prior / FILES["mg"]).read_text())
        codegen = json.loads((folder / "codegen.json").read_text())
        self.assertIn(compare(data, codegen, prior), (folder / "README.md").read_text())
        maps = codegen["range_run_maps"]
        ordinary = {m["header"]: m for m in maps if not m.get("windowed")}
        tiled = [m for m in maps if m.get("windowed")]
        self.assertEqual(len(ordinary), 20)
        self.assertEqual(len(tiled), 3)
        self.assertEqual([m["reuse"] for m in tiled], [False, True, False])
        self.assertEqual(len({m["header"] for m in tiled}), 3)
        for m in tiled:
            self.assertEqual(m["periodic_dimensions"], 3)
            for key in ("steps", "reads", "shared_expressions", "saved_vector_ops",
                        "pointwise", "reuse", "repeated_input", "rolling_scratch_bytes"):
                self.assertEqual(m[key], ordinary[m["header"]][key])
        paired = [m for m in maps if m["paired_expansion"]]
        self.assertEqual(len(paired), 6)
        self.assertEqual(sum(m["pointwise"] for m in paired), 1)
        self.assertEqual((folder / "blocks.json").read_bytes(), (prior / "blocks.json").read_bytes())
        for row, previous in zip(data["runs"], old["runs"], strict=True):
            self.assertEqual(row["mech_residual"].hex(), previous["mech_residual"].hex())
            self.assertEqual(row["peak_payload_bytes"], previous["peak_payload_bytes"])
        counters = json.loads((folder / "diagnostics.json").read_text())
        for name, report in (("previous", old), ("current", data)):
            self.assertEqual(counters[name]["revision"], report["mech_revision"])
            for stats, row in zip(counters[name]["runs"], report["runs"][1:], strict=True):
                self.assertEqual(stats["dataset"], row["dataset"])
                self.assertEqual(stats["result_hex"], row["mech_residual"].hex())
                self.assertGreater(stats["instructions_retired"], 0)
        self.check_grid_controls(folder, pair_c=True, c_pairs=c_pairs, sizes=(4, 8, 16, 32, 64, 128))
        return maps

    def test_grid_block_count_checks_bits_partial_tails_and_input_hash(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "multigrid" / "example"
            path.mkdir(parents=True)
            block = bytes(128 * 1024)
            data = block * 2 + block[:-1] + b"\x80" + block[:37]
            (path / "rhs.bin").write_bytes(data)
            run = dict(dataset="example", input_sha256=hashlib.sha256(data).hexdigest())
            rows = input_blocks(Path(work), dict(runs=[run]))
            self.assertEqual((rows[0]["total"], rows[0]["repeated"]), (3, 1))
            run["input_sha256"] = ""
            with self.assertRaises(ValueError):
                input_blocks(Path(work), dict(runs=[run]))

    def check_grid_controls(self, folder, *, pair_c=False, c_pairs=1, sizes=(4, 8, 16, 32, 64)):
        records = json.loads((folder / "controls.json").read_text())
        expected = {
            (n, kind, cycles): hashlib.sha256(buf).hexdigest()
            for n in sizes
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
        self.assertEqual(len(checks), 12 + (2 * c_pairs if pair_c else 0))
        for case in ("ABC" if pair_c else "AB"):
            runs = [r for r in checks if r["dataset"] == case]
            names = ("current", "nas") if case == "C" else ("previous", "current", "nas")
            expected_orders = list(itertools.permutations(names)) * (c_pairs if case == "C" else 1)
            self.assertCountEqual((tuple(r["order"]) for r in runs), expected_orders)
            for run in runs:
                self.assertEqual(list(run["seconds"]), run["order"])
                self.assertTrue(all(math.isfinite(t) and t > 0 for t in run["seconds"].values()))
            means = {k: statistics.mean(r["seconds"][k] for r in runs) for k in names}
            now, nas = means["current"], means["nas"]
            if case == "C":
                row = f"| C | — | {now:.3f} | {nas:.3f} | — | {now/nas:.2f}× |"
            else:
                old = means["previous"]
                row = f"| {case} | {old:.3f} | {now:.3f} | {nas:.3f} | {old/now:.2f}× | {now/nas:.2f}× |"
            self.assertIn(row, (folder / "README.md").read_text())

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
