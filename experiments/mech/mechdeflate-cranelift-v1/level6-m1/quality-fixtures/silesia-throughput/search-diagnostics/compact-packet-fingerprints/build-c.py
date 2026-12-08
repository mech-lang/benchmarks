"""Build a standalone exact C match-finder census or prototype."""
from argparse import ArgumentParser
from difflib import unified_diff
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2, copytree
from subprocess import run

def replace(text, before, after, count=1):
    assert text.count(before) == count, before
    return text.replace(before, after)

def instrument(header):
    point = "/* Prepare the matchfinder for a new input buffer.  */"
    header = replace(header, point, '#include "census.h"\n\n' + point)
    store = "hc_bucket_write(&mf->next_tab[cur_pos], bucket);"
    header = replace(header, store, "pc_indexed(bucket, cur_pos);\n\t" + store, 2)
    header = replace(header, "unsigned lanes_left = HC_BUCKET_WIDTH;",
                     "s32 packet_owner = (s32)cur_pos;\n\tunsigned lanes_left = HC_BUCKET_WIDTH;")
    reload = "bucket = hc_bucket_read(&mf->next_tab[candidate & (MATCHFINDER_WINDOW_SIZE - 1)]);"
    header = replace(header, reload, "packet_owner = candidate;\n\t\t\t" + reload, 2)
    tail = header.index("/* Refill after walking every member")
    prefix, body = header[:tail], header[tail:]
    text = "\t\tmatchptr = &in_base[candidate];"
    body = replace(body, text,
                   "\t\tif (lanes_left == 4 && remaining >= 4)\n"
                   "\t\t\tpc_packet(in_base, in_next, bucket, packet_owner, cutoff);\n"
                   + text + "\n\t\tpc_candidate(in_next, matchptr);")
    return prefix + body

def use_relative_packets(header, search):
    marker = "/* Prepare the matchfinder for a new input buffer.  */"
    header = replace(header, marker, '#include "relative-packets.h"\n\n' + marker)
    header = replace(header, "matchfinder_rebase((mf_pos_t *)mf, sizeof(*mf));",
                     "matchfinder_rebase((mf_pos_t *)mf, HC_MATCHFINDER_TOTAL_HASH_SIZE);")
    store = "\thc_bucket_write(&mf->next_tab[cur_pos], bucket);"
    header = replace(header, store,
                     "\tconst hc_bucket_t relative = hc_relative_packet(bucket, cur_pos);\n"
                     "\thc_bucket_write(&mf->next_tab[cur_pos], relative);", 2)
    # The skip loop already indents the store by two tabs.
    header = replace(header, "\t\tconst hc_bucket_t relative = hc_relative_packet(bucket, cur_pos);\n"
                     "\thc_bucket_write(&mf->next_tab[cur_pos], relative);",
                     "\t\tconst hc_bucket_t relative = hc_relative_packet(bucket, cur_pos);\n"
                     "\t\thc_bucket_write(&mf->next_tab[cur_pos], relative);")
    start = header.index("\tunsigned lanes_left = HC_BUCKET_WIDTH;")
    end = header.index("\nout:\n\t*offset_ret", start)
    return header[:start] + search + header[end:]


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("census", "relative", "cached", "cache-count"))
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    base = stage.parent / "reference-four-exact"
    support = lab.parent / "level6-evidence/libdeflate-reference"
    suite = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = suite / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    out = stage / args.mode
    out.mkdir()
    copytree(base / "lib", out / "lib")
    for name in ("common_defs.h", "libdeflate.h", "deploy.h"):
        copy2(base / name, out / name)
    copy2(stage / "census.h", out / "lib/census.h")
    header = out / "lib/hc_matchfinder.h"
    original = header.read_text()
    if args.mode == "census":
        updated = instrument(original)
    else:
        copy2(stage / "relative-packets.h", out / "lib/relative-packets.h")
        updated = use_relative_packets(original, (stage / "relative-search.h").read_text())
    header.write_text(updated)
    patch = unified_diff(original.splitlines(keepends=True), updated.splitlines(keepends=True),
                         fromfile="a/lib/hc_matchfinder.h", tofile="b/lib/hc_matchfinder.h")
    (out / "matchfinder.patch").write_text("".join(patch))
    cc = ["/usr/bin/clang", "-arch", "arm64", "-O2", "-std=gnu11", "-DNDEBUG",
          "-mmacosx-version-min=15.0", "-I", out]
    compile = [*cc, f"-DHC_CACHE_FINGERPRINT={int(args.mode in ('cached','cache-count'))}",
               f"-DHC_FINGERPRINT_REPORT={int(args.mode == 'cache-count')}",
               "-c", out / "lib/deflate_compress.c", "-o", out / "encoder.o"]
    link = [*cc, "-Wl,-dead_strip", lab / "fixture-host.o", out / "encoder.o",
            base / "driver.o", support / "libdeflate-alloc.o", support / "libdeflate-arm.o",
            allocator, "-o", out / "worker"]
    for command in (compile, link):
        run(command, check=True)
    pins = {"commands": [list(map(str, cmd)) for cmd in (compile, link)],
            "worker": checksum(out / "worker"), "encoder": checksum(out / "encoder.o"),
            "base": checksum(base / "worker"), "header": checksum(header)}
    (out / "build-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(out / "worker", flush=True)

if __name__ == "__main__":
    main()
