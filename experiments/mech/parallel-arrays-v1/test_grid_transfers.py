"""Verify the comparison includes the same program, inputs, outputs and object code."""
import csv
import json
import math
import unittest

import draft16_report as report
from grid_repeat import summarize, verify_repeat
from grid_transfer_report import contributions, source_effects, verify, verify_bands

CASES = report.ROOT / "results/apple-m1-grid-transfers"
EARLIER = report.ROOT / "results/apple-m1-full-draft16"


class GridTransferTests(unittest.TestCase):
    folder = CASES

    def setUp(self):
        self.full = json.loads((self.folder / "multigrid.json").read_text())
        self.controls = json.loads((self.folder / "grid-controls.json").read_text())

    def test_grid_comparison(self):
        rows = verify(self.full, self.controls)
        self.assertEqual([r[0] for r in rows], ["A", "B", "C"])
        self.assertIsNone(rows[-1][2])
        old = json.loads((EARLIER / "multigrid.json").read_text())
        for case, prior in zip(self.full["runs"], old["runs"], strict=True):
            self.assertLess(case["peak_payload_bytes"], prior["peak_payload_bytes"])

    def test_denominators_and_machine_code(self):
        suite = report.read_suite(self.folder, EARLIER)
        hashes = json.loads((self.folder / "objects.json").read_text())
        with (self.folder / "ratios.csv").open() as f:
            table = list(csv.DictReader(f))
        self.assertEqual(len(table), 13)
        rows = iter(table)
        for key, run in suite.items():
            for recorded, emitted in zip(run["runs"], hashes["runs"][key], strict=True):
                row = next(rows)
                self.assertEqual(row["input"], str(recorded["dataset"]))
                self.assertEqual(row["timed_compiler"], run["mech_revision"])
                self.assertEqual(float(row["mech"]), 1)
                self.assertEqual(float(row["native_over_mech"]), recorded["ratio"])
                self.assertEqual(emitted["dataset"], recorded["dataset"])
                build = recorded["build"]
                if "objects" in build:
                    expected = {name: obj["object_sha256"] for name, obj in build["objects"].items()}
                else:
                    expected = {"entry": build["object_sha256"]}
                self.assertEqual(emitted["hashes"], expected)

    def test_missing_or_unmatched_evidence_fails(self):
        for reason in ("missing order", "wrong input", "wrong revision", "changed bit", "no dispatch",
                       "reversed order", "nonfinite", "different program", "wrong code"):
            data = json.loads((self.folder / "grid-controls.json").read_text())
            if reason == "missing order":
                data["paired"].pop()
            elif reason == "wrong input":
                data["paired"][0]["input_sha256"] = "other"
            elif reason == "wrong revision":
                data["mech_revision"] = "other"
            elif reason == "changed bit":
                old = float.fromhex(data["runs"][0]["hybrid"]["result"])
                data["runs"][0]["hybrid"]["result"] = math.nextafter(old, math.inf).hex()
            elif reason == "no dispatch":
                data["nas"]["hybrid"]["metal_dispatches"] = {}
            elif reason == "reversed order":
                data["paired"][1]["order"].reverse()
            elif reason == "nonfinite":
                data["paired"][1]["checked"]["seconds"] = math.nan
            elif reason == "different program":
                data["builds"]["current"]["source_sha256"] = "other"
            elif reason == "wrong code":
                data["builds"]["current"]["object_sha256"] = "other"
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                verify(self.full, data)


