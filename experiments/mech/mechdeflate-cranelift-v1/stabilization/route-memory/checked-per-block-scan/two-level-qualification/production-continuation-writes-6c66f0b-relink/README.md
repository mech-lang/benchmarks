# M1 continuation and current row replay

The standard release build from compiler commit `6c66f0b6e9628abeb44450a22aa2c2b847811518` completed its first pass in 5m10s and left an invalid 3,920-byte output despite returning exit 0. A fresh link of the same revision took 17.29 seconds and produced an executable arm64 CLI. The receipts retain both attempts. The executable passed 93 checked-entry tests, 28 invocation tests, and the relocated v9 row-concatenation C11 witness and its negative checks.

Level 6 proved bounds for 210 active or terminal scopes and proved four inactive scopes. Its report accounts for 20,536 source actions and lists 190 uncovered actions. The reduced stored writer reached the unmatched phase owner reference. The reduced literal writer stopped at a scalar store. Packed read verification stopped the reduced scan, frozen Level 12, and the combined build. All six encoder builds exited 1. The production archive and associated timing campaigns remain pending.
