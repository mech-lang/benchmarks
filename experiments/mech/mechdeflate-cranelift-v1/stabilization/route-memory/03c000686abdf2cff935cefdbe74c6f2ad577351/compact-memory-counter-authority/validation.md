# Authoritative bounded cleanup on Apple M1

This record extends the reviewed #1008 head `865ccc455008d3a8aeeeda6703df4cd8f6317ca7` and evidence `d856b666b0e0152213c03b86ba1e3a849ec41332`.
The tested correction is `03c000686abdf2cff935cefdbe74c6f2ad577351`, tree `b85387fca0e97ed4713f85b486753941fe3add22`. The documentation-only review head is `7b8ba8b5a41c11fafdc0427a45c35392640e2821`, tree `c1d4bbebfc1f34d47111479d72394ea2956e23b8`.
[PR #1008](https://github.com/mech-lang/mech/pull/1008) · [Source and toolchain](source-host.txt)

The heap visits its registered slots on bounded cleanup. The sidecar maintains the exact private payload capacity.
Allocation stages the next total before materialization and commits it after registering the owner and reservation.
Release and transfer validate the exact claim and a checked subtraction before removing or splitting it.
A rejected allocation or transfer leaves that private state intact.

The exact reproducer failed on the reviewed production code with exit status 101. It allocated 1,176 bytes and freed 1,120 while the budget returned to zero.
The 56-byte difference is the skipped eight-byte payload and its boxed 48-byte owner descriptor.
[Red command](checks/red.command) · [Red log](checks/red.log) · [Test-only delta](checks/red-test-only.diff)

| Corrected scenario | Caller records | Allocated bytes | Freed bytes | Account after final release |
| --- | ---: | ---: | ---: | ---: |
| Reset between allocations | 1 | 1,184 | 1,184 | 0 |
| Explicit discard and reuse | 1 | 1,248 | 1,248 | 0 |
| Secondary transfer | 1 | 1,189 | 1,189 | 0 |
| Reset between allocations | 12 | 1,136 | 1,136 | 0 |
| Explicit discard and reuse | 12 | 1,152 | 1,152 | 0 |
| Secondary transfer | 12 | 1,141 | 1,141 | 0 |

Explicit discard restored the 1,120-byte infrastructure baseline, including with an exaggerated public observation and with no owners.
The rejected transfer preserved the real claims and payload total. Each accepted transfer left eight private scratch bytes.
The returned bytes stayed readable with 13 bytes charged after teardown, then releasing the result restored the account.
[Default runtime log](checks/compact-default.log) · [12-record runtime log](checks/compact-12.log)

Both locked release runtime selections passed 37 tests. The linked test executed the original artifact and decoded bytecode.
Each went from success to `0x19402` at origin 8 and then back to success, preserving input, the prior result, and the output sentinel.
After heap teardown the two outputs retained 32 bytes, then released 16 bytes each.
The runtime-only check, 26 feature-absent diagnostic tests, and repository contracts passed.
[Linked test](checks/linked-witness.log) · [Runtime-only check](checks/runtime-only.log) · [Diagnostic tests](layout/standalone-tests.log) · [Repository checks](checks/repository-contracts.log)

Both protected release layouts matched the previous record, including the 56-byte generated counter displacement.
The private sidecar grew from 832 to 840 bytes. Including the 280-byte registry, the infrastructure charge rose from 1,112 to 1,120 bytes.
[Protected layouts](layout/) · [Sidecar measurement](layout/corrected-sidecar.txt)

The retained object, descriptor, bytecode, config, and five profile files matched their recorded hashes.
The retained object linked against corrected runtime support for one untimed `repeated-32769` call with the 256 MiB test account.
It returned status and origin zero. Its 47 bytes matched the retained diagnostic result and independently inflated to the original 32,769 bytes.
It kept 32,804 bytes charged after teardown and released that charge with the result.
[Retained artifact pins](codec/retained-artifacts.json) · [Codec witness](codec/witness.log) · [Inflation](codec/inflation.json) · [Corrected runtime hashes](acceptance.json)