class GridPhaseTests(GridTransferTests):
    folder = report.ROOT / "results/apple-m1-grid-phases"

    def test_separates_compiler_and_source(self):
        rows = verify(self.full, self.controls)
        compiler = self.full["mech_revision"]
        self.assertEqual(json.loads((self.folder / "objects.json").read_text())["mech_revision"], compiler)
        paired = list(contributions(self.controls))
        for row, (name, code, source, both) in zip(rows[:2], paired, strict=True):
            self.assertEqual(name, row[0])
            self.assertAlmostEqual(both, row[2])
            self.assertAlmostEqual(code * source, both)
            self.assertGreater(code, 0)
            self.assertGreater(source, 0)

    def test_requires_matching_compiler_and_coordinate_schedule(self):
        for reason in ("no control", "different driver", "different source", "different arithmetic",
                       "other coordinates", "no expansion", "different source name"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                data = json.loads((self.folder / "grid-controls.json").read_text())
                full = json.loads((self.folder / "multigrid.json").read_text())
                old = data["builds"]["unchanged"]
                if reason == "no control":
                    del data["builds"]["unchanged"]
                elif reason == "different driver":
                    old["driver_sha256"] = "other"
                elif reason == "different source":
                    old["source_sha256"] = data["builds"]["current"]["source_sha256"]
                elif reason == "different arithmetic":
                    data["paired"][0]["unchanged"]["result"] = (0.0).hex()
                elif reason == "other coordinates":
                    next(g for g in old["grids"] if g.get("compression_phase"))["compression_phase"][2] = 0
                elif reason == "no expansion":
                    del data["builds"]["current"]["scans"]["expanded-grid"]
                elif reason == "different source name":
                    full["runs"][0]["source"] = "multigrid-compact.mec"
                verify(full, data)


class GridBandTests(GridPhaseTests):
    folder = report.ROOT / "results/apple-m1-grid-bands"

    def test_record_control_is_independent(self):
        for (name, record, addition), (other, _, both, _) in zip(
                source_effects(self.controls), contributions(self.controls), strict=True):
            self.assertEqual(name, other)
            self.assertAlmostEqual(record * addition, both)
        builds = self.controls["builds"]
        self.assertNotEqual(builds["record"]["source_sha256"], builds["current"]["source_sha256"])
        builds["record"]["source_sha256"] = builds["current"]["source_sha256"]
        with self.assertRaises(ValueError):
            verify(self.full, self.controls)

    def test_plane_reuse_requires_evidence(self):
        verify_bands(self.controls["builds"])
        for reason in ("no peer", "no stack", "no savings", "no reuse", "wrong target"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                data = json.loads((self.folder / "grid-controls.json").read_text())
                strips = [g for g in data["builds"]["current"]["grids"] if g.get("strips")]
                if reason == "no peer":
                    for grid in strips:
                        grid["repeated_input"] = None
                elif reason == "no stack":
                    strips[0]["strips"]["stack_bytes"] = 48
                elif reason == "no savings":
                    strips[0]["saved_vector_ops"] = 0
                elif reason == "no reuse":
                    for grid in strips:
                        grid.pop("reuse_strips", None)
                elif reason == "wrong target":
                    data["builds"]["hybrid"]["grids"][0]["repeated_input"] = 0
                verify(self.full, data)


class GridRecordTests(GridBandTests):
    folder = report.ROOT / "results/apple-m1-grid-record"

    def test_record_alias_and_archived_program_use_distinct_source_bytes(self):
        current = report.ROOT / report.TYPED_GRID
        earlier = json.loads((GridBandTests.folder / "multigrid.json").read_text())
        old = report.typed_grid(earlier["runs"][0])
        self.assertNotEqual(old, current)
        self.assertEqual(old.read_text().replace("<weights> ::=", "<weights> :=", 1),
                         current.read_text())
        self.assertEqual(report.typed_grid(self.full["runs"][0]), current)
        self.assertEqual(self.controls["builds"]["record"]["source_sha256"],
                         report.digest(report.record_control()))
        for a, b in zip(earlier["runs"], self.full["runs"], strict=True):
            self.assertEqual(a["residual"].hex(), b["residual"].hex())
            self.assertEqual(a["peak_payload_bytes"], b["peak_payload_bytes"])
            self.assertNotEqual(a["build"]["source_sha256"], b["build"]["source_sha256"])

    def test_cannot_mix_nominal_and_structural_sources_in_one_run(self):
        old = json.loads((GridBandTests.folder / "multigrid.json").read_text())
        self.full["runs"][1]["build"]["source_sha256"] = old["runs"][1]["build"]["source_sha256"]
        with self.assertRaises(ValueError):
            verify(self.full, self.controls)


class GridBoundTests(GridTransferTests):
    folder = report.ROOT / "results/apple-m1-grid-bounds"

    def test_same_source_and_storage_across_compiler_change(self):
        earlier = json.loads((GridRecordTests.folder / "multigrid.json").read_text())
        self.assertTrue(self.controls["same_source"])
        self.assertEqual(self.controls["previous_revision"], earlier["mech_revision"])
        for a, b in zip(earlier["runs"], self.full["runs"], strict=True):
            self.assertEqual(a["build"]["source_sha256"], b["build"]["source_sha256"])
            self.assertNotEqual(a["build"]["object_sha256"], b["build"]["object_sha256"])
            self.assertEqual(a["residual"].hex(), b["residual"].hex())
            self.assertEqual(a["peak_payload_bytes"], b["peak_payload_bytes"])
        for sample in self.controls["paired"]:
            self.assertEqual(sample["checked"]["peak_bytes"], sample["current"]["peak_bytes"])

    def test_rebuilt_drivers_match_all_thirteen_timed_objects(self):
        prior = json.loads((self.folder / "objects.json").read_text())
        after = json.loads((self.folder / "objects-8402b6838d.json").read_text())
        self.assertEqual(after["mech_revision"], "8402b6838de54c1e39dd935d0fa57d4c33c4206c")
        self.assertEqual(set(after["runs"]), set(prior["runs"]))
        for program, rows in prior["runs"].items():
            for original, rebuilt in zip(rows, after["runs"][program], strict=True):
                self.assertEqual(original["dataset"], rebuilt["dataset"])
                self.assertEqual(original["hashes"], rebuilt["hashes"])

    def test_requires_typed_source_and_cpu_bounds(self):
        for reason in ("no producer", "no consumer", "different source", "wrong device"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                data = json.loads((self.folder / "grid-controls.json").read_text())
                builds = data["builds"]
                if reason == "different source":
                    builds["checked"]["source_sha256"] = "different source"
                elif reason == "wrong device":
                    builds["hybrid"]["grids"][0]["tracked_bound_inputs"] = 1
                else:
                    for grid in builds["current"]["grids"]:
                        grid.pop("tracked_bound_output" if reason == "no producer" else "tracked_bound_inputs")
                verify(self.full, data)


class GridStateTests(GridTransferTests):
    folder = report.ROOT / "results/apple-m1-grid-states"

    def test_proof_changes_the_machine_code_only(self):
        prior = json.loads((GridBoundTests.folder / "multigrid.json").read_text())
        current = self.full["runs"]
        self.assertTrue(self.controls["same_source"])
        self.assertEqual(self.controls["previous_archive"], GridBoundTests.folder.name)
        self.assertTrue(self.controls["previous_worker_reused"])
        self.assertEqual(self.controls["previous_revision"], prior["mech_revision"])
        self.assertEqual(len({r["build"]["object_sha256"] for r in current}), 1)
        for a, b in zip(prior["runs"], current, strict=True):
            self.assertEqual(a["build"]["source_sha256"], b["build"]["source_sha256"])
            self.assertNotEqual(a["build"]["object_sha256"], b["build"]["object_sha256"])
            self.assertEqual(a["residual"].hex(), b["residual"].hex())
            self.assertEqual(a["peak_payload_bytes"], b["peak_payload_bytes"])
        for sample in self.controls["paired"]:
            self.assertEqual(sample["checked"]["peak_bytes"], sample["current"]["peak_bytes"])

    def test_cannot_substitute_a_different_comparison_or_omit_the_fresh_check(self):
        for reason in ("unknown", "wrong prior", "wrong compiler", "missing proof", "hybrid"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                data = json.loads((self.folder / "grid-controls.json").read_text())
                if reason == "unknown":
                    data["previous_archive"] = "unknown"
                elif reason == "wrong prior":
                    data["previous_archive"] = GridRecordTests.folder.name
                elif reason == "wrong compiler":
                    data["builds"]["checked"]["driver_sha256"] = "wrong compiler"
                elif reason == "hybrid":
                    data["builds"]["hybrid"]["grids"][0]["measured_bound_output"] = True
                else:
                    for grid in data["builds"]["current"]["grids"]:
                        grid.pop("measured_bound_output", None)
                verify(self.full, data)

    def test_both_orders_include_memory_and_matched_workers_for_all_three_sizes(self):
        repeat = json.loads((self.folder / "order-repeat.json").read_text())
        ratios = verify_repeat(self.full, self.controls, repeat)
        self.assertEqual(list(ratios), ["A", "B", "C"])
        for row in repeat:
            totals = {name: sum(s["seconds"] for s in row["samples"] if s["worker"] == name)
                      for name in ("checked", "current", "nas")}
            self.assertEqual(ratios[row["dataset"]], (totals["checked"]/totals["current"],
                                                      totals["nas"]/totals["current"]))

    def test_incomplete_or_stale_repeat_fails(self):
        for reason in ("missing C", "order", "worker", "input", "residual", "memory", "peak", "duration"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                rows = json.loads((self.folder / "order-repeat.json").read_text())
                sample = rows[-1]["samples"][2]
                if reason == "missing C":
                    rows.pop()
                elif reason == "order":
                    rows[1]["samples"].pop()
                elif reason == "worker":
                    sample["executable_sha256"] = "stale"
                elif reason == "input":
                    sample["input_sha256"] = "different"
                elif reason == "residual":
                    sample["result"] = "wrong"
                elif reason == "memory":
                    sample["vm_pages"].pop("Swapouts")
                elif reason == "peak":
                    sample["peak_bytes"] += 1
                elif reason == "duration":
                    sample["seconds"] = float("nan")
                verify_repeat(self.full, self.controls, rows)


class StreamedGridTests(GridTransferTests):
    folder = report.ROOT / "results/apple-m1-grid-stream"

    def test_checked_workers_match_and_storage_is_measured_separately(self):
        prior = json.loads((GridStateTests.folder / "multigrid.json").read_text())
        self.assertEqual(self.controls["previous_archive"], GridStateTests.folder.name)
        self.assertTrue(self.controls["same_source"] and self.controls["previous_worker_reused"])
        self.assertEqual(len({r["build"]["object_sha256"] for r in self.full["runs"]}), 1)
        repeat = json.loads((self.folder / "order-repeat.json").read_text())
        ratios = verify_repeat(self.full, self.controls, repeat)
        for before, after, row in zip(prior["runs"], self.full["runs"], repeat, strict=True):
            self.assertEqual(before["build"]["source_sha256"], after["build"]["source_sha256"])
            self.assertNotEqual(before["build"]["object_sha256"], after["build"]["object_sha256"])
            self.assertEqual(before["residual"].hex(), after["residual"].hex())
            self.assertLess(after["peak_payload_bytes"], before["peak_payload_bytes"])
            totals = {name: sum(s["seconds"] for s in row["samples"] if s["worker"] == name)
                      for name in ("checked", "current", "nas")}
            self.assertEqual(ratios[row["dataset"]], (totals["checked"]/totals["current"],
                                                      totals["nas"]/totals["current"]))
        # Substituting the current peak for the previous one would
        # invalidate the measured reduction even with identical outputs.
        samples = repeat[-1]["samples"]
        samples[1]["peak_bytes"] = samples[2]["peak_bytes"]
        with self.assertRaises(ValueError):
            verify_repeat(self.full, self.controls, repeat)

    def test_reject_incomplete_optimization_evidence(self):
        for reason in ("stream", "fill", "elision", "scratch", "stack", "code", "hybrid", "peak"):
            data = json.loads((self.folder / "grid-controls.json").read_text())
            cpu = data["builds"]["current"]
            row, = [s for s in cpu["expansions"] if s["stream"]]
            stream = row["stream"]
            if reason == "stream":
                row["stream"] = None
            elif reason == "fill":
                row["unobserved_fill_sign"] = False
            elif reason == "elision":
                stream["stages"][1]["zero_terms"] = False
            elif reason == "scratch":
                stream["halo_rows"] = 0
            elif reason == "stack":
                stream["stages"][2]["stack_bytes"] = -1
            elif reason == "code":
                stream["stages"][0]["code_bytes"] = 0
            elif reason == "hybrid":
                data["builds"]["hybrid"]["expansions"] = cpu["expansions"]
            elif reason == "peak":
                data["paired"][1]["current"]["peak_bytes"] += 8
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                verify(self.full, data)


class GridLayoutTests(GridTransferTests):
    folder = report.ROOT / "results/apple-m1-grid-layout"

    def test_identical_source_and_peak_across_launch_orders(self):
        self.assertEqual(self.controls["previous_archive"], StreamedGridTests.folder.name)
        self.assertTrue(self.controls["same_source"] and self.controls["previous_worker_reused"])
        prior = json.loads((StreamedGridTests.folder / "multigrid.json").read_text())
        repeat = json.loads((self.folder / "order-repeat.json").read_text())
        ratios = verify_repeat(self.full, self.controls, repeat)
        self.assertEqual(len({r["build"]["object_sha256"] for r in self.full["runs"]}), 1)
        for old, new, row in zip(prior["runs"], self.full["runs"], repeat, strict=True):
            self.assertEqual(old["build"]["source_sha256"], new["build"]["source_sha256"])
            self.assertNotEqual(old["build"]["object_sha256"], new["build"]["object_sha256"])
            self.assertEqual(old["residual"].hex(), new["residual"].hex())
            self.assertEqual(old["peak_payload_bytes"], new["peak_payload_bytes"])
            totals = {k: math.fsum(s["seconds"] for s in row["samples"] if s["worker"] == k)
                      for k in ("checked", "current", "nas")}
            self.assertEqual(ratios[row["dataset"]], (totals["checked"]/totals["current"],
                                                      totals["nas"]/totals["current"]))

    def test_reject_incomplete_layout_evidence(self):
        for reason in ("missing", "padding", "leaf", "stack", "code", "peak"):
            data = json.loads((self.folder / "grid-controls.json").read_text())
            cpu = data["builds"]["current"]
            stream, = [s["stream"] for s in cpu["expansions"] if s.get("stream")]
            grids = [g for g in cpu["grids"] if g.get("compression_phase") is not None]
            self.assertEqual(len(grids), 4)
            if reason == "missing":
                stream.pop("padding_words")
            elif reason == "padding":
                stream["padding_words"] += 1
            elif reason == "leaf":
                grids[0].pop("selected")
            elif reason == "stack":
                grids[-1]["selected"]["stack_bytes"] = -1
            elif reason == "code":
                grids[0]["selected"]["code_bytes"] = 0
            elif reason == "peak":
                data["paired"][0]["current"]["peak_bytes"] += 8
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                verify(self.full, data)

    def test_all_order_pairs_are_checked(self):
        repeat = json.loads((self.folder / "order-repeat.json").read_text())
        self.assertEqual([row["pairs"] for row in repeat], [5, 5, 3])
        for reason in ("short", "extra", "order", "count", "late result", "late worker"):
            rows = json.loads((self.folder / "order-repeat.json").read_text())
            row = rows[-1]
            samples = row["samples"]
            if reason == "short":
                del samples[-6:]
            elif reason == "extra":
                samples.extend(samples[:6])
            elif reason == "order":
                samples[-2], samples[-1] = samples[-1], samples[-2]
            elif reason == "count":
                row["pairs"] = float(row["pairs"])
            elif reason == "late result":
                samples[-3]["result"] = "wrong"
            elif reason == "late worker":
                samples[-1]["executable_sha256"] = "wrong"
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                verify_repeat(self.full, self.controls, rows)

    def test_paired_summary_keeps_every_launch(self):
        repeat = json.loads((self.folder / "order-repeat.json").read_text())
        with (self.folder / "paired.csv").open() as csv_file:
            rows = list(csv.DictReader(csv_file))
        summary = summarize(self.full, self.controls, repeat)
        for run, raw, row, recorded in zip(self.full["runs"], repeat, summary, rows, strict=True):
            self.assertEqual(recorded, {k: str(v) for k, v in row.items()})
            nas = [s["seconds"] for s in raw["samples"] if s["worker"] == "nas"]
            now = [s["seconds"] for s in raw["samples"] if s["worker"] == "current"]
            self.assertEqual(len(now), row["launches_per_worker"])
            self.assertEqual(row["at_or_above_parity"], sum(n >= m for n, m in zip(nas, now, strict=True)))
            self.assertEqual(row["nas_over_mech"], math.fsum(nas)/math.fsum(now))
            self.assertEqual(row["initial"], run["ratio"])
            self.assertEqual(row["including_initial"],
                             math.fsum(nas + run["native"])/math.fsum(now + run["mech"]))


if __name__ == "__main__":
    unittest.main()
