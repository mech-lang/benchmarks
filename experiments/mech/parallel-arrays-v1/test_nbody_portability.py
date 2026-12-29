"""Protect the same-source, full-trajectory M1 comparison."""
import io
import json
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from copy import deepcopy
from pathlib import Path

from nbody_portability import ROOT, SOURCE, STUDY, extra_order, file_digest, precise, schedule
from nbody_portability_report import extended, load, merge_repeats, validate, write

HERE = ROOT / "results/apple-m1-nbody-portability"
EXTRA = ROOT / "results/apple-m1-validation/nbody"


class PortabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(HERE)

    def test_trajectories(self):
        self.assertEqual(sum(bool(s.strip()) and not s.lstrip().startswith("--")
                             for s in SOURCE.read_text().splitlines()), 19)
        self.assertEqual(list(STUDY.items()), [(1000,100000), (10000,1000), (100000,10)])
        buf = io.StringIO()
        write(self.data, buf)
        self.assertEqual(buf.getvalue(), (HERE/"ratios.csv").read_text())

    def test_control_cases(self):
        data = json.loads((HERE/"controls.json").read_text())
        for field in ("driver_sha256", "host_sha256"):
            self.assertEqual(data[field], self.data[2][field])
        self.assertEqual(len(data["runs"]), 8)
        for program in (SOURCE.name, "nbody.mec"):
            rows = [r for r in data["runs"] if r["program"] == program]
            self.assertEqual([(r["n"],r["steps"]) for r in rows],
                             [(17,0), (17,3), (128,5), (1000,2)])
            for r in rows:
                self.assertEqual(r["source_sha256"], file_digest(ROOT/program))
                self.assertEqual(r["cpu_sha256"], r["gpu_sha256"])

    def test_ten_pairs_continue_the_saved_order(self):
        cpu, gpu, _ = self.data
        for i, n in enumerate(STUDY):
            for kind, row in (("cpu", cpu["runs"][i]), ("gpu", gpu[i]["runs"][0])):
                prefix = [c["side"] for c in row["launches"]]
                extra = extra_order(kind, n)
                self.assertEqual(len(extra), 16 if kind == "cpu" else 18)
                pair = prefix[:2]
                self.assertEqual(prefix + extra, (pair + pair[::-1])*5)

    def test_resume_after_one_unpaired_launch(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            args = Namespace(kernel="gpu", work=Path(tmp), complete_ten=True)
            gpu = deepcopy(self.data[1][0])
            row, = gpu["runs"]
            pair = [c["side"] for c in row["launches"]]
            row["launches"] = []
            series = schedule(args, gpu, row, pair)
            side = next(series)
            row["launches"].append(dict(side=side, seconds=1, output_sha256=row["output_sha256"]))
            second = next(series)
            series.close()
            row["launches"] = []
            resumed = schedule(args, gpu, row, pair)
            self.assertEqual(next(resumed), second)
            self.assertEqual([c["side"] for c in row["launches"]], [side])
            resumed.close()
            file = args.work/"gpu.json"
            saved = json.loads(file.read_text())
            saved["runs"][0]["launches"][0]["side"] = second
            file.write_text(json.dumps(saved))
            with self.assertRaises(ValueError):
                next(schedule(args, gpu, row, pair))

    def test_reject_invalid_gpu_repeats(self):
        path = Path("100000/gpu.json")
        original = self.data[1][-1]
        repeat = json.loads((EXTRA/path).read_text())
        merged = merge_repeats(original, repeat, HERE/path)
        self.assertEqual(len(merged["runs"][0]["launches"]), 20)
        self.assertEqual(len(original["runs"][0]["launches"]), 2)
        for changes in (dict(side="mech"), dict(output_sha256="wrong"),
                        dict(device="other"), dict(paired=True), dict(submissions=0),
                        dict(gpu_seconds=float("nan")), dict(process_seconds=0)):
            with self.subTest(changes=changes):
                bad = deepcopy(repeat)
                bad["runs"][0]["launches"][0].update(changes)
                with self.assertRaises(ValueError):
                    merge_repeats(original, bad, HERE/path)
        for field in ("runner_sha256", "extends_sha256", "arithmetic_sha256", "driver_sha256"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                merge_repeats(original, dict(repeat, **{field: "wrong"}), HERE/path)
        calls = repeat["runs"][0]["launches"]
        calls[-1] = calls[1]
        with self.assertRaises(ValueError):
            merge_repeats(original, repeat, HERE/path)

    def test_complete_comparisons(self):
        cpu, gpu = extended(EXTRA, *self.data[:2])
        total = 0
        for report in [cpu, *gpu]:
            for row in report["runs"]:
                calls = row["launches"]
                total += len(calls)
                self.assertGreaterEqual(len(calls), 20)
                self.assertTrue(precise(calls))
                self.assertEqual(sum(c["side"] == "mech" for c in calls[::2]), len(calls)//4)
                self.assertEqual(sum(c["side"] == "mech" for c in calls[1::2]), len(calls)//4)
                self.assertEqual({c["output_sha256"] for c in calls}, {row["output_sha256"]})
                self.assertLess(max(c["seconds"] for c in calls if c["side"] == "mech"),
                                min(c["seconds"] for c in calls if c["side"] == "native"))
        self.assertEqual(total, 144)

    def test_reject_invalid_cpu_repeats(self):
        repeats = json.loads((EXTRA/"cpu.json").read_text())
        for field in ("objects", "host_sha256", "worker_sha256"):
            bad = deepcopy(repeats)
            bad["runs"][0]["build"][field] = "different"
            with self.subTest(field=field), self.assertRaises(ValueError):
                merge_repeats(self.data[0], bad, HERE/"cpu.json")
        row = repeats["runs"][0]
        self.assertEqual(row["previous_links"][0]["end"], 16)
        self.assertFalse(precise(self.data[0]["runs"][0]["launches"] + row["launches"][:16]))
        row["previous_links"][0]["end"] = 17
        with self.assertRaises(ValueError):
            merge_repeats(self.data[0], repeats, HERE/"cpu.json")

    def test_stop_only_at_balanced_precision_boundary(self):
        pair = [dict(seconds=1., side="mech"), dict(seconds=2., side="native")]
        block = pair + pair[::-1]
        for n in (4, 8, 12, 16):
            self.assertFalse(precise((5*block)[:n]))
        self.assertTrue(precise(5*block))
        self.assertFalse(precise(5*block+pair))
        noisy = deepcopy(5*block)
        noisy[0] = dict(seconds=2., side="mech")
        self.assertFalse(precise(noisy))

    def test_reject_wrong_contract(self):
        for path, value in [
            ((0,"source"), "nbody.mec"),
            ((0,"workers"), 1),
            ((0,"runs",0,"launches",1,"side"), "mech"),
            ((0,"runs",0,"build","source_sha256"), ""),
            ((0,"runs",1,"launches",0,"seconds"), 0.0),
            ((1,0,"dense_host_sha256"), ""),
            ((1,1,"control_sha256"), ""),
            ((1,0,"runs",0,"shaders","native"), ""),
            ((1,1,"runs",0,"launches",0,"paired"), True),
            ((1,2,"runs",0,"launches",0,"paired"), False),
            ((1,0,"runs",0,"steps"), 2),
            ((1,1,"runs",0,"launches",1,"output_sha256"), ""),
            ((1,2,"runs",0,"launches",0,"gpu_seconds"), float("nan")),
            ((1,2,"runs",0,"frame_sha256"), ""),
            ((2,"runs",0,"cpu","4","objects","array","object_sha256"), ""),
            ((2,"runs",2,"cpu","1","objects","reduce","object_sha256"), ""),
            ((2,"runs",1,"pair_block"), 0),
        ]:
            with self.subTest(path=path):
                data = deepcopy(self.data)
                target = data
                for k in path[:-1]:
                    target = target[k]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    validate(*data)
