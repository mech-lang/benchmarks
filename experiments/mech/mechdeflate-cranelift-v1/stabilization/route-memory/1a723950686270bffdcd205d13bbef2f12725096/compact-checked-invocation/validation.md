# Checked compact invocation on Apple M1

Eight checked compact programs ran from source and decoded bytecode in independently linked Rust hosts. The two forms produced identical native objects for each program. [Compiler PR](https://github.com/mech-lang/mech/pull/1010) · [Tested implementation](https://github.com/mech-lang/mech/commit/1a723950686270bffdcd205d13bbef2f12725096) · [Machine-readable results and hashes](receipts.json)

| Build | Pinned value |
| --- | --- |
| Compiler | `1a723950686270bffdcd205d13bbef2f12725096`, tree `e0da85d741aea9dbf5e9ccd818f6b2d9136d5c73` |
| Parent | `7b8ba8b5a41c11fafdc0427a45c35392640e2821`, [PR #1008](https://github.com/mech-lang/mech/pull/1008) |
| Evidence parent | `508ee3e2349bb88a66ce4a572bb40e04b8b31d3e` |
| Host | Apple M1, 8 GiB, macOS 15.6.1 (24G90), `aarch64-apple-darwin` |
| Rust toolchain | `nightly-2026-03-03`, rustc 1.96.0-nightly (ec818fda3 2026-03-02), cargo 1.96.0-nightly (f298b8c82 2026-02-24) |
| Overrides | One Cargo build job, default owner storage. Checked append configuration enables branch-on-zero and terminal byte appends. |

## Linked programs

Both forms used only the runtime feature in the linked host. The build-message inventory found zero parser and Cranelift libraries in either host. Each object exported its named module record. The optional compiler report and ordinary emission produced identical guarded-append objects. [Linked execution log](checks/linked-checked.log)

| Program | Result | Heap | Generated stack, bytes | Fixed work | Append sites | Generated code, bytes |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| uint | 21, checked overflow and division errors, retry 2 | no | 64 | 147 | 0 | 184 |
| signed | Signed minimum on the untaken divide, −7, two checked errors, retry 6 | no | 64 | 163 | 0 | 224 |
| sum | Finite sum and signed-zero bits | no | 48 | 117 | 0 | 120 |
| less | Ordered comparison, NaN compares false | no | 48 | 117 | 0 | 124 |
| append | Lengths 0, 1, 3 and 4 preserve the inputs | yes | 272 | 17,793 | 2 | 1,628 |
| serial | [10,20,30,1,2] | yes | 256 | 16,699 | 2 | 1,248 |
| lengths | Overlapping lengths 3 and 4 produce 7 | no | 128 | 155 | 0 | 232 |
| read | 11, 55, two bounds failures, retry 22 | no | 96 | 154 | 0 | 252 |

The terminal append adapter used 64 bytes of generated stack, its wrapper used 32 and its fallback used 176. The generated call-path total was 272 bytes. Exact compile and call limits succeeded. A one-byte deficit refused admission. The resource inventory bounded every path to one variable-length prefix copy. [Resource inventory](checks/linked-checked.log)

## Failure and lifetime observations

Unsigned overflow and divide by zero returned status/origin `1/2` and `1/3`. Signed division errors returned `1/6`. Both invalid reads returned `0x19401/2`. Scalar and read-only calls made zero allocation attempts and used zero bytes of the memory account. The four unsigned calls spent 588 work units. Existing outputs survived refusals and valid retries succeeded. [Native results](checks/linked-checked.log)

The short append returned `0x19402/8` when the account admitted infrastructure and denied payload. The call had prepaid 17,813 units. The allocator observed 1,120 physical bytes allocated and 1,120 freed. Two successful outputs each retained six bytes of capacity after teardown. Their sequential drops reduced the live charge from 12 to 6 to 0 and released the corresponding bytes. [Allocator observations](checks/linked-checked.log)

## Parent compatibility

The small legacy append object matched the published parent byte-for-byte in both forms. Its SHA-256 was `bbe067cf7fbd0d7e7a214d9b9e5c74a6722e62e7e5f40693eea8be4bcd1ac1c3`. The recorded layout and offsets also matched the parent. The raw legacy witness retained 32 bytes across two owners and released all 32. [Current legacy witness](checks/linked-legacy.log) · [Parent legacy witness](https://github.com/mech-lang/benchmarks/blob/508ee3e2349bb88a66ce4a572bb40e04b8b31d3e/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/03c000686abdf2cff935cefdbe74c6f2ad577351/compact-memory-counter-authority/checks/linked-witness.log)

`Heap=152/8 Counters=56/8 Owner=48/8 OwnerStorage=48/8 View=48/8 counters=48 payload_requests=8 owner_references=0`

## Commands

| Check | Selected tests | Command and output |
| --- | ---: | --- |
| compiler-units | 8 | [command](checks/compiler-units.command) · [log](checks/compiler-units.log) |
| invocation-units | 4 | [command](checks/invocation-units.command) · [log](checks/invocation-units.log) |
| heap-units | 37 | [command](checks/heap-units.command) · [log](checks/heap-units.log) |
| linked-checked | 1 | [command](checks/linked-checked.command) · [log](checks/linked-checked.log) |
| linked-legacy | 1 | [command](checks/linked-legacy.command) · [log](checks/linked-legacy.log) |
| runtime | — | [command](checks/runtime.command) · [log](checks/runtime.log) |
| diff | — | [command](checks/diff.command) · [log](checks/diff.log) |
| codegen | — | [command](checks/codegen.command) · [log](checks/codegen.log) |
| layout | — | [command](checks/layout.command) · [log](checks/layout.log) |
| unsafe | — | [command](checks/unsafe.command) · [log](checks/unsafe.log) |

All ten commands exited zero. The five test filters selected 51 tests in total. Exact names, executable and runtime library hashes, per-form object and bytecode hashes and toolchain identifiers are recorded in the [receipts](receipts.json).

The scope is the default M1 layout and the eight finite programs above. The change adds the layout fingerprint and shares a test-only allocator observer. The parent bounded backing, storage and cleanup implementations are unchanged. The historical timing runs retain their original actors.
