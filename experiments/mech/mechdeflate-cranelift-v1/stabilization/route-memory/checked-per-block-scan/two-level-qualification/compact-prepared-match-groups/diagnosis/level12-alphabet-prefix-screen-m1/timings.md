# MechDeflate Level 12 alphabet scan timing

Nine fixtures on the Apple M1. Times are median microseconds per call.
Each ratio combines the paired actor slots for that traversal. Below 1× is a Mech win.

Standard archive SHA-256 `bb8ef5fc79cec46e8449287f14f9b03d2d0e2d6a8d01e51c19734e67aaa996e0`.
Comparison archive SHA-256 `bdcc1430746e57a6790f61521cdc894ae21117ef24fdabbaf4c37aa0dc307727`.

| Direction | Fixture | Standard Mech | Prefix scan Mech | libdeflate | Standard ratio | Prefix scan ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 128-biased-dynamic | 14.052 | 13.469 | 20.542 | 0.66175× | 0.64493× |
| Forward | 16384-distribution-change | 476.209 | 479.688 | 477.313 | 1.01090× | 1.00043× |
| Forward | reymont-prefix-1024 | 60.219 | 60.459 | 60.604 | 0.99319× | 0.99632× |
| Forward | prefix-natural-1024 | 58.438 | 59.125 | 58.916 | 0.98956× | 1.00015× |
| Forward | prefix-natural-1048576 | 139459.084 | 140234.896 | 200478.687 | 0.69540× | 0.69498× |
| Forward | prefix-random-8192 | 131.333 | 131.750 | 129.750 | 1.03571× | 1.04448× |
| Forward | prefix-random-16384 | 224.771 | 222.521 | 228.250 | 1.01008× | 0.99373× |
| Forward | prefix-random-262144 | 4990.979 | 4956.771 | 5038.292 | 0.99126× | 0.98564× |
| Forward | prefix-random-1048576 | 19896.562 | 19892.396 | 20295.979 | 0.98252× | 0.98268× |
| Reverse | prefix-random-1048576 | 20740.500 | 20543.042 | 21108.375 | 0.98589× | 0.97778× |
| Reverse | prefix-random-262144 | 4982.605 | 4961.729 | 5050.979 | 0.98590× | 0.98224× |
| Reverse | prefix-random-16384 | 224.937 | 224.688 | 235.355 | 0.95330× | 0.97660× |
| Reverse | prefix-random-8192 | 117.646 | 119.959 | 123.312 | 0.94417× | 0.98525× |
| Reverse | prefix-natural-1048576 | 139073.166 | 139118.333 | 199889.833 | 0.69628× | 0.69635× |
| Reverse | prefix-natural-1024 | 58.281 | 58.709 | 58.969 | 0.98462× | 0.99779× |
| Reverse | reymont-prefix-1024 | 58.500 | 58.312 | 58.864 | 0.99304× | 0.99027× |
| Reverse | 16384-distribution-change | 480.833 | 484.833 | 481.250 | 0.97094× | 0.98983× |
| Reverse | 128-biased-dynamic | 12.865 | 13.292 | 19.636 | 0.66305× | 0.67459× |
