"""Exercise both decisions and the raw evidence on the archived M1 run."""
from pathlib import Path
import json
import tempfile
import unittest

import qualify

RUN = Path(__file__).parent / "results/m1-baseline"


class Protocol(unittest.TestCase):
    def test_each_policy_can_fail_the_gate(self):
        rows = [dict(r, policy=p, **{"pass": True})
                for r in qualify.inventory() for p in qualify.POLICIES]
        self.assertTrue(qualify.verdict(rows)[1])
        for r in rows:
            r["pass"] = False
            self.assertEqual(qualify.verdict(rows)[1], r["group"] == "alternating")
            r["pass"] = True
        with self.assertRaises(ValueError):
            qualify.verdict(rows[1:])

    def test_replay_loss_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/"raw.txt").write_bytes((RUN/"raw.txt").read_bytes())
            plan = json.loads((RUN.parent.parent/"baseline.json").read_bytes())
            self.assertEqual(qualify.report(path, plan), 1)
            for name in ("ledger.csv", "README.md"):
                self.assertEqual((path/name).read_bytes(), (RUN/name).read_bytes())
            with self.assertRaises(FileExistsError):
                qualify.report(path, plan)

    def test_reject_changed_hash_order_or_output_total(self):
        raw = (RUN/"raw.txt").read_text().splitlines()
        for index, column in [(1, 6), (5, 3), (5, 5)]:
            rows = raw[:]
            fields = rows[index].split()
            fields[column] = "99999999"
            rows[index] = " ".join(fields)
            with self.assertRaises(ValueError):
                list(qualify.replay_case(iter(rows), qualify.inventory()[0]))

    def test_alternation_has_two_lengths_and_even_batch_size(self):
        for r in qualify.inventory()[-2:]:
            self.assertEqual((r["input_bytes"], r["alt"]), ("8", 0))
            self.assertEqual(r["calls"] % 2, 0)
            self.assertGreater(r["calls"], 1)


if __name__ == "__main__":
    unittest.main()
