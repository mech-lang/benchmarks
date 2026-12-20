text25/exit/snapshot/program.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001480 <_mech_compact_numeric_3161_no_growth_composed>:
    166c:      	orr	w24, w21, w12, lsl #9
    1670:      	csel	x6, x24, x6, lo
    1674:      	cmp	x15, #0x1
    1678:      	b.eq	0x16c0 <_mech_compact_numeric_3161_no_growth_composed+0x240>
    167c:      	add	x22, x11, #0x2
    1680:      	sub	x21, x20, #0x3
    1684:      	add	x24, x23, x21, lsl #3
    1688:      	sub	x21, x11, #0x2
    168c:      	sub	x24, x24, x21, lsl #3
    1690:      	sub	x5, x15, #0x1
    1694:      	ldr	w27, [x28, x22, lsl #2]
    1698:      	ldr	w21, [x24, #-0x8]!
    169c:      	add	w27, w13, w27
    16a0:      	add	w27, w27, w21
    16a4:      	cmp	w27, w2
    16a8:      	csel	x2, x27, x2, lo
    16ac:      	orr	w27, w22, w12, lsl #9
    16b0:      	add	x22, x22, #0x1
    16b4:      	csel	x6, x27, x6, lo
    16b8:      	subs	x5, x5, #0x1
    16bc:      	b.ne	0x1694 <_mech_compact_numeric_3161_no_growth_composed+0x214>
    16c0:      	mov	w5, w2
    16c4:      	mov	x11, x14
    16c8:      	add	x10, x10, #0x1
    16cc:      	cmp	x10, x0
    16d0:      	b.ne	0x1610 <_mech_compact_numeric_3161_no_growth_composed+0x190>
    16d4:      	orr	x2, x5, x6, lsl #32
    16d8:      	str	x2, [x23, x20, lsl #3]
    16dc:      	and	x21, x9, #0xffff
    16e0:      	cbz	x21, 0x1504 <_mech_compact_numeric_3161_no_growth_composed+0x84>
    16e4:      	sub	x19, x19, #0x1
    16e8:      	sub	x0, x4, #0x1
    16ec:      	add	x20, x20, #0x1
    16f0:      	mov	x22, x20
    16f4:      	add	x3, x28, #0x4
    16f8:      	add	x4, x28, #0x40c
    16fc:      	cbnz	x19, 0x15b8 <_mech_compact_numeric_3161_no_growth_composed+0x138>
    1700:      	ldur	x19, [sp, #0x60]
    1704:      	str	x23, [x19, #0x30]
    1708:      	str	x20, [x19, #0x38]
    170c:      	ldur	x9, [sp, #0x78]
    1710:      	str	x9, [x19, #0x40]
    1714:      	ldur	x9, [sp, #0x70]
    1718:      	str	x9, [x19, #0x48]
    171c:      	str	x22, [x19, #0x50]
    1720:      	ldp	x22, x9, [sp, #0x60]
    1724:      	str	x9, [x22, #0x58]
    1728:      	mov	x1, #0x0                ; =0
    172c:      	mov	x0, x1
    1730:      	add	sp, sp, #0x90
    1734:      	ldp	x19, x20, [sp], #0x10
    1738:      	ldp	x21, x22, [sp], #0x10
    173c:      	ldp	x23, x24, [sp], #0x10
    1740:      	ldp	x25, x26, [sp], #0x10
    1744:      	ldp	x27, x28, [sp], #0x10
    1748:      	ldp	x29, x30, [sp], #0x10
    174c:      	autibsp
    1750:      	ret
    1754:      	cmp	x15, #0x10
