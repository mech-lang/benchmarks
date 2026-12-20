0000000000002100 <_mech_compact_numeric_41845_vector>:
    2100:      	pacibsp
    2104:      	stp	x29, x30, [sp, #-0x10]!
    2108:      	mov	x29, sp
    210c:      	stp	x27, x28, [sp, #-0x10]!
    2110:      	stp	x25, x26, [sp, #-0x10]!
    2114:      	stp	x23, x24, [sp, #-0x10]!
    2118:      	stp	x21, x22, [sp, #-0x10]!
    211c:      	stp	x19, x20, [sp, #-0x10]!
    2120:      	sub	sp, sp, #0x90
    2124:      	ldr	x0, [x1, #0x70]
    2128:      	ldr	x0, [x1, #0x78]
    212c:      	ldr	x10, [x1]
    2130:      	ldr	x4, [x1, #0x8]
    2134:      	stur	x4, [sp, #0x80]
    2138:      	ldr	x5, [x1, #0x10]
    213c:      	ldr	x3, [x1, #0x18]
    2140:      	ldr	x0, [x1, #0x20]
    2144:      	stur	x0, [sp, #0x78]
    2148:      	ldr	x8, [x1, #0x28]
    214c:      	stur	x8, [sp, #0x70]
    2150:      	ldr	x6, [x1, #0x30]
    2154:      	ldr	x7, [x1, #0x38]
    2158:      	ldr	x0, [x1, #0x40]
    215c:      	ldr	x0, [x1, #0x48]
    2160:      	ldr	x9, [x1, #0x50]
    2164:      	mov	x25, x9
    2168:      	ldr	x0, [x1, #0x58]
    216c:      	stur	x0, [sp, #0x68]
    2170:      	ldr	x0, [x1, #0x60]
    2174:      	ldr	x0, [x1, #0x68]
    2178:      	ldur	x4, [sp, #0x80]
    217c:      	cmp	x4, x10
    2180:      	b.lo	0x3380 <_mech_compact_numeric_41845_vector+0x1280>
    2184:      	sub	x13, x4, x10
    2188:      	cmp	x13, #0x2
    218c:      	cset	x11, hi
    2190:      	stur	x11, [sp, #0x60]
    2194:      	cmp	x13, #0x2
    2198:      	b.hi	0x21ac <_mech_compact_numeric_41845_vector+0xac>
    219c:      	mov	x23, #0x0               ; =0
    21a0:      	ldur	x8, [sp, #0x68]
    21a4:      	mov	x9, x25
    21a8:      	b	0x3314 <_mech_compact_numeric_41845_vector+0x1214>
    21ac:      	cmp	x13, #0x8
    21b0:      	b.hs	0x270c <_mech_compact_numeric_41845_vector+0x60c>
    21b4:      	cmp	x13, #0x2
    21b8:      	b.hi	0x21c8 <_mech_compact_numeric_41845_vector+0xc8>
    21bc:      	mov	x23, #0x0               ; =0
    21c0:      	mov	x9, x25
    21c4:      	b	0x26f8 <_mech_compact_numeric_41845_vector+0x5f8>
    21c8:      	cmp	x13, #0x4
    21cc:      	b.hs	0x2250 <_mech_compact_numeric_41845_vector+0x150>
    21d0:      	mov	x0, #0x1                ; =1
    21d4:      	add	x1, x10, #0x1
    21d8:      	cmp	x1, x10
    21dc:      	b.lo	0x3390 <_mech_compact_numeric_41845_vector+0x1290>
    21e0:      	cmp	x10, x3
    21e4:      	b.hs	0x339c <_mech_compact_numeric_41845_vector+0x129c>
    21e8:      	ldrb	w11, [x5, x10]
