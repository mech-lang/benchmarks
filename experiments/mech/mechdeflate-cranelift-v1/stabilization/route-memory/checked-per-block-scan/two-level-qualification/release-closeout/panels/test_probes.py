"""Build receipts for host treatments must identify both local compilations."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import probes


class ProbeIdentity(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.rows = [
            dict(reason="compiler-artifact", fresh=False,
                 target=dict(name=name, src_path=str(self.root/path)))
            for name, path in (("mech_gpu", "gpu/src/lib.rs"),
                               ("mech_compact_library_host", "src/lib.rs"))]

    def verify(self):
        (self.root/"build.log").write_text("\n".join(map(json.dumps, self.rows)))
        probes.rebuilt(self.root)

    def test_next_build_cannot_replace_retained_runtime(self):
        target = self.root/'target'
        output = self.root/'control'
        (target/'release').mkdir(parents=True)
        output.mkdir()
        shared = target/'release/libmech_compact_library_host.a'
        shared.write_bytes(b'first')
        sealed = probes.seal_runtime(target, output)
        shared.write_bytes(b'second')
        self.assertEqual(sealed.read_bytes(), b'first')
        with self.assertRaises(FileExistsError):
            probes.seal_runtime(target, output)

    def test_exact_local_pair(self):
        self.verify()

    def test_shared_target_reuse(self):
        self.rows[0]["fresh"] = True
        with self.assertRaises(ValueError):
            self.verify()

    def test_other_copy(self):
        self.rows[0]["target"]["src_path"] = str(self.root/"sibling/src/lib.rs")
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_host(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.verify()

    @patch("subprocess.run")
    def test_traced_binary(self, run):
        run.return_value.stdout = b"clock"
        run.return_value.stderr = b"heap counts"
        with self.assertRaises(ValueError):
            probes.preflight(self.root/"probe")


if __name__ == "__main__":
    unittest.main()
