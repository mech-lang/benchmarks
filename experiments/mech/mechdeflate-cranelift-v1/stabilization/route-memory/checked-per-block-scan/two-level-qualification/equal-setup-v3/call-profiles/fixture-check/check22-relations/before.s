0000000000002180 <_mech_compact_numeric_41845_vector>:
    2180:      	pacibsp
    2184:      	stp	x29, x30, [sp, #-0x10]!
    2188:      	mov	x29, sp
    218c:      	stp	x27, x28, [sp, #-0x10]!
    2190:      	stp	x25, x26, [sp, #-0x10]!
    2194:      	stp	x23, x24, [sp, #-0x10]!
    2198:      	stp	x21, x22, [sp, #-0x10]!
    219c:      	stp	x19, x20, [sp, #-0x10]!
    21a0:      	sub	sp, sp, #0x90
    21a4:      	ldr	x0, [x1, #0x70]
    21a8:      	ldr	x0, [x1, #0x78]
    21ac:      	ldr	x11, [x1]
    21b0:      	ldr	x7, [x1, #0x8]
    21b4:      	stur	x7, [sp, #0x88]
    21b8:      	ldr	x3, [x1, #0x10]
    21bc:      	ldr	x4, [x1, #0x18]
    21c0:      	ldr	x6, [x1, #0x20]
    21c4:      	stur	x6, [sp, #0x80]
    21c8:      	ldr	x0, [x1, #0x28]
    21cc:      	stur	x0, [sp, #0x78]
    21d0:      	ldr	x7, [x1, #0x30]
    21d4:      	ldr	x8, [x1, #0x38]
    21d8:      	ldr	x0, [x1, #0x40]
    21dc:      	ldr	x0, [x1, #0x48]
    21e0:      	ldr	x10, [x1, #0x50]
    21e4:      	stur	x10, [sp, #0x70]
    21e8:      	ldr	x0, [x1, #0x58]
    21ec:      	stur	x0, [sp, #0x68]
    21f0:      	ldr	x0, [x1, #0x60]
    21f4:      	ldr	x0, [x1, #0x68]
    21f8:      	ldur	x0, [sp, #0x88]
    21fc:      	cmp	x0, x11
    2200:      	b.lo	0x347c <_mech_compact_numeric_41845_vector+0x12fc>
    2204:      	sub	x14, x0, x11
    2208:      	cmp	x14, #0x2
    220c:      	cset	x10, hi
    2210:      	stur	x10, [sp, #0x60]
    2214:      	cmp	x14, #0x2
    2218:      	b.hi	0x2228 <_mech_compact_numeric_41845_vector+0xa8>
    221c:      	mov	x23, #0x0               ; =0
    2220:      	ldp	x28, x10, [sp, #0x68]
    2224:      	b	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    2228:      	mov	x13, #0x0               ; =0
    222c:      	ldur	x1, [sp, #0x88]
    2230:      	cmp	x1, x11
    2234:      	b.hs	0x2248 <_mech_compact_numeric_41845_vector+0xc8>
    2238:      	ldur	x10, [sp, #0x70]
    223c:      	mov	x23, x13
    2240:      	ldur	x28, [sp, #0x68]
    2244:      	b	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    2248:      	ldur	x9, [sp, #0x88]
    224c:      	cmp	x9, x11
    2250:      	b.lo	0x348c <_mech_compact_numeric_41845_vector+0x130c>
    2254:      	cmp	x14, #0x8
    2258:      	b.hs	0x27dc <_mech_compact_numeric_41845_vector+0x65c>
    225c:      	cmp	x14, #0x2
    2260:      	b.hi	0x226c <_mech_compact_numeric_41845_vector+0xec>
    2264:      	mov	x23, x13
    2268:      	b	0x27cc <_mech_compact_numeric_41845_vector+0x64c>
