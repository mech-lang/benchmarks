"""Rebuild the canonical thin executable from both frontend inputs and check the corpus."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[2] / "shared/bounded-corpus-v1/cases"


def verify(workspace):
    compiler = workspace / "target/release/mech"
    source = HERE / "knucleotide.mec"
    config = HERE / "stdio.mcfg"
    cases = [c for c in json.loads((CORPUS / "manifest.json").read_text())["cases"]
             if c["benchmark"] == "knucleotide"]
    if not cases:
        raise ValueError("No K-nucleotide cases in corpus")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        encoded = work / "knucleotide.mecb"
        options = ["--name", "knucleotide", "--offline", "--workspace-root", workspace]
        subprocess.run([compiler, "--no-config", "build", source, *options,
                        "--emit", "bytecode", "--out", encoded], cwd=work, check=True)
        objects = []
        for name, program in [("source", source), ("bytecode", encoded)]:
            exe = work / name
            subprocess.run([compiler, "build", "--backend", "cranelift", "--host", "thin",
                            "--profile", "release", "--keep-project", "--config", config,
                            *options, "--out", exe, program], cwd=work, check=True)
            objects.append((work / f"{name}.project/program.o").read_bytes())
            for case in cases:
                data = (CORPUS / case["stdin"]["path"]).read_bytes()
                r = subprocess.run([exe], input=data, cwd=work, capture_output=True, timeout=10)
                if case["expected_exit"] == "nonzero":
                    ok = r.returncode != 0 and r.stderr and not r.stdout
                else:
                    expected = (CORPUS / case["expected"]["path"]).read_bytes()
                    ok = r.returncode == 0 and not r.stderr and r.stdout == expected
                if not ok:
                    raise ValueError(f'{name} failed {case["case"]}: {r.stderr!r}')
            print(f"{name}: {len(cases)} cases passed")
        if objects[0] != objects[1]:
            raise ValueError("Native objects differ")
        print("Source and bytecode emitted identical native objects")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Mech checkout with a release build")
    verify(parser.parse_args().workspace.resolve())
