
workercheck29b/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

00000001000082a8
82a8: 	sub	sp, sp, #0x80
82ac: 	stp	x28, x27, [sp, #0x20]
82b0: 	stp	x26, x25, [sp, #0x30]
82b4: 	stp	x24, x23, [sp, #0x40]
82b8: 	stp	x22, x21, [sp, #0x50]
82bc: 	stp	x20, x19, [sp, #0x60]
82c0: 	stp	x29, x30, [sp, #0x70]
82c4: 	add	x29, sp, #0x70
82c8: 	mov	x19, x7
82cc: 	mov	x20, x1
82d0: 	sub	x8, x0, #0x1
82d4: 	sub	x9, x7, #0x1
82d8: 	sub	x10, x1, #0x1
82dc: 	sub	x11, x4, #0x1
82e0: 	orr	x8, x10, x8
82e4: 	orr	x9, x11, x9
82e8: 	orr	x8, x8, x9
82ec: 	orr	x9, x3, x6
82f0: 	orr	x8, x8, x9
82f4: 	tbnz	x8, #0x3f, 8458
82f8: 	mov	x1, #0x0 
82fc: 	add	x8, x19, #0x7f
8300: 	add	x10, x0, #0xd7
8304: 	add	x9, x3, #0xd7
8308: 	sub	x11, x8, x20
830c: 	sub	x12, x10, x20
8310: 	cmp	x12, x9
8314: 	add	x9, x3, #0x7f
8318: 	ccmp	x11, x9, #0x0, hs
831c: 	ccmp	x3, #0x0, #0x4, lo
8320: 	cset	w9, eq
8324: 	sub	x10, x10, x4
8328: 	add	x11, x6, #0x7f
832c: 	sub	x12, x8, x4
8330: 	cmp	x12, x11
8334: 	add	x11, x6, #0xd7
8338: 	ccmp	x10, x11, #0x0, hs
833c: 	ccmp	x6, #0x0, #0x4, lo
8340: 	b.ne	85a8
8344: 	cbz	w9, 85a8
8348: 	sub	x8, x8, x0
834c: 	cmp	x8, #0x157
8350: 	b.lo	85a8
8354: 	cmp	x5, x6
8358: 	b.hi	85a8
835c: 	cmp	x2, x3
8360: 	b.hi	85a8
8364: 	and	x9, x0, #0x7
8368: 	and	x10, x19, #0xf
836c: 	mov	x8, x1
8370: 	orr	x9, x10, x9
8374: 	cbnz	x9, 85ac
8378: 	ldr	x26, [x19]
837c: 	mov	x8, #-0xff00ff00ff00ff1 
8380: 	movk	x8, #0xf010
8384: 	add	x8, x26, x8
8388: 	cmp	x8, #0x3
838c: 	b.hs	83cc
8390: 	ldr	x8, [x0, #0xa0]
8394: 	cbz	x8, 83d8
8398: 	cmp	x20, #0x0
839c: 	csinc	x9, x20, xzr, ne
83a0: 	cmp	x4, #0x0
83a4: 	csinc	x10, x4, xzr, ne
83a8: 	ldr	x8, [x0, #0xb0]
83ac: 	cmp	x8, #0x0
83b0: 	csel	x23, x9, x10, eq
83b4: 	csel	x22, x2, x5, eq
83b8: 	csel	x25, x3, x6, eq
83bc: 	csel	x24, x10, x9, eq
83c0: 	csel	x20, x5, x2, eq
83c4: 	cmp	x25, #0x40
83c8: 	b.ls	83e0
83cc: 	mov	x1, #0x0 
83d0: 	mov	x8, #0x0 
83d4: 	b	85ac
83d8: 	mov	x1, #0x0 
83dc: 	b	85ac
83e0: 	mov	x1, #0x0 
83e4: 	cmp	x8, #0x0
83e8: 	csel	x9, x6, x3, eq
83ec: 	mov	x8, #0x0 
83f0: 	subs	x21, x25, x22
83f4: 	b.lo	85ac
83f8: 	cmp	x20, #0x40
83fc: 	b.hi	85ac
8400: 	cmp	x20, x9
8404: 	b.hi	85ac
8408: 	ldr	x10, [x0, #0xa8]
840c: 	ldp	x28, x27, [x0, #0xb8]
8410: 	adrp	x8, 0x101811000
8414: 	add	x8, x8, #0x4b0
8418: 	ldr	x8, [x8]
841c: 	cbz	x8, 84d8
8420: 	stp	x10, x0, [sp, #0x10]
8424: 	adrp	x0, 0x1017de000
8428: 	add	x0, x0, #0x9c8
842c: 	ldr	x8, [x0]
8430: 	blr	x8
8434: 	ldrb	w8, [x0, #0x48]
8438: 	cmp	w8, #0x1
843c: 	b.eq	84bc
8440: 	cmp	w8, #0x2
8444: 	b.ne	84a0
8448: 	adrp	x0, 0x101760000
844c: 	add	x0, x0, #0x890
8450: 	bl	0x1012443cc
8454: 	b	87b4
8458: 	mov	x21, x0
845c: 	mov	x1, x20
8460: 	mov	x22, x2
8464: 	mov	x23, x3
8468: 	mov	x24, x4
846c: 	mov	x25, x5
8470: 	mov	x26, x6
8474: 	mov	x7, x19
8478: 	bl	0x1012261c8
847c: 	mov	x4, x24
8480: 	mov	x2, x22
8484: 	mov	x5, x25
8488: 	mov	x3, x23
848c: 	mov	x6, x26
8490: 	mov	x8, x0
8494: 	mov	x0, x21
8498: 	tbnz	w8, #0x0, 8378
849c: 	b	83cc
84a0: 	adrp	x1, 8000
84a4: 	add	x1, x1, #0x948
84a8: 	str	x0, [sp, #0x8]
84ac: 	bl	0x1010fee2c
84b0: 	mov	w8, #0x1 
84b4: 	ldr	x0, [sp, #0x8]
84b8: 	strb	w8, [x0, #0x48]
84bc: 	ldr	x8, [x0, #0x20]
84c0: 	mov	x9, #0x7fffffffffffffff 
84c4: 	cmp	x8, x9
84c8: 	b.hs	87a8
84cc: 	ldr	x8, [x0, #0x28]
84d0: 	ldp	x10, x0, [sp, #0x10]
84d4: 	cbnz	x8, 83cc
84d8: 	mov	x1, #0x0 
84dc: 	adrp	x8, 0x1017dc000
84e0: 	add	x8, x8, #0x110
84e4: 	ldr	x9, [x8]
84e8: 	mov	x8, #0x0 
84ec: 	cmp	x27, x28
84f0: 	b.lo	85ac
84f4: 	cmn	x9, #0x1
84f8: 	b.eq	85ac
84fc: 	mov	x28, x0
8500: 	mov	x0, x20
8504: 	mov	x1, x22
8508: 	mov	x2, x21
850c: 	blr	x10
8510: 	mov	x8, x1
8514: 	mov	x1, #0x0 
8518: 	and	x27, x8, #0xfffffffffffffeff
851c: 	tst	x8, #0x100
8520: 	csinc	x24, x24, xzr, ne
8524: 	sub	x9, x27, #0x9
8528: 	cmn	x9, #0x8
852c: 	b.lo	85a8
8530: 	lsl	x8, x8, #55
8534: 	and	x20, x20, x8, asr #63
8538: 	add	x8, x20, x27
853c: 	cmp	x8, x21
8540: 	mov	x8, x1
8544: 	b.hi	85ac
8548: 	ldr	x8, [x28, #0xa0]
854c: 	add	x8, x8, #0x40
8550: 	mov	w9, #0x1 
8554: 	swpab	w9, w8, [x8]
8558: 	cbnz	w8, 83cc
855c: 	ldr	x8, [x28, #0xa0]
8560: 	cmp	x22, #0x10
8564: 	mov	x21, x8
8568: 	b.hs	85d0
856c: 	subs	x9, x22, #0x4
8570: 	b.hs	861c
8574: 	cmp	x22, #0x2
8578: 	b.hs	8710
857c: 	tbnz	w22, #0x0, 871c
8580: 	add	x23, x27, x22
8584: 	add	x9, x8, x22
8588: 	cmp	x27, #0x3
858c: 	b.ls	85fc
8590: 	sub	x10, x27, #0x4
8594: 	str	w0, [x9]
8598: 	ubfiz	x11, x10, #3, #3
859c: 	lsr	x11, x0, x11
85a0: 	str	w11, [x9, x10]
85a4: 	b	8650
85a8: 	mov	x8, x1
85ac: 	mov	x0, x8
85b0: 	ldp	x29, x30, [sp, #0x70]
85b4: 	ldp	x20, x19, [sp, #0x60]
85b8: 	ldp	x22, x21, [sp, #0x50]
85bc: 	ldp	x24, x23, [sp, #0x40]
85c0: 	ldp	x26, x25, [sp, #0x30]
85c4: 	ldp	x28, x27, [sp, #0x20]
85c8: 	add	sp, sp, #0x80
85cc: 	ret
85d0: 	mov	x28, x0
85d4: 	mov	x0, x21
85d8: 	mov	x1, x23
85dc: 	mov	x2, x22
85e0: 	bl	0x1012486b8
85e4: 	mov	x0, x28
85e8: 	mov	x8, x21
85ec: 	add	x23, x27, x22
85f0: 	add	x9, x21, x22
85f4: 	cmp	x27, #0x3
85f8: 	b.hi	8590
85fc: 	cmp	x27, #0x1
8600: 	b.ls	864c
8604: 	sub	x10, x27, #0x2
8608: 	strh	w0, [x9]
860c: 	lsl	x11, x10, #3
8610: 	lsr	x11, x0, x11
8614: 	strh	w11, [x9, x10]
8618: 	b	8650
861c: 	cmp	x22, #0x7
8620: 	b.ls	873c
8624: 	sub	x9, x22, #0x8
8628: 	ldr	x10, [x23]
862c: 	str	x10, [x8]
8630: 	ldr	x10, [x23, x9]
8634: 	str	x10, [x8, x9]
8638: 	add	x23, x27, x22
863c: 	add	x9, x8, x22
8640: 	cmp	x27, #0x3
8644: 	b.hi	8590
8648: 	b	85fc
864c: 	strb	w0, [x9]
8650: 	add	x9, x8, x23
8654: 	cmp	x20, #0x10
8658: 	b.hs	8680
865c: 	subs	x8, x20, #0x4
8660: 	b.hs	86c4
8664: 	cmp	x20, #0x2
8668: 	b.hs	8760
866c: 	tbnz	w20, #0x0, 876c
8670: 	mov	x8, #0xff00ff00ff00ff0 
8674: 	cmp	x26, x8
8678: 	b.ne	869c
867c: 	b	8700
8680: 	add	x0, x8, x23
8684: 	mov	x1, x24
8688: 	mov	x2, x20
868c: 	bl	0x1012486b8
8690: 	mov	x8, #0xff00ff00ff00ff0 
8694: 	cmp	x26, x8
8698: 	b.eq	8700
869c: 	ldr	x9, [x19]
86a0: 	cmp	x9, x8
86a4: 	b.eq	86f8
86a8: 	mov	x8, #0xff00ff00ff00ff0 
86ac: 	movk	x8, #0xff1
86b0: 	cmp	x9, x8
86b4: 	b.ne	86f0
86b8: 	ldr	x0, [x19, #0x8]
86bc: 	bl	7584
86c0: 	b	86f8
86c4: 	cmp	x20, #0x7
86c8: 	b.ls	8788
86cc: 	sub	x8, x20, #0x8
86d0: 	ldr	x10, [x24]
86d4: 	str	x10, [x9]
86d8: 	ldr	x10, [x24, x8]
86dc: 	str	x10, [x9, x8]
86e0: 	mov	x8, #0xff00ff00ff00ff0 
86e4: 	cmp	x26, x8
86e8: 	b.ne	869c
86ec: 	b	8700
86f0: 	add	x0, x19, #0x20
86f4: 	bl	73e4
86f8: 	mov	x8, #0xff00ff00ff00ff0 
86fc: 	str	x8, [x19]
8700: 	add	x8, x23, x25, lsl #32
8704: 	add	x1, x8, x20
8708: 	mov	x8, x21
870c: 	b	85ac
8710: 	ldrh	w9, [x23]
8714: 	strh	w9, [x8]
8718: 	tbz	w22, #0x0, 8580
871c: 	sub	x9, x22, #0x1
8720: 	ldrb	w10, [x23, x9]
8724: 	strb	w10, [x8, x9]
8728: 	add	x23, x27, x22
872c: 	add	x9, x8, x22
8730: 	cmp	x27, #0x3
8734: 	b.hi	8590
8738: 	b	85fc
873c: 	ldr	w10, [x23]
8740: 	str	w10, [x8]
8744: 	ldr	w10, [x23, x9]
8748: 	str	w10, [x8, x9]
874c: 	add	x23, x27, x22
8750: 	add	x9, x8, x22
8754: 	cmp	x27, #0x3
8758: 	b.hi	8590
875c: 	b	85fc
8760: 	ldrh	w8, [x24]
8764: 	strh	w8, [x9]
8768: 	tbz	w20, #0x0, 8670
876c: 	sub	x8, x20, #0x1
8770: 	ldrb	w10, [x24, x8]
8774: 	strb	w10, [x9, x8]
8778: 	mov	x8, #0xff00ff00ff00ff0 
877c: 	cmp	x26, x8
8780: 	b.ne	869c
8784: 	b	8700
8788: 	ldr	w10, [x24]
878c: 	str	w10, [x9]
8790: 	ldr	w10, [x24, x8]
8794: 	str	w10, [x9, x8]
8798: 	mov	x8, #0xff00ff00ff00ff0 
879c: 	cmp	x26, x8
87a0: 	b.ne	869c
87a4: 	b	8700
87a8: 	adrp	x0, 0x101760000
87ac: 	add	x0, x0, #0x8c0
87b0: 	bl	0x1012455e0
87b4: 	brk	#0x1
87b8: 	mov	x8, #0xff00ff00ff00ff0 
87bc: 	str	x8, [x19]
87c0: 	mov	x0, x21
87c4: 	bl	7580
87c8: 	bl	0x1012458b0
87cc: 	bl	0x101245774
87d0: 	bl	0x1012458b0

00000001000087d4
87d4: 	stp	x29, x30, [sp, #-0x10]!
87d8: 	mov	x29, sp
87dc: 	ldr	x8, [x0]
87e0: 	mov	x0, #0x0 
87e4: 	blr	x8
87e8: 	cbz	x0, 881c
87ec: 	ldr	x8, [x0, #0x20]
87f0: 	mov	x9, #0x7fffffffffffffff 
87f4: 	cmp	x8, x9
87f8: 	b.hs	8810
87fc: 	ldr	x8, [x0, #0x28]
8800: 	cmp	x8, #0x0
8804: 	cset	w0, ne
8808: 	ldp	x29, x30, [sp], #0x10
880c: 	ret
8810: 	adrp	x0, 0x101760000
8814: 	add	x0, x0, #0x8c0
8818: 	bl	0x1012455e0
881c: 	adrp	x0, 0x101760000
8820: 	add	x0, x0, #0x890
8824: 	bl	0x1012443cc

0000000100008828
8828: 	stp	x22, x21, [sp, #-0x30]!
882c: 	stp	x20, x19, [sp, #0x10]
8830: 	stp	x29, x30, [sp, #0x20]
8834: 	add	x29, sp, #0x20
8838: 	cbz	x0, 8854
883c: 	mov	x19, x0
8840: 	and	x8, x0, #0x3
8844: 	sub	x9, x8, #0x2
8848: 	cmp	x9, #0x2
884c: 	ccmp	x8, #0x0, #0x4, hs
8850: 	b.ne	8864
8854: 	ldp	x29, x30, [sp, #0x20]
8858: 	ldp	x20, x19, [sp, #0x10]
885c: 	ldp	x22, x21, [sp], #0x30
8860: 	ret
8864: 	ldr	x20, [x19, #-0x1]!
8868: 	ldr	x21, [x19, #0x8]
886c: 	ldr	x8, [x21]
8870: 	cbz	x8, 887c
8874: 	mov	x0, x20
8878: 	blr	x8
887c: 	ldr	x8, [x21, #0x8]
8880: 	cbz	x8, 888c
8884: 	mov	x0, x20
8888: 	bl	0x101245e5c
888c: 	mov	x0, x19
8890: 	ldp	x29, x30, [sp, #0x20]
8894: 	ldp	x20, x19, [sp, #0x10]
8898: 	ldp	x22, x21, [sp], #0x30
889c: 	b	0x101245e5c
88a0: 	mov	x8, x21
88a4: 	mov	x21, x0
88a8: 	ldr	x8, [x8, #0x8]
88ac: 	cbz	x8, 88b8
88b0: 	mov	x0, x20
88b4: 	bl	0x101245e5c
88b8: 	mov	x0, x19
88bc: 	bl	0x101245e5c
88c0: 	mov	x0, x21
88c4: 	bl	0x1012481cc

00000001000088c8
88c8: 	stp	x20, x19, [sp, #-0x20]!
88cc: 	stp	x29, x30, [sp, #0x10]
88d0: 	add	x29, sp, #0x10
88d4: 	ldr	x19, [x0]
88d8: 	str	xzr, [x0]
88dc: 	cbz	x19, 88f8
88e0: 	mov	x0, x19
88e4: 	bl	0x101106ba0
88e8: 	mov	x0, x19
88ec: 	ldp	x29, x30, [sp, #0x10]
88f0: 	ldp	x20, x19, [sp], #0x20
88f4: 	b	0x101245e5c
88f8: 	ldp	x29, x30, [sp, #0x10]
88fc: 	ldp	x20, x19, [sp], #0x20
8900: 	ret
8904: 	mov	x20, x0
8908: 	mov	x0, x19
890c: 	bl	0x101245e5c
8910: 	mov	x0, x20
8914: 	bl	0x1012481cc

0000000100008918
8918: 	mov	x8, x1
891c: 	cmp	x1, x3
8920: 	b.ne	8930
8924: 	mov	x1, x2
8928: 	mov	x2, x8
892c: 	b	0x1012486b8
8930: 	stp	x29, x30, [sp, #-0x10]!
8934: 	mov	x29, sp
8938: 	mov	x0, x8
893c: 	mov	x1, x3
8940: 	mov	x2, x4
8944: 	bl	0x101245e24

0000000100008948
8948: 	stp	x20, x19, [sp, #-0x20]!
894c: 	stp	x29, x30, [sp, #0x10]
8950: 	add	x29, sp, #0x10
8954: 	mov	x19, x0
8958: 	ldr	x8, [x0, #0x28]!
895c: 	mov	w9, #0x2 
8960: 	strb	w9, [x0, #0x20]
8964: 	cbz	x8, 897c
8968: 	ldr	x9, [x8]
896c: 	subs	x9, x9, #0x1
8970: 	str	x9, [x8]
8974: 	b.ne	897c
8978: 	bl	0x100be90f0
897c: 	ldr	x8, [x19, #0x8]!
8980: 	cbz	x8, 899c
8984: 	ldr	x9, [x8]
8988: 	subs	x9, x9, #0x1
898c: 	str	x9, [x8]
8990: 	b.ne	899c
8994: 	mov	x0, x19
8998: 	bl	0x100be90f0
899c: 	ldp	x29, x30, [sp, #0x10]
89a0: 	ldp	x20, x19, [sp], #0x20
89a4: 	ret
89a8: 	b	89cc
89ac: 	ldr	x8, [x19, #0x8]!
89b0: 	cbz	x8, 89cc
89b4: 	ldr	x9, [x8]
89b8: 	subs	x9, x9, #0x1
89bc: 	str	x9, [x8]
89c0: 	b.ne	89cc
89c4: 	mov	x0, x19
89c8: 	bl	0x100be90f0
89cc: 	bl	0x101226330
89d0: 	brk	#0x1
89d4: 	bl	0x101245774
89d8: 	bl	0x101245774

00000001000089dc
89dc: 	sub	sp, sp, #0x120
89e0: 	stp	x22, x21, [sp, #0xf0]
89e4: 	stp	x20, x19, [sp, #0x100]
89e8: 	stp	x29, x30, [sp, #0x110]
89ec: 	add	x29, sp, #0x110
89f0: 	ldr	x8, [x0]
89f4: 	ldp	x0, x20, [x8]
89f8: 	str	xzr, [x8]
89fc: 	cbz	x0, 8b04
8a00: 	add	x21, sp, #0x80
8a04: 	add	x8, sp, #0x80
8a08: 	bl	0x10033ce34
8a0c: 	ldrb	w9, [sp, #0xe8]
8a10: 	cmp	w9, #0x2
8a14: 	b.eq	8ab4
8a18: 	ldp	q0, q1, [x21, #0x30]
8a1c: 	ldr	q2, [x21, #0x50]
8a20: 	stp	q1, q2, [sp, #0x50]
8a24: 	ldr	q1, [sp, #0x80]
8a28: 	ldp	q2, q3, [x21, #0x10]
8a2c: 	stp	q1, q2, [sp, #0x10]
8a30: 	ldr	x8, [sp, #0xe0]
8a34: 	str	x8, [sp, #0x70]
8a38: 	stp	q3, q0, [sp, #0x30]
8a3c: 	add	x8, sp, #0x10
8a40: 	ldur	w10, [x21, #0x69]
8a44: 	stur	w10, [sp, #0x79]
8a48: 	ldr	w10, [sp, #0xec]
8a4c: 	str	w10, [sp, #0x7c]
8a50: 	strb	w9, [sp, #0x78]
8a54: 	tbz	w9, #0x0, 8a94
8a58: 	ldp	q0, q1, [sp, #0x50]
8a5c: 	ldp	q3, q2, [sp, #0x30]
8a60: 	stp	q2, q0, [x21, #0x30]
8a64: 	str	q1, [x21, #0x50]
8a68: 	ldp	q0, q1, [sp, #0x10]
8a6c: 	str	q0, [sp, #0x80]
8a70: 	ldr	x9, [sp, #0x70]
8a74: 	str	x9, [sp, #0xe0]
8a78: 	stp	q1, q3, [x21, #0x10]
8a7c: 	ldur	w9, [x8, #0x69]
8a80: 	str	w9, [sp, #0x8]
8a84: 	ldur	w9, [x8, #0x6c]
8a88: 	mov	w8, #0x1 
8a8c: 	stur	w9, [sp, #0xb]
8a90: 	b	8ab8
8a94: 	add	x0, x8, #0x38
8a98: 	bl	0x10110dbb8
8a9c: 	ldr	x19, [sp, #0x48]
8aa0: 	cbz	x19, 8ab4
8aa4: 	mov	x0, x19
