84c8: cbnz x8, 83b8
84cc: adrp x8, 0x1017dc000
84d0: add x8, x8, #0x110
84d4: ldr x9, [x8]
84d8: cmn x9, #0x1
84dc: b.eq 83b8
84e0: add x10, x9, #0x1
84e4: mov x11, x9
84e8: cas x11, x10, [x8]
84ec: cmp x11, x9
84f0: mov x9, x11
84f4: b.ne 84d8
84f8: cmp x13, x14
84fc: b.hi 83b8
8500: mov x28, x0
8504: mov x0, x20
8508: mov x1, x21
850c: mov x2, x24
8510: blr x27
8514: mov x8, x1
8518: mov x1, #0x0
851c: and x27, x8, #0xfffffffffffffeff
8520: tst x8, #0x100
8524: csinc x23, x23, xzr, ne
8528: sub x9, x27, #0x9
852c: cmn x9, #0x8
8530: b.lo 85a8
8534: lsl x8, x8, #55
8538: and x20, x20, x8, asr #63
853c: add x8, x20, x27
8540: cmp x8, x24
8544: mov x8, x1
8548: b.hi 85ac
854c: ldr x8, [x28, #0xa0]
8550: add x8, x8, #0x40
8554: mov w9, #0x1
8558: swpab w9, w8, [x8]
855c: cbnz w8, 83b8
8560: ldr x24, [x28, #0xa0]
8564: cmp x21, #0x10
8568: b.hs 85d0
856c: subs x8, x21, #0x4
8570: b.hs 8618
8574: cmp x21, #0x2
8578: b.hs 8714
857c: tbnz w21, #0x0, 8720
8580: add x22, x27, x21
8584: add x8, x24, x21
8588: cmp x27, #0x3
858c: b.ls 85f8
8590: sub x9, x27, #0x4
8594: str w0, [x8]
8598: ubfiz x10, x9, #3, #3
859c: lsr x10, x0, x10
85a0: str w10, [x8, x9]
85a4: b 864c
