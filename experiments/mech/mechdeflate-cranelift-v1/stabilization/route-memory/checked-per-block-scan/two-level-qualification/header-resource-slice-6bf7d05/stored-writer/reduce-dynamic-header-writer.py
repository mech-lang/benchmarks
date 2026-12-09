#!/usr/bin/env python3
"""Keep the frozen packed-header producer and dynamic-header output writer."""
from pathlib import Path
import runpy
import sys

checkout, output = map(Path, sys.argv[1:])
library = checkout / 'libraries/mechdeflate'
assemble = runpy.run_path(str(library / 'assemble-level6.py'))['assemble']
source = b"""dynamic-header-writer-frontier(input<[u8]>, output<[u8]>) => (out<[u8]>) :=
  prefix := sequence/reserve(output, sequence/length(input))
  freqs := [((i < 19u64 || i == 256u64)? | true => 1u32 | false => 0u32) | i <- 0u64..=319u64]
  code := optimal-build-parse-codes(freqs, deflate-table-permutation, deflate-table-reversed, true)
  written := block-write-dynamic-header(prefix, 0u64, 0u64, 1u64, code.precode, deflate-table-permutation, deflate-table-precode-extra)
  out := written.bytes.

dynamic-header-writer-frontier(input<[u8]>, output<[u8]>)
"""
output.write_bytes(assemble((library / 'mechdeflate.mec').read_bytes(), source))
