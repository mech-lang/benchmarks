"""Emit a native object from the fixed Mech M1 Level 6 profile and canonical bytes."""
from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--driver", type=Path, required=True)
    args = parser.parse_args()
    profile = (args.artifact / "compiler.mcfg").read_text()
    policy = re.search(r"policy:\s*\{([^}]+)\}", profile)
    assert policy is not None
    assert dict(line.strip().split(": ", 1) for line in policy[1].splitlines() if line.strip()) == {
        "final_cleanup": ":batched_routes",
        "cleanup_verification": ":combined",
        "function_alignment": "128",
        "direct_entry_literals": "true",
    }
    settings = re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile)
    assert settings and len(settings) == profile.count('{ name:')
    subprocess.run([
        str(args.driver.resolve()), str(args.artifact / "program.mecb"), str(args.output),
        *(f"{name}={value}" for name, value in settings),
    ], check=True)
