
worker30/paired:        file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100007fd8
7fd8:           sub     sp, sp, #0x100
7fdc:           stp     x28, x27, [sp, #0xa0]
7fe0:           stp     x26, x25, [sp, #0xb0]
7fe4:           stp     x24, x23, [sp, #0xc0]
7fe8:           stp     x22, x21, [sp, #0xd0]
7fec:           stp     x20, x19, [sp, #0xe0]
7ff0:           stp     x29, x30, [sp, #0xf0]
7ff4:           add     x29, sp, #0xf0
7ff8:           mov     x19, x8
7ffc:           tst     x0, #0x7
8000:           mov     x8, #-0xd8
8004:           ccmp    x0, x8, #0x2, eq
8008:           cset    w8, lo
800c:           add     x9, x0, #0xd8
8010:           cmp     x0, #0x0
8014:           csel    x12, x8, x9, eq
8018:           csel    w4, wzr, w8, eq
801c:           tst     x3, #0xf
8020:           mov     x8, #-0x80
8024:           ccmp    x3, x8, #0x2, eq
8028:           cset    w9, lo
802c:           add     x8, x3, #0x80
8030:           cmp     x3, #0x0
8034:           csel    x8, x8, x8, eq
8038:           csel    w5, wzr, w9, eq
803c:           ldp     x10, x11, [x1]
8040:           ldr     x9, [x1, #0x10]
8044:           cmp     x11, x9
8048:           b.hi    8074
804c:           tbnz    x9, #0x3f, 8074
8050:           cbz     x10, 8070
8054:           adds    x16, x9, x10
8058:           b.hs    8074
805c:           mov     w6, #0x1
8060:           ldp     x14, x13, [x2, #0x8]
8064:           cmp     x14, x13
8068:           b.ls    8084
806c:           b       8290
8070:           cbz     x9, 8130
8074:           mov     w6, #0x0
8078:           ldp     x14, x13, [x2, #0x8]
807c:           cmp     x14, x13
8080:           b.hi    8290
8084:           tbnz    x13, #0x3f, 8290
8088:           ldr     x15, [x2]
808c:           cbz     x15, 8118
8090:           adds    x17, x13, x15
8094:           b.hs    8290
8098:           and     w4, w4, w5
809c:           and     w4, w4, w6
80a0:           tbz     w4, #0x0, 8290
80a4:           cmp     x12, x0
80a8:           b.ls    80c4
80ac:           cmp     x8, x3
80b0:           b.ls    80c4
80b4:           cmp     x12, x3
80b8:           b.ls    80c4
80bc:           cmp     x8, x0
80c0:           b.hi    8290
80c4:           cmp     x12, x0
80c8:           b.ls    8148
80cc:           cmp     x8, x3
80d0:           b.ls    8184
80d4:           cmp     x10, x16
80d8:           b.hs    80fc
80dc:           cmp     x10, x12
80e0:           b.hs    80ec
80e4:           cmp     x16, x0
80e8:           b.hi    8290
80ec:           cmp     x10, x8
80f0:           b.hs    80fc
80f4:           cmp     x16, x3
80f8:           b.hi    8290
80fc:           cmp     x17, x15
8100:           b.ls    81b4
8104:           cmp     x12, x15
8108:           b.ls    8170
810c:           cmp     x17, x0
8110:           b.hi    8290
8114:           b       8170
8118:           cbnz    x13, 8290
811c:           mov     x17, #0x0
8120:           and     w4, w4, w5
8124:           and     w4, w4, w6
8128:           tbnz    w4, #0x0, 80a4
812c:           b       8290
8130:           mov     x16, #0x0
8134:           mov     w6, #0x1
8138:           ldp     x14, x13, [x2, #0x8]
813c:           cmp     x14, x13
8140:           b.ls    8084
8144:           b       8290
8148:           cmp     x8, x3
814c:           b.ls    81b4
8150:           cmp     x10, x16
8154:           b.hs    8168
8158:           cmp     x10, x8
815c:           b.hs    8168
8160:           cmp     x16, x3
8164:           b.hi    8290
8168:           cmp     x17, x15
816c:           b.ls    81b4
8170:           cmp     x8, x15
8174:           b.ls    81b4
8178:           cmp     x17, x3
817c:           b.hi    8290
8180:           b       81b4
8184:           cmp     x10, x16
8188:           b.hs    819c
818c:           cmp     x10, x12
8190:           b.hs    819c
8194:           cmp     x16, x0
8198:           b.hi    8290
819c:           cmp     x17, x15
81a0:           b.ls    81b4
81a4:           cmp     x12, x15
81a8:           b.ls    81b4
81ac:           cmp     x17, x0
81b0:           b.hi    8290
81b4:           ldr     x8, [x3, #0x40]
81b8:           mov     x12, #0x4c31
81bc:           movk    x12, #0x4446, lsl #16
81c0:           movk    x12, #0x4348, lsl #32
81c4:           movk    x12, #0x4d45, lsl #48
81c8:           cmp     x8, x12
81cc:           b.ne    8290
81d0:           ldr     x8, [x0, #0xa0]
81d4:           cbz     x8, 8268
81d8:           ldp     x8, x12, [x0, #0x70]
81dc:           cmp     x10, #0x0
81e0:           csel    x11, xzr, x11, eq
81e4:           csinc   x10, x10, xzr, ne
81e8:           cmp     x15, #0x0
81ec:           csel    x14, xzr, x14, eq
81f0:           csinc   x15, x15, xzr, ne
81f4:           stp     x10, x11, [sp, #0x30]
81f8:           stp     x9, x15, [sp, #0x40]
81fc:           stp     x14, x13, [sp, #0x50]
8200:           cmp     x8, #0x2
8204:           b.hs    8660
8208:           cmp     x12, #0x1
820c:           b.hi    866c
8210:           mov     w9, #0x18
8214:           add     x10, sp, #0x30
8218:           madd    x8, x8, x9, x10
821c:           madd    x9, x12, x9, x10
8220:           ldr     q0, [x9]
8224:           stur    q0, [sp, #0x78]
8228:           ldr     x9, [x9, #0x10]
822c:           str     x9, [sp, #0x88]
8230:           ldr     q0, [x8]
8234:           str     q0, [sp, #0x60]
8238:           ldr     x8, [x8, #0x10]
823c:           str     x8, [sp, #0x70]
8240:           ldr     x8, [x0, #0xb0]
8244:           cmp     x8, #0x1
8248:           b.hi    8688
824c:           add     x8, x8, x8, lsl #1
8250:           lsl     x9, x8, #3
8254:           add     x10, sp, #0x60
8258:           add     x8, x10, x9
825c:           ldr     x26, [x8, #0x10]
8260:           cmp     x26, #0x40
8264:           b.ls    82bc
8268:           mov     x8, x0
826c:           mov     x0, x19
8270:           mov     x9, x1
8274:           mov     x1, x8
8278:           mov     x8, x2
827c:           mov     x2, x9
8280:           mov     x4, x3
8284:           mov     x3, x8
8288:           bl      76f8
828c:           b       829c
8290:           mov     w8, #0x1
8294:           stp     xzr, xzr, [x19, #0x8]
8298:           str     x8, [x19]
829c:           ldp     x29, x30, [sp, #0xf0]
82a0:           ldp     x20, x19, [sp, #0xe0]
82a4:           ldp     x22, x21, [sp, #0xd0]
82a8:           ldp     x24, x23, [sp, #0xc0]
82ac:           ldp     x26, x25, [sp, #0xb0]
82b0:           ldp     x28, x27, [sp, #0xa0]
82b4:           add     sp, sp, #0x100
82b8:           ret
82bc:           ldr     x22, [x8, #0x8]
82c0:           subs    x25, x26, x22
82c4:           b.lo    8268
82c8:           sub     x9, x10, x9
82cc:           ldp     x10, x21, [x9, #0x18]!
82d0:           str     x10, [sp, #0x20]
82d4:           cmp     x21, #0x40
82d8:           b.hi    8268
82dc:           ldr     x9, [x9, #0x10]
82e0:           cmp     x21, x9
82e4:           b.hi    8268
82e8:           mov     x27, x1
82ec:           mov     x23, x2
82f0:           str     x3, [sp, #0x28]
82f4:           ldr     x9, [x0, #0xa8]
82f8:           ldr     x8, [x8]
82fc:           stp     x8, x9, [sp, #0x10]
8300:           ldp     x24, x28, [x0, #0xb8]
8304:           mov     x20, x0
8308:           bl      0x10093a88c
830c:           mov     x8, x0
8310:           ldr     x3, [sp, #0x28]
8314:           mov     x2, x23
8318:           mov     x1, x27
831c:           mov     x0, x20
8320:           tbnz    w8, #0x0, 8268
8324:           adrp    x8, 0x1017e0000
8328:           add     x8, x8, #0x100
832c:           ldr     x8, [x8]
8330:           cmp     x28, x24
8334:           b.lo    8268
8338:           cmn     x8, #0x1
833c:           b.eq    8268
8340:           mov     x0, x21
8344:           mov     x1, x22
8348:           mov     x2, x25
834c:           ldr     x8, [sp, #0x18]
8350:           blr     x8
8354:           mov     x2, x23
8358:           ldp     x9, x3, [sp, #0x20]
835c:           mov     x23, x0
8360:           mov     x0, x20
8364:           mov     x8, x1
8368:           mov     x1, x27
836c:           and     x27, x8, #0xfffffffffffffeff
8370:           tst     x8, #0x100
8374:           csinc   x9, x9, xzr, ne
8378:           sub     x10, x27, #0x1
837c:           cmp     x10, #0x7
8380:           b.hi    8268
8384:           lsl     x10, x8, #55
8388:           and     x21, x21, x10, asr #63
838c:           add     x10, x21, x27
8390:           cmp     x10, x25
8394:           b.hi    8268
8398:           ldr     x25, [x0, #0xa0]
839c:           add     x10, x25, #0x70
83a0:           mov     w11, #0x1
83a4:           swpab   w11, w10, [x10]
83a8:           cbnz    w10, 8268
83ac:           mov     w10, #0x1
83b0:           ldadd   x10, x10, [x25]
83b4:           tbnz    x10, #0x3f, 869c
