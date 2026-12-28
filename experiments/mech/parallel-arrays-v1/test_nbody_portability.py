"""Protect the same-source, full-trajectory M1 comparison."""
import io
import json
import unittest
from copy import deepcopy

from nbody_portability import ROOT, SOURCE, STUDY, file_digest
from nbody_portability_report import load, validate, write

HERE = ROOT / "results/apple-m1-nbody-portability"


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
