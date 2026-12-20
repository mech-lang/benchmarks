
worker28/paired:        file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100008164
8164:           sub     sp, sp, #0x160
8168:           stp     x28, x27, [sp, #0x100]
816c:           stp     x26, x25, [sp, #0x110]
8170:           stp     x24, x23, [sp, #0x120]
8174:           stp     x22, x21, [sp, #0x130]
8178:           stp     x20, x19, [sp, #0x140]
817c:           stp     x29, x30, [sp, #0x150]
8180:           add     x29, sp, #0x150
8184:           tst     x0, #0x7
8188:           mov     x9, #-0xd8
818c:           ccmp    x0, x9, #0x2, eq
8190:           cset    w9, lo
8194:           add     x10, x0, #0xd8
8198:           cmp     x0, #0x0
819c:           csel    x13, x8, x10, eq
81a0:           csel    w5, wzr, w9, eq
81a4:           tst     x3, #0xf
81a8:           mov     x9, #-0x80
81ac:           ccmp    x3, x9, #0x2, eq
81b0:           cset    w10, lo
81b4:           add     x9, x3, #0x80
81b8:           cmp     x3, #0x0
81bc:           csel    x9, x8, x9, eq
81c0:           csel    w6, wzr, w10, eq
81c4:           ldp     x11, x12, [x1]
81c8:           ldr     x10, [x1, #0x10]
81cc:           cmp     x12, x10
81d0:           b.hi    81fc
81d4:           tbnz    x10, #0x3f, 81fc
81d8:           cbz     x11, 81f8
81dc:           adds    x17, x10, x11
81e0:           b.hs    81fc
81e4:           mov     w7, #0x1
81e8:           ldp     x15, x14, [x2, #0x8]
81ec:           cmp     x15, x14
81f0:           b.ls    820c
81f4:           b       845c
81f8:           cbz     x10, 82b8
81fc:           mov     w7, #0x0
8200:           ldp     x15, x14, [x2, #0x8]
8204:           cmp     x15, x14
8208:           b.hi    845c
820c:           tbnz    x14, #0x3f, 845c
8210:           ldr     x16, [x2]
8214:           cbz     x16, 82a0
8218:           adds    x4, x14, x16
821c:           b.hs    845c
8220:           and     w5, w5, w6
8224:           and     w5, w5, w7
8228:           tbz     w5, #0x0, 845c
822c:           cmp     x13, x0
8230:           b.ls    824c
8234:           cmp     x9, x3
8238:           b.ls    824c
823c:           cmp     x13, x3
8240:           b.ls    824c
8244:           cmp     x9, x0
8248:           b.hi    845c
824c:           cmp     x13, x0
8250:           b.ls    82d0
8254:           cmp     x9, x3
8258:           b.ls    830c
825c:           cmp     x11, x17
8260:           b.hs    8284
8264:           cmp     x11, x13
8268:           b.hs    8274
826c:           cmp     x17, x0
8270:           b.hi    845c
8274:           cmp     x11, x9
8278:           b.hs    8284
827c:           cmp     x17, x3
8280:           b.hi    845c
8284:           cmp     x4, x16
8288:           b.ls    833c
828c:           cmp     x13, x16
8290:           b.ls    82f8
8294:           cmp     x4, x0
8298:           b.hi    845c
829c:           b       82f8
82a0:           cbnz    x14, 845c
82a4:           mov     x4, #0x0
82a8:           and     w5, w5, w6
82ac:           and     w5, w5, w7
82b0:           tbnz    w5, #0x0, 822c
82b4:           b       845c
82b8:           mov     x17, #0x0
82bc:           mov     w7, #0x1
82c0:           ldp     x15, x14, [x2, #0x8]
82c4:           cmp     x15, x14
82c8:           b.ls    820c
82cc:           b       845c
82d0:           cmp     x9, x3
82d4:           b.ls    833c
82d8:           cmp     x11, x17
82dc:           b.hs    82f0
82e0:           cmp     x11, x9
82e4:           b.hs    82f0
82e8:           cmp     x17, x3
82ec:           b.hi    845c
82f0:           cmp     x4, x16
82f4:           b.ls    833c
82f8:           cmp     x9, x16
82fc:           b.ls    833c
8300:           cmp     x4, x3
8304:           b.hi    845c
8308:           b       833c
830c:           cmp     x11, x17
8310:           b.hs    8324
8314:           cmp     x11, x13
8318:           b.hs    8324
831c:           cmp     x17, x0
8320:           b.hi    845c
8324:           cmp     x4, x16
8328:           b.ls    833c
832c:           cmp     x13, x16
8330:           b.ls    833c
8334:           cmp     x4, x0
8338:           b.hi    845c
833c:           ldr     x9, [x3, #0x40]
8340:           mov     x13, #0x4c31
8344:           movk    x13, #0x4446, lsl #16
8348:           movk    x13, #0x4348, lsl #32
834c:           movk    x13, #0x4d45, lsl #48
8350:           cmp     x9, x13
8354:           b.ne    845c
8358:           mov     x21, x1
835c:           mov     x20, x2
8360:           mov     x19, x3
8364:           ldr     x9, [x0, #0xa0]
8368:           cbz     x9, 8500
836c:           ldp     x9, x13, [x0, #0x70]
8370:           cmp     x11, #0x0
8374:           csel    x12, xzr, x12, eq
8378:           csinc   x11, x11, xzr, ne
837c:           cmp     x16, #0x0
8380:           csel    x15, xzr, x15, eq
8384:           csinc   x16, x16, xzr, ne
8388:           stp     x11, x12, [sp, #0x20]
838c:           stp     x10, x16, [sp, #0x30]
8390:           stp     x15, x14, [sp, #0x40]
8394:           cmp     x9, #0x2
8398:           b.hs    8880
839c:           cmp     x13, #0x1
83a0:           b.hi    888c
83a4:           mov     w10, #0x18
83a8:           add     x11, sp, #0x20
83ac:           madd    x9, x9, x10, x11
83b0:           madd    x10, x13, x10, x11
83b4:           ldr     q0, [x10]
83b8:           stur    q0, [sp, #0x68]
83bc:           ldr     x10, [x10, #0x10]
83c0:           str     x10, [sp, #0x78]
83c4:           ldr     q0, [x9]
83c8:           str     q0, [sp, #0x50]
83cc:           ldr     x9, [x9, #0x10]
83d0:           str     x9, [sp, #0x60]
83d4:           ldr     x9, [x0, #0xb0]
83d8:           cmp     x9, #0x1
83dc:           b.hi    88a8
83e0:           add     x9, x9, x9, lsl #1
83e4:           lsl     x10, x9, #3
83e8:           add     x11, sp, #0x50
83ec:           add     x9, x11, x10
83f0:           ldr     x27, [x9, #0x10]
83f4:           cmp     x27, #0x40
83f8:           b.hi    8500
83fc:           ldr     x22, [x9, #0x8]
8400:           subs    x25, x27, x22
8404:           b.lo    8500
8408:           sub     x10, x11, x10
840c:           ldp     x11, x24, [x10, #0x18]!
8410:           cmp     x24, #0x40
8414:           b.hi    8500
8418:           ldr     x10, [x10, #0x10]
841c:           cmp     x24, x10
8420:           b.hi    8500
8424:           stp     x11, x8, [sp, #0x10]
8428:           ldr     x10, [x0, #0xa8]
842c:           ldr     x8, [x9]
8430:           stp     x8, x10, [sp]
8434:           ldp     x26, x23, [x0, #0xb8]
8438:           mov     x28, x0
843c:           bl      0x10093aad8
8440:           tbz     w0, #0x0, 8488
8444:           mov     w8, #0xc
8448:           strb    w8, [sp, #0x88]
844c:           adrp    x8, 0x10124b000
8450:           add     x8, x8, #0xc28
8454:           mov     w9, #0x42
8458:           b       84e4
845c:           mov     w9, #0x1
8460:           stp     xzr, xzr, [x8, #0x8]
8464:           str     x9, [x8]
8468:           ldp     x29, x30, [sp, #0x150]
846c:           ldp     x20, x19, [sp, #0x140]
8470:           ldp     x22, x21, [sp, #0x130]
8474:           ldp     x24, x23, [sp, #0x120]
8478:           ldp     x26, x25, [sp, #0x110]
847c:           ldp     x28, x27, [sp, #0x100]
8480:           add     sp, sp, #0x160
8484:           ret
8488:           adrp    x9, 0x1017e0000
848c:           add     x9, x9, #0x100
8490:           ldr     x8, [x9]
8494:           cmn     x8, #0x1
8498:           b.eq    84d0
849c:           add     x10, x8, #0x1
84a0:           mov     x11, x8
84a4:           cas     x11, x10, [x9]
84a8:           cmp     x11, x8
84ac:           mov     x8, x11
84b0:           b.ne    8494
84b4:           cmp     x26, x23
84b8:           b.ls    851c
84bc:           mov     w8, #0x6
84c0:           strb    w8, [sp, #0x88]
84c4:           stp     x26, x23, [sp, #0x90]
84c8:           str     wzr, [sp, #0xa0]
84cc:           b       84e8
84d0:           mov     w8, #0xc
84d4:           strb    w8, [sp, #0x88]
84d8:           adrp    x8, 0x10124b000
84dc:           add     x8, x8, #0xc03
84e0:           mov     w9, #0x25
84e4:           stp     x8, x9, [sp, #0x90]
84e8:           mov     w8, #0x1
84ec:           str     x8, [sp, #0x80]
84f0:           add     x0, sp, #0x80
84f4:           bl      7134
84f8:           ldr     x8, [sp, #0x18]
84fc:           mov     x0, x28
8500:           mov     x1, x0
8504:           mov     x0, x8
8508:           mov     x2, x21
850c:           mov     x3, x20
8510:           mov     x4, x19
8514:           bl      7830
8518:           b       8468
851c:           add     x9, sp, #0x80
8520:           stp     x26, x23, [sp, #0x90]
8524:           stp     xzr, x8, [sp, #0x80]
8528:           stp     xzr, xzr, [x9, #0x20]
852c:           ldur    q0, [x9, #0x18]
8530:           ldur    q1, [x9, #0x8]
8534:           stp     q1, q0, [x29, #-0x90]
8538:           ldur    q0, [x9, #0x28]
853c:           stur    q0, [x29, #-0x70]
8540:           ldur    x8, [x9, #0x38]
8544:           stur    x8, [x29, #-0x60]
8548:           sub     x23, x29, #0x90
854c:           ldur    x8, [x29, #-0x78]
8550:           cbz     x8, 856c
8554:           ldr     x9, [x8]
8558:           subs    x9, x9, #0x1
855c:           str     x9, [x8]
8560:           b.ne    856c
8564:           add     x0, x23, #0x18
8568:           bl      0x100adc1c8
856c:           ldur    x8, [x29, #-0x70]
8570:           cbz     x8, 8590
8574:           mov     x9, #-0x1
8578:           ldaddl  x9, x8, [x8]
857c:           cmp     x8, #0x1
8580:           b.ne    8590
8584:           dmb     ishld
8588:           add     x0, x23, #0x20
858c:           bl      0x100ee31e8
8590:           mov     x0, x24
8594:           mov     x1, x22
8598:           mov     x2, x25
859c:           ldr     x8, [sp, #0x8]
85a0:           blr     x8
85a4:           mov     x9, x0
85a8:           and     x23, x1, #0xfffffffffffffeff
85ac:           tst     x1, #0x100
85b0:           ldp     x11, x8, [sp, #0x10]
85b4:           csinc   x10, x11, xzr, ne
85b8:           sub     x26, x23, #0x1
85bc:           cmp     x26, #0x7
85c0:           mov     x0, x28
85c4:           b.hi    8500
85c8:           lsl     x11, x1, #55
85cc:           and     x24, x24, x11, asr #63
85d0:           add     x11, x24, x23
85d4:           cmp     x11, x25
85d8:           b.hi    8500
85dc:           ldr     x25, [x0, #0xa0]
85e0:           add     x11, x25, #0x70
85e4:           mov     w12, #0x1
85e8:           swpab   w12, w11, [x11]
85ec:           cbnz    w11, 8500
85f0:           stp     x1, x10, [sp, #0x8]
85f4:           mov     w8, #0x1
85f8:           ldadd   x8, x8, [x25]
85fc:           tbnz    x8, #0x3f, 88bc
