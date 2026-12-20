objects-17b/program.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001480 <_mech_compact_numeric_3161_no_growth_composed>:
    166c:      	orr	w24, w21, w12, lsl #9
    1670:      	csel	x6, x24, x6, lo
    1674:      	cmp	x15, #0x1
    1678:      	b.ne	0x1710 <_mech_compact_numeric_3161_no_growth_composed+0x290>
    167c:      	mov	w5, w2
    1680:      	mov	x11, x14
    1684:      	add	x10, x10, #0x1
    1688:      	cmp	x10, x0
    168c:      	b.ne	0x1610 <_mech_compact_numeric_3161_no_growth_composed+0x190>
    1690:      	orr	x2, x5, x6, lsl #32
    1694:      	str	x2, [x23, x20, lsl #3]
    1698:      	and	x21, x9, #0xffff
    169c:      	cbz	x21, 0x1504 <_mech_compact_numeric_3161_no_growth_composed+0x84>
    16a0:      	sub	x19, x19, #0x1
    16a4:      	sub	x0, x4, #0x1
    16a8:      	add	x20, x20, #0x1
    16ac:      	mov	x22, x20
    16b0:      	add	x3, x28, #0x4
    16b4:      	add	x4, x28, #0x40c
    16b8:      	cbnz	x19, 0x15b8 <_mech_compact_numeric_3161_no_growth_composed+0x138>
    16bc:      	ldur	x19, [sp, #0x60]
    16c0:      	str	x23, [x19, #0x30]
    16c4:      	str	x20, [x19, #0x38]
    16c8:      	ldur	x9, [sp, #0x78]
    16cc:      	str	x9, [x19, #0x40]
    16d0:      	ldur	x9, [sp, #0x70]
    16d4:      	str	x9, [x19, #0x48]
    16d8:      	str	x22, [x19, #0x50]
    16dc:      	ldp	x22, x9, [sp, #0x60]
    16e0:      	str	x9, [x22, #0x58]
    16e4:      	mov	x1, #0x0                ; =0
    16e8:      	mov	x0, x1
    16ec:      	add	sp, sp, #0x90
    16f0:      	ldp	x19, x20, [sp], #0x10
    16f4:      	ldp	x21, x22, [sp], #0x10
    16f8:      	ldp	x23, x24, [sp], #0x10
    16fc:      	ldp	x25, x26, [sp], #0x10
    1700:      	ldp	x27, x28, [sp], #0x10
    1704:      	ldp	x29, x30, [sp], #0x10
    1708:      	autibsp
    170c:      	ret
    1710:      	add	x22, x11, #0x2
    1714:      	sub	x21, x20, #0x3
    1718:      	add	x24, x23, x21, lsl #3
    171c:      	sub	x21, x11, #0x2
    1720:      	sub	x24, x24, x21, lsl #3
    1724:      	sub	x5, x15, #0x1
    1728:      	ldr	w27, [x28, x22, lsl #2]
    172c:      	ldr	w21, [x24, #-0x8]!
    1730:      	add	w27, w13, w27
    1734:      	add	w27, w27, w21
    1738:      	cmp	w27, w2
    173c:      	csel	x2, x27, x2, lo
    1740:      	orr	w27, w22, w12, lsl #9
    1744:      	add	x22, x22, #0x1
    1748:      	csel	x6, x27, x6, lo
    174c:      	subs	x5, x5, #0x1
    1750:      	b.eq	0x167c <_mech_compact_numeric_3161_no_growth_composed+0x1fc>
    1754:      	b	0x1728 <_mech_compact_numeric_3161_no_growth_composed+0x2a8>
