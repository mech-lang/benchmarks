
workercheck24g/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100008294
8294: 	sub	sp, sp, #0x80
8298: 	stp	x28, x27, [sp, #0x20]
829c: 	stp	x26, x25, [sp, #0x30]
82a0: 	stp	x24, x23, [sp, #0x40]
82a4: 	stp	x22, x21, [sp, #0x50]
82a8: 	stp	x20, x19, [sp, #0x60]
82ac: 	stp	x29, x30, [sp, #0x70]
82b0: 	add	x29, sp, #0x70
82b4: 	mov	x19, x7
82b8: 	mov	x20, x1
82bc: 	sub	x8, x0, #0x1
82c0: 	sub	x9, x7, #0x1
82c4: 	sub	x10, x1, #0x1
82c8: 	sub	x11, x4, #0x1
82cc: 	orr	x8, x10, x8
82d0: 	orr	x9, x11, x9
82d4: 	orr	x8, x8, x9
82d8: 	orr	x9, x3, x6
82dc: 	orr	x8, x8, x9
82e0: 	tbnz	x8, #0x3f, 8448
82e4: 	mov	x1, #0x0 
82e8: 	add	x8, x19, #0x7f
82ec: 	add	x10, x0, #0xd7
82f0: 	add	x9, x3, #0xd7
82f4: 	sub	x11, x8, x20
82f8: 	sub	x12, x10, x20
82fc: 	cmp	x12, x9
8300: 	add	x9, x3, #0x7f
8304: 	ccmp	x11, x9, #0x0, hs
8308: 	ccmp	x3, #0x0, #0x4, lo
830c: 	cset	w9, eq
8310: 	sub	x10, x10, x4
8314: 	add	x11, x6, #0x7f
8318: 	sub	x12, x8, x4
831c: 	cmp	x12, x11
8320: 	add	x11, x6, #0xd7
8324: 	ccmp	x10, x11, #0x0, hs
8328: 	ccmp	x6, #0x0, #0x4, lo
832c: 	b.ne	85a8
8330: 	cbz	w9, 85a8
8334: 	sub	x8, x8, x0
8338: 	cmp	x8, #0x157
833c: 	b.lo	85a8
8340: 	cmp	x5, x6
8344: 	b.hi	85a8
8348: 	cmp	x2, x3
834c: 	b.hi	85a8
8350: 	and	x9, x0, #0x7
8354: 	and	x10, x19, #0xf
8358: 	mov	x8, x1
835c: 	orr	x9, x10, x9
8360: 	cbnz	x9, 85ac
8364: 	ldr	x26, [x19]
8368: 	mov	x8, #-0xff00ff00ff00ff1 
836c: 	movk	x8, #0xf010
8370: 	add	x8, x26, x8
8374: 	cmp	x8, #0x3
8378: 	b.hs	83b8
837c: 	ldr	x8, [x0, #0xa0]
8380: 	cbz	x8, 83c4
8384: 	cmp	x20, #0x0
8388: 	csinc	x9, x20, xzr, ne
838c: 	cmp	x4, #0x0
8390: 	csinc	x10, x4, xzr, ne
8394: 	ldr	x8, [x0, #0xb0]
8398: 	cmp	x8, #0x0
839c: 	csel	x22, x9, x10, eq
83a0: 	csel	x21, x2, x5, eq
83a4: 	csel	x25, x3, x6, eq
83a8: 	csel	x23, x10, x9, eq
83ac: 	csel	x20, x5, x2, eq
83b0: 	cmp	x25, #0x40
83b4: 	b.ls	83cc
83b8: 	mov	x1, #0x0 
83bc: 	mov	x8, #0x0 
83c0: 	b	85ac
83c4: 	mov	x1, #0x0 
83c8: 	b	85ac
83cc: 	mov	x1, #0x0 
83d0: 	cmp	x8, #0x0
83d4: 	csel	x9, x6, x3, eq
83d8: 	mov	x8, #0x0 
83dc: 	subs	x24, x25, x21
83e0: 	b.lo	85ac
83e4: 	cmp	x20, #0x40
83e8: 	b.hi	85ac
83ec: 	cmp	x20, x9
83f0: 	b.hi	85ac
83f4: 	ldr	x27, [x0, #0xa8]
83f8: 	ldp	x13, x14, [x0, #0xb8]
83fc: 	adrp	x8, 0x101811000
8400: 	add	x8, x8, #0x4b0
8404: 	ldr	x8, [x8]
8408: 	cbz	x8, 84cc
840c: 	stp	x14, x13, [sp, #0x10]
8410: 	mov	x28, x0
8414: 	adrp	x0, 0x1017de000
8418: 	add	x0, x0, #0x9c8
841c: 	ldr	x8, [x0]
8420: 	blr	x8
8424: 	ldrb	w8, [x0, #0x48]
8428: 	cmp	w8, #0x1
842c: 	b.eq	84ac
8430: 	cmp	w8, #0x2
8434: 	b.ne	8490
8438: 	adrp	x0, 0x101760000
843c: 	add	x0, x0, #0x890
8440: 	bl	0x101243dcc
8444: 	b	87b8
8448: 	mov	x21, x0
844c: 	mov	x1, x20
8450: 	mov	x22, x2
8454: 	mov	x23, x3
8458: 	mov	x24, x4
845c: 	mov	x25, x5
8460: 	mov	x26, x6
8464: 	mov	x7, x19
8468: 	bl	0x101225bc8
846c: 	mov	x4, x24
8470: 	mov	x2, x22
8474: 	mov	x5, x25
8478: 	mov	x3, x23
847c: 	mov	x6, x26
8480: 	mov	x8, x0
8484: 	mov	x0, x21
8488: 	tbnz	w8, #0x0, 8364
848c: 	b	83b8
8490: 	adrp	x1, 8000
8494: 	add	x1, x1, #0x94c
8498: 	str	x0, [sp, #0x8]
849c: 	bl	0x1010fe84c
84a0: 	mov	w8, #0x1 
84a4: 	ldr	x0, [sp, #0x8]
84a8: 	strb	w8, [x0, #0x48]
84ac: 	ldr	x8, [x0, #0x20]
84b0: 	mov	x9, #0x7fffffffffffffff 
84b4: 	cmp	x8, x9
84b8: 	b.hs	87ac
84bc: 	ldr	x8, [x0, #0x28]
84c0: 	mov	x0, x28
84c4: 	ldp	x14, x13, [sp, #0x10]
84c8: 	cbnz	x8, 83b8
84cc: 	adrp	x8, 0x1017dc000
84d0: 	add	x8, x8, #0x110
84d4: 	ldr	x9, [x8]
84d8: 	cmn	x9, #0x1
84dc: 	b.eq	83b8
84e0: 	add	x10, x9, #0x1
84e4: 	mov	x11, x9
84e8: 	cas	x11, x10, [x8]
84ec: 	cmp	x11, x9
84f0: 	mov	x9, x11
84f4: 	b.ne	84d8
84f8: 	cmp	x13, x14
84fc: 	b.hi	83b8
8500: 	mov	x28, x0
8504: 	mov	x0, x20
8508: 	mov	x1, x21
850c: 	mov	x2, x24
8510: 	blr	x27
8514: 	mov	x8, x1
8518: 	mov	x1, #0x0 
851c: 	and	x27, x8, #0xfffffffffffffeff
8520: 	tst	x8, #0x100
8524: 	csinc	x23, x23, xzr, ne
8528: 	sub	x9, x27, #0x9
852c: 	cmn	x9, #0x8
8530: 	b.lo	85a8
8534: 	lsl	x8, x8, #55
8538: 	and	x20, x20, x8, asr #63
853c: 	add	x8, x20, x27
8540: 	cmp	x8, x24
8544: 	mov	x8, x1
8548: 	b.hi	85ac
854c: 	ldr	x8, [x28, #0xa0]
8550: 	add	x8, x8, #0x40
8554: 	mov	w9, #0x1 
8558: 	swpab	w9, w8, [x8]
855c: 	cbnz	w8, 83b8
8560: 	ldr	x24, [x28, #0xa0]
8564: 	cmp	x21, #0x10
8568: 	b.hs	85d0
856c: 	subs	x8, x21, #0x4
8570: 	b.hs	8618
8574: 	cmp	x21, #0x2
8578: 	b.hs	8714
857c: 	tbnz	w21, #0x0, 8720
8580: 	add	x22, x27, x21
8584: 	add	x8, x24, x21
8588: 	cmp	x27, #0x3
858c: 	b.ls	85f8
8590: 	sub	x9, x27, #0x4
8594: 	str	w0, [x8]
8598: 	ubfiz	x10, x9, #3, #3
859c: 	lsr	x10, x0, x10
85a0: 	str	w10, [x8, x9]
85a4: 	b	864c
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
85d4: 	mov	x0, x24
85d8: 	mov	x1, x22
85dc: 	mov	x2, x21
85e0: 	bl	0x1012480b8
85e4: 	mov	x0, x28
85e8: 	add	x22, x27, x21
85ec: 	add	x8, x24, x21
85f0: 	cmp	x27, #0x3
85f4: 	b.hi	8590
85f8: 	cmp	x27, #0x1
85fc: 	b.ls	8648
8600: 	sub	x9, x27, #0x2
8604: 	strh	w0, [x8]
8608: 	lsl	x10, x9, #3
860c: 	lsr	x10, x0, x10
8610: 	strh	w10, [x8, x9]
8614: 	b	864c
8618: 	cmp	x21, #0x7
861c: 	b.ls	8740
8620: 	sub	x8, x21, #0x8
8624: 	ldr	x9, [x22]
8628: 	str	x9, [x24]
862c: 	ldr	x9, [x22, x8]
8630: 	str	x9, [x24, x8]
8634: 	add	x22, x27, x21
8638: 	add	x8, x24, x21
863c: 	cmp	x27, #0x3
8640: 	b.hi	8590
8644: 	b	85f8
8648: 	strb	w0, [x8]
864c: 	add	x8, x24, x22
8650: 	cmp	x20, #0x10
8654: 	b.hs	8680
8658: 	mov	x21, x24
865c: 	subs	x9, x20, #0x4
8660: 	b.hs	86c8
8664: 	cmp	x20, #0x2
8668: 	b.hs	8764
866c: 	tbnz	w20, #0x0, 8770
8670: 	mov	x8, #0xff00ff00ff00ff0 
8674: 	cmp	x26, x8
8678: 	b.ne	86a0
867c: 	b	8704
8680: 	mov	x21, x24
8684: 	add	x0, x24, x22
8688: 	mov	x1, x23
868c: 	mov	x2, x20
8690: 	bl	0x1012480b8
8694: 	mov	x8, #0xff00ff00ff00ff0 
8698: 	cmp	x26, x8
869c: 	b.eq	8704
86a0: 	ldr	x9, [x19]
86a4: 	cmp	x9, x8
86a8: 	b.eq	86fc
86ac: 	mov	x8, #0xff00ff00ff00ff0 
86b0: 	movk	x8, #0xff1
86b4: 	cmp	x9, x8
86b8: 	b.ne	86f4
86bc: 	ldr	x0, [x19, #0x8]
86c0: 	bl	7584
86c4: 	b	86fc
86c8: 	cmp	x20, #0x7
86cc: 	b.ls	878c
86d0: 	sub	x9, x20, #0x8
86d4: 	ldr	x10, [x23]
86d8: 	str	x10, [x8]
86dc: 	ldr	x10, [x23, x9]
86e0: 	str	x10, [x8, x9]
86e4: 	mov	x8, #0xff00ff00ff00ff0 
86e8: 	cmp	x26, x8
86ec: 	b.ne	86a0
86f0: 	b	8704
86f4: 	add	x0, x19, #0x20
86f8: 	bl	73e4
86fc: 	mov	x8, #0xff00ff00ff00ff0 
8700: 	str	x8, [x19]
8704: 	add	x8, x22, x25, lsl #32
8708: 	add	x1, x8, x20
870c: 	mov	x8, x21
8710: 	b	85ac
8714: 	ldrh	w8, [x22]
8718: 	strh	w8, [x24]
871c: 	tbz	w21, #0x0, 8580
8720: 	sub	x8, x21, #0x1
8724: 	ldrb	w9, [x22, x8]
8728: 	strb	w9, [x24, x8]
872c: 	add	x22, x27, x21
8730: 	add	x8, x24, x21
8734: 	cmp	x27, #0x3
8738: 	b.hi	8590
873c: 	b	85f8
8740: 	ldr	w9, [x22]
8744: 	str	w9, [x24]
8748: 	ldr	w9, [x22, x8]
874c: 	str	w9, [x24, x8]
8750: 	add	x22, x27, x21
8754: 	add	x8, x24, x21
8758: 	cmp	x27, #0x3
875c: 	b.hi	8590
8760: 	b	85f8
8764: 	ldrh	w9, [x23]
8768: 	strh	w9, [x8]
876c: 	tbz	w20, #0x0, 8670
8770: 	sub	x9, x20, #0x1
8774: 	ldrb	w10, [x23, x9]
8778: 	strb	w10, [x8, x9]
877c: 	mov	x8, #0xff00ff00ff00ff0 
8780: 	cmp	x26, x8
8784: 	b.ne	86a0
8788: 	b	8704
878c: 	ldr	w10, [x23]
8790: 	str	w10, [x8]
8794: 	ldr	w10, [x23, x9]
8798: 	str	w10, [x8, x9]
879c: 	mov	x8, #0xff00ff00ff00ff0 
87a0: 	cmp	x26, x8
87a4: 	b.ne	86a0
87a8: 	b	8704
87ac: 	adrp	x0, 0x101760000
87b0: 	add	x0, x0, #0x8c0
87b4: 	bl	0x101244fe0
87b8: 	brk	#0x1
87bc: 	mov	x8, #0xff00ff00ff00ff0 
87c0: 	str	x8, [x19]
87c4: 	mov	x0, x21
87c8: 	bl	7580
87cc: 	bl	0x1012452b0
87d0: 	bl	0x101245174
87d4: 	bl	0x1012452b0

00000001000087d8
87d8: 	stp	x29, x30, [sp, #-0x10]!
87dc: 	mov	x29, sp
87e0: 	ldr	x8, [x0]
87e4: 	mov	x0, #0x0 
87e8: 	blr	x8
87ec: 	cbz	x0, 8820
87f0: 	ldr	x8, [x0, #0x20]
87f4: 	mov	x9, #0x7fffffffffffffff 
87f8: 	cmp	x8, x9
87fc: 	b.hs	8814
8800: 	ldr	x8, [x0, #0x28]
8804: 	cmp	x8, #0x0
8808: 	cset	w0, ne
880c: 	ldp	x29, x30, [sp], #0x10
8810: 	ret
8814: 	adrp	x0, 0x101760000
8818: 	add	x0, x0, #0x8c0
881c: 	bl	0x101244fe0
8820: 	adrp	x0, 0x101760000
8824: 	add	x0, x0, #0x890
8828: 	bl	0x101243dcc

000000010000882c
882c: 	stp	x22, x21, [sp, #-0x30]!
8830: 	stp	x20, x19, [sp, #0x10]
8834: 	stp	x29, x30, [sp, #0x20]
8838: 	add	x29, sp, #0x20
883c: 	cbz	x0, 8858
8840: 	mov	x19, x0
8844: 	and	x8, x0, #0x3
8848: 	sub	x9, x8, #0x2
884c: 	cmp	x9, #0x2
8850: 	ccmp	x8, #0x0, #0x4, hs
8854: 	b.ne	8868
8858: 	ldp	x29, x30, [sp, #0x20]
885c: 	ldp	x20, x19, [sp, #0x10]
8860: 	ldp	x22, x21, [sp], #0x30
8864: 	ret
8868: 	ldr	x20, [x19, #-0x1]!
886c: 	ldr	x21, [x19, #0x8]
8870: 	ldr	x8, [x21]
8874: 	cbz	x8, 8880
8878: 	mov	x0, x20
887c: 	blr	x8
8880: 	ldr	x8, [x21, #0x8]
8884: 	cbz	x8, 8890
8888: 	mov	x0, x20
888c: 	bl	0x10124585c
8890: 	mov	x0, x19
8894: 	ldp	x29, x30, [sp, #0x20]
8898: 	ldp	x20, x19, [sp, #0x10]
889c: 	ldp	x22, x21, [sp], #0x30
88a0: 	b	0x10124585c
88a4: 	mov	x8, x21
88a8: 	mov	x21, x0
88ac: 	ldr	x8, [x8, #0x8]
88b0: 	cbz	x8, 88bc
88b4: 	mov	x0, x20
88b8: 	bl	0x10124585c
88bc: 	mov	x0, x19
88c0: 	bl	0x10124585c
88c4: 	mov	x0, x21
88c8: 	bl	0x101247bcc

00000001000088cc
88cc: 	stp	x20, x19, [sp, #-0x20]!
88d0: 	stp	x29, x30, [sp, #0x10]
88d4: 	add	x29, sp, #0x10
88d8: 	ldr	x19, [x0]
88dc: 	str	xzr, [x0]
88e0: 	cbz	x19, 88fc
88e4: 	mov	x0, x19
88e8: 	bl	0x1011065c0
88ec: 	mov	x0, x19
88f0: 	ldp	x29, x30, [sp, #0x10]
88f4: 	ldp	x20, x19, [sp], #0x20
88f8: 	b	0x10124585c
88fc: 	ldp	x29, x30, [sp, #0x10]
8900: 	ldp	x20, x19, [sp], #0x20
8904: 	ret
8908: 	mov	x20, x0
890c: 	mov	x0, x19
8910: 	bl	0x10124585c
8914: 	mov	x0, x20
8918: 	bl	0x101247bcc

000000010000891c
891c: 	mov	x8, x1
8920: 	cmp	x1, x3
8924: 	b.ne	8934
8928: 	mov	x1, x2
892c: 	mov	x2, x8
8930: 	b	0x1012480b8
8934: 	stp	x29, x30, [sp, #-0x10]!
8938: 	mov	x29, sp
893c: 	mov	x0, x8
8940: 	mov	x1, x3
8944: 	mov	x2, x4
8948: 	bl	0x101245824

000000010000894c
894c: 	stp	x20, x19, [sp, #-0x20]!
8950: 	stp	x29, x30, [sp, #0x10]
8954: 	add	x29, sp, #0x10
8958: 	mov	x19, x0
895c: 	ldr	x8, [x0, #0x28]!
8960: 	mov	w9, #0x2 
8964: 	strb	w9, [x0, #0x20]
8968: 	cbz	x8, 8980
896c: 	ldr	x9, [x8]
8970: 	subs	x9, x9, #0x1
8974: 	str	x9, [x8]
8978: 	b.ne	8980
897c: 	bl	0x100be8a84
8980: 	ldr	x8, [x19, #0x8]!
8984: 	cbz	x8, 89a0
8988: 	ldr	x9, [x8]
898c: 	subs	x9, x9, #0x1
8990: 	str	x9, [x8]
8994: 	b.ne	89a0
8998: 	mov	x0, x19
899c: 	bl	0x100be8a84
89a0: 	ldp	x29, x30, [sp, #0x10]
89a4: 	ldp	x20, x19, [sp], #0x20
89a8: 	ret
89ac: 	b	89d0
89b0: 	ldr	x8, [x19, #0x8]!
89b4: 	cbz	x8, 89d0
89b8: 	ldr	x9, [x8]
89bc: 	subs	x9, x9, #0x1
89c0: 	str	x9, [x8]
89c4: 	b.ne	89d0
89c8: 	mov	x0, x19
89cc: 	bl	0x100be8a84
89d0: 	bl	0x101225d30
89d4: 	brk	#0x1
89d8: 	bl	0x101245174
89dc: 	bl	0x101245174

00000001000089e0
89e0: 	sub	sp, sp, #0x120
89e4: 	stp	x22, x21, [sp, #0xf0]
89e8: 	stp	x20, x19, [sp, #0x100]
89ec: 	stp	x29, x30, [sp, #0x110]
89f0: 	add	x29, sp, #0x110
89f4: 	ldr	x8, [x0]
89f8: 	ldp	x0, x20, [x8]
89fc: 	str	xzr, [x8]
8a00: 	cbz	x0, 8b08
8a04: 	add	x21, sp, #0x80
8a08: 	add	x8, sp, #0x80
8a0c: 	bl	0x1003d0410
8a10: 	ldrb	w9, [sp, #0xe8]
8a14: 	cmp	w9, #0x2
8a18: 	b.eq	8ab8
8a1c: 	ldp	q0, q1, [x21, #0x30]
8a20: 	ldr	q2, [x21, #0x50]
8a24: 	stp	q1, q2, [sp, #0x50]
8a28: 	ldr	q1, [sp, #0x80]
8a2c: 	ldp	q2, q3, [x21, #0x10]
8a30: 	stp	q1, q2, [sp, #0x10]
8a34: 	ldr	x8, [sp, #0xe0]
8a38: 	str	x8, [sp, #0x70]
8a3c: 	stp	q3, q0, [sp, #0x30]
8a40: 	add	x8, sp, #0x10
8a44: 	ldur	w10, [x21, #0x69]
8a48: 	stur	w10, [sp, #0x79]
8a4c: 	ldr	w10, [sp, #0xec]
8a50: 	str	w10, [sp, #0x7c]
8a54: 	strb	w9, [sp, #0x78]
8a58: 	tbz	w9, #0x0, 8a98
8a5c: 	ldp	q0, q1, [sp, #0x50]
8a60: 	ldp	q3, q2, [sp, #0x30]
8a64: 	stp	q2, q0, [x21, #0x30]
8a68: 	str	q1, [x21, #0x50]
8a6c: 	ldp	q0, q1, [sp, #0x10]
8a70: 	str	q0, [sp, #0x80]
8a74: 	ldr	x9, [sp, #0x70]
8a78: 	str	x9, [sp, #0xe0]
8a7c: 	stp	q1, q3, [x21, #0x10]
8a80: 	ldur	w9, [x8, #0x69]
8a84: 	str	w9, [sp, #0x8]
8a88: 	ldur	w9, [x8, #0x6c]
8a8c: 	mov	w8, #0x1 
8a90: 	stur	w9, [sp, #0xb]
