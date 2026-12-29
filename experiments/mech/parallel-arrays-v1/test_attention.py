"""Check the packed-row study independently of the benchmark machine."""

import itertools
import json
import math
import struct
import unittest

from attention_order_check import BASELINE, NAMES, compare_outputs, inputs, rotations
from attention_report import ARCHIVE, compare, observations, report
from run import ROOT, digest


class AttentionTests(unittest.TestCase):
    def setUp(self):
        self.previous = json.loads(BASELINE.read_text())
        self.current = json.loads((ARCHIVE / "attention.json").read_text())
        self.order = json.loads((ARCHIVE / "order.json").read_text())

    def test_rebuild_published_tables(self):
        doc = (ARCHIVE / "README.md").read_text()
        for table in report(ARCHIVE).values():
            self.assertIn(table, doc)
        self.assertEqual(self.order["previous_driver_sha256"], self.previous["driver_sha256"])
        self.assertEqual([(r["n"], r["d"]) for r in self.order["runs"]],
                         [(16384, 64), (32768, 64), (16384, 128), (8192, 128)])

    def test_packed_objects_and_saved_row_buffer(self):
        prior = json.loads((ROOT / "results/apple-m1-qualification/array-attention-full.json").read_text())
        for row, trial in zip(self.current["runs"], self.order["runs"], strict=True):
            n, d = row["n"], row["d"]
            ref, = [r for r in prior["runs"] if r["case"] == f"{n}-{d}"]
            before, after = (trial["builds"][key] for key in ("previous", "current"))
            self.assertEqual(before["host_sha256"], ref["host_sha256"])
            self.assertEqual(before["layout"], ref["layout"])
            self.assertEqual(after["layout"]["scratch_bytes"], 4 * (3 * n * d + 8 * n + 64))
            products = {f"mech_product_8_{k}_8" for k in (n, d)}
            self.assertEqual(set(row["objects"]), products | {"array", "mech_transform"})
            for name in products:
                self.assertEqual(row["objects"][name]["instructions"]["fmla.4s"], 16)

    def test_profiled_objects_match_both_compilers(self):
        profile = json.loads((ARCHIVE / "codegen.json").read_text())
        for name, study, loads in [("previous", self.previous, (2, 8)), ("current", self.current, (4, 0))]:
            row, = [r for r in study["runs"] if (r["n"], r["d"]) == (profile["n"], profile["d"])]
            self.assertEqual(profile[name]["object_sha256"],
                             {k: v["object_sha256"] for k, v in row["objects"].items()})
            for size in (profile["n"], profile["d"]):
                counts = profile[name]["instructions"][f"mech_product_8_{size}_8"]
                self.assertEqual((counts["ldr q"], counts["ldr s"]), loads)
                self.assertEqual(counts["fmla.4s"], 16)
            for samples in profile[name]["samples"].values():
                self.assertLessEqual(sum(samples["top_of_stack"].values()), samples["main_thread"])
        self.assertEqual(set(profile["current"]["instructions"]["array"].values()), {2})

    def test_rotations_and_payloads(self):
        self.assertCountEqual(rotations(False) + rotations(True), itertools.permutations(NAMES))
        for trial in self.order["runs"]:
            for kind in ("uniform", "mixed"):
                payload, _ = inputs(trial["n"], trial["d"], kind == "mixed")
                self.assertEqual(digest(payload), trial[kind]["input_sha256"])
        binary, text = inputs(16, 8, True)
        d, n, *values = text.split()
        self.assertEqual((d, n), (b"8", b"16"))
        self.assertEqual(struct.pack("<384f", *map(float, values)), binary)

    def test_reject_changed_comparisons(self):
        row = self.current["runs"][0]
        record = self.order["runs"][0]["uniform"]
        first, *rest = record["calls"]
        for change in (
            dict(calls=rest),
            dict(calls=[dict(first, order=first["order"][::-1]), *rest]),
            dict(calls=[dict(first, seconds=dict(first["seconds"], current=[1, math.nan])), *rest]),
            dict(output_sha256=dict(record["output_sha256"], previous="0" * 64)),
            dict(max_abs_error=math.nan),
        ):
            with self.assertRaises(ValueError):
                observations(dict(record, **change), "uniform", row)
        with self.assertRaises(ValueError):
            observations(record, "mixed", row)
        with self.assertRaises(ValueError):
            compare(self.current, dict(self.order, executable_sha256="0" * 64), self.previous)

    def test_check_every_output(self):
        ref = struct.pack("<2f", 0, 1)
        self.assertEqual(compare_outputs(ref, ref), 0)
        for value in (math.nan, math.inf, 1.000003):
            with self.assertRaises(ValueError):
                compare_outputs(ref, struct.pack("<2f", 0, value))
        with self.assertRaises(ValueError):
            compare_outputs(ref, ref[:4])
