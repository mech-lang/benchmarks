"""Check both sliding search phases and their bounded deferrals."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    def proven(group):
        return sorted(int(key) for key, proof in actions[group].items() if "Ok" in proof)
    return {
        "seeks": proven("sliding_seeks"),
        "matches": proven("sliding_probes"),
        "phases": proven("sliding_phases"),
        "appends": sorted(site for proof in actions["sliding_phases"].values()
                          for site in proof.get("Ok", {}).get("appends", [])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "no-reserve": ("limit <= bt-saturating-sub(input-length, 258u64) && limit < indexed-through",
                       "limit <= bt-saturating-sub(input-length, 257u64) && limit < indexed-through"),
        "wrong-search": ("level6-window-find-full(links, through, input, position, floor, 35u64)",
                         "level6-window-find-full(links, through, input, position + 1u64, floor, 35u64)"),
        "bad-seek": ("bits/wrapping-add(position, 1u64), stop, floor)\n    | false => {frequencies: freqs, position: position, word: word}",
                     "bits/wrapping-add(position, 0u64), stop, floor)\n    | false => {frequencies: freqs, position: position, word: word}"),
        "wrong-short": ("previous, attempts, best, short, indexed-through)\n    | false => bits/or(bits/shift-left-wrap(best, 16u64), short)",
                        "previous, attempts, best, previous, indexed-through)\n    | false => bits/or(bits/shift-left-wrap(best, 16u64), short)"),
        "unsafe-cap": ("level6-window-advance(links, input, position, found, best, offset, 258u64, 65u64)",
                       "level6-window-advance(links, input, position, found, best, offset, 259u64, 65u64)"),
        "no-gain": ("bits/leading-zeros(next-distance) > bits/leading-zeros(distance) + 2u64",
                    "bits/leading-zeros(next-distance) > bits/leading-zeros(distance) + 0u64"),
        "stale-distance": ("defer := level6-reference-prefers-next(length, distance, next-length, next-distance)",
                           "defer := level6-reference-prefers-next(length, distance, next-length, distance)"),
        "wrong-step": ("observations: observations + 1u64, position: position + length}.",
                       "observations: observations + 1u64, position: position + 1u64}."),
        "bad-shift": ("token := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))\n  counted := optimal-packed-tally-match",
                      "token := bits/or(bits/shift-left-wrap(at, 24u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))\n  counted := optimal-packed-tally-match"),
        "stale-row": ("level6-reference-scan-full(input, step.heads, step.links, step.through, step.tokens, step.frequencies",
                      "level6-reference-scan-full(input, step.heads, step.links, step.through, tokens, step.frequencies"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["seeks"] == [281, 303] and original["matches"] == [281, 287, 293, 303, 309]
    assert original["phases"] == [280, 302] and original["appends"] == [29718, 29832, 32481]
    for case in changes:
        assert 280 not in results[case]["phases"], case
    for case in ("bad-shift", "no-gain", "wrong-step"):
        assert not results[case]["phases"], case
    for case in ("bad-seek", "no-reserve"):
        assert 281 not in results[case]["seeks"], case
    for case in ("wrong-short", "unsafe-cap", "wrong-search"):
        assert 281 not in results[case]["matches"], case


if __name__ == "__main__":
    main()
