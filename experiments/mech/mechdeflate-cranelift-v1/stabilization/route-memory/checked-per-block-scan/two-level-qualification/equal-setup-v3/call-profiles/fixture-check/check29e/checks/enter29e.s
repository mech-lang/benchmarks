
workercheck29e/paired:	file format mach-o arm64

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
82cc: 	mov	x21, x1
82d0: 	sub	x8, x0, #0x1
82d4: 	sub	x9, x7, #0x1
82d8: 	sub	x10, x1, #0x1
82dc: 	sub	x11, x4, #0x1
82e0: 	orr	x8, x10, x8
82e4: 	orr	x9, x11, x9
82e8: 	orr	x8, x8, x9
82ec: 	orr	x9, x3, x6
82f0: 	orr	x8, x8, x9
82f4: 	tbnz	x8, #0x3f, 8450
82f8: 	mov	x1, #0x0 
82fc: 	add	x8, x19, #0x7f
8300: 	add	x10, x0, #0xd7
8304: 	add	x9, x3, #0xd7
8308: 	sub	x11, x8, x21
830c: 	sub	x12, x10, x21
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
8340: 	b.ne	857c
8344: 	cbz	w9, 857c
8348: 	sub	x8, x8, x0
834c: 	cmp	x8, #0x157
8350: 	b.lo	857c
8354: 	cmp	x5, x6
8358: 	b.hi	857c
835c: 	cmp	x2, x3
8360: 	b.hi	857c
8364: 	and	x8, x0, #0x7
8368: 	and	x9, x19, #0xf
836c: 	mov	x20, x1
8370: 	orr	x8, x9, x8
8374: 	cbnz	x8, 8580
8378: 	ldr	x27, [x19]
837c: 	mov	x8, #-0xff00ff00ff00ff1 
8380: 	movk	x8, #0xf010
8384: 	add	x8, x27, x8
8388: 	cmp	x8, #0x3
838c: 	b.hs	83cc
8390: 	ldr	x8, [x0, #0xa0]
8394: 	cbz	x8, 83cc
8398: 	cmp	x21, #0x0
839c: 	csinc	x9, x21, xzr, ne
83a0: 	cmp	x4, #0x0
83a4: 	csinc	x10, x4, xzr, ne
83a8: 	ldr	x8, [x0, #0xb0]
83ac: 	cmp	x8, #0x0
83b0: 	csel	x21, x2, x5, eq
83b4: 	csel	x22, x9, x10, eq
83b8: 	csel	x26, x3, x6, eq
83bc: 	csel	x24, x10, x9, eq
83c0: 	csel	x23, x5, x2, eq
83c4: 	cmp	x26, #0x40
83c8: 	b.ls	83d8
83cc: 	mov	x1, #0x0 
83d0: 	mov	x20, #0x0 
83d4: 	b	8580
83d8: 	mov	x1, #0x0 
83dc: 	cmp	x8, #0x0
83e0: 	csel	x8, x6, x3, eq
83e4: 	mov	x20, #0x0 
83e8: 	subs	x25, x26, x21
83ec: 	b.lo	8580
83f0: 	cmp	x23, #0x40
83f4: 	b.hi	8580
83f8: 	cmp	x23, x8
83fc: 	b.hi	8580
8400: 	ldr	x10, [x0, #0xa8]
8404: 	ldp	x20, x28, [x0, #0xb8]
8408: 	adrp	x8, 0x101811000
840c: 	add	x8, x8, #0x4b0
8410: 	ldr	x8, [x8]
8414: 	cbz	x8, 84d0
8418: 	stp	x10, x0, [sp, #0x10]
841c: 	adrp	x0, 0x1017de000
8420: 	add	x0, x0, #0x9c8
8424: 	ldr	x8, [x0]
8428: 	blr	x8
842c: 	ldrb	w8, [x0, #0x48]
8430: 	cmp	w8, #0x1
8434: 	b.eq	84b4
8438: 	cmp	w8, #0x2
843c: 	b.ne	8498
8440: 	adrp	x0, 0x101760000
8444: 	add	x0, x0, #0x8a8
8448: 	bl	0x10124434c
844c: 	b	8734
8450: 	mov	x20, x0
8454: 	mov	x1, x21
8458: 	mov	x22, x2
845c: 	mov	x23, x3
8460: 	mov	x24, x4
8464: 	mov	x25, x5
8468: 	mov	x26, x6
846c: 	mov	x7, x19
8470: 	bl	0x101226148
8474: 	mov	x4, x24
8478: 	mov	x2, x22
847c: 	mov	x5, x25
8480: 	mov	x3, x23
8484: 	mov	x6, x26
8488: 	mov	x8, x0
848c: 	mov	x0, x20
8490: 	tbnz	w8, #0x0, 8378
8494: 	b	83cc
8498: 	adrp	x1, 8000
849c: 	add	x1, x1, #0x8d8
84a0: 	str	x0, [sp, #0x8]
84a4: 	bl	0x1010fedb8
84a8: 	mov	w8, #0x1 
84ac: 	ldr	x0, [sp, #0x8]
84b0: 	strb	w8, [x0, #0x48]
84b4: 	ldr	x8, [x0, #0x20]
84b8: 	mov	x9, #0x7fffffffffffffff 
84bc: 	cmp	x8, x9
84c0: 	b.hs	8728
84c4: 	ldr	x8, [x0, #0x28]
84c8: 	ldp	x10, x0, [sp, #0x10]
84cc: 	cbnz	x8, 83cc
84d0: 	mov	x1, #0x0 
84d4: 	adrp	x8, 0x1017dc000
84d8: 	add	x8, x8, #0x110
84dc: 	ldr	x8, [x8]
84e0: 	cmp	x28, x20
84e4: 	b.lo	857c
84e8: 	mov	x20, x1
84ec: 	cmn	x8, #0x1
84f0: 	b.eq	8580
84f4: 	ldr	x8, [x0, #0xa0]
84f8: 	add	x8, x8, #0x47
84fc: 	mov	w9, #0x1 
8500: 	swpab	w9, w8, [x8]
8504: 	cbnz	w8, 83cc
8508: 	ldr	x20, [x0, #0xa0]
850c: 	mov	x0, x23
8510: 	mov	x1, x21
8514: 	mov	x2, x25
8518: 	blr	x10
851c: 	and	x28, x1, #0xfffffffffffffeff
8520: 	tst	x1, #0x100
8524: 	csinc	x24, x24, xzr, ne
8528: 	sub	x8, x28, #0x9
852c: 	cmn	x8, #0x8
8530: 	b.lo	85a4
8534: 	lsl	x8, x1, #55
8538: 	and	x23, x23, x8, asr #63
853c: 	add	x8, x23, x28
8540: 	cmp	x8, x25
8544: 	b.hi	85a4
8548: 	cmp	x21, #0xf
854c: 	b.hi	85b0
8550: 	subs	x8, x21, #0x4
8554: 	b.hs	85ec
8558: 	cmp	x21, #0x2
855c: 	b.lo	8568
8560: 	ldrh	w8, [x22]
8564: 	strh	w8, [x20]
8568: 	tbz	w21, #0x0, 861c
856c: 	sub	x8, x21, #0x1
8570: 	ldrb	w9, [x22, x8]
8574: 	strb	w9, [x20, x8]
8578: 	b	861c
857c: 	mov	x20, x1
8580: 	mov	x0, x20
8584: 	ldp	x29, x30, [sp, #0x70]
8588: 	ldp	x20, x19, [sp, #0x60]
858c: 	ldp	x22, x21, [sp, #0x50]
8590: 	ldp	x24, x23, [sp, #0x40]
8594: 	ldp	x26, x25, [sp, #0x30]
8598: 	ldp	x28, x27, [sp, #0x20]
859c: 	add	sp, sp, #0x80
85a0: 	ret
85a4: 	mov	x0, x20
85a8: 	bl	7584
85ac: 	b	83cc
85b0: 	mov	x25, x0
85b4: 	mov	x0, x20
85b8: 	mov	x1, x22
85bc: 	mov	x2, x21
85c0: 	bl	0x101248638
85c4: 	mov	x0, x25
85c8: 	cmp	x21, #0x40
85cc: 	b.lo	861c
85d0: 	adrp	x3, 0x101760000
85d4: 	add	x3, x3, #0x808
85d8: 	mov	w0, #0x40 
85dc: 	mov	w1, #0x48 
85e0: 	mov	w2, #0x47 
85e4: 	bl	0x101245a68
85e8: 	b	8734
85ec: 	cmp	x21, #0x7
85f0: 	b.ls	860c
85f4: 	sub	x8, x21, #0x8
85f8: 	ldr	x9, [x22]
85fc: 	str	x9, [x20]
8600: 	ldr	x9, [x22, x8]
8604: 	str	x9, [x20, x8]
8608: 	b	861c
860c: 	ldr	w9, [x22]
8610: 	str	w9, [x20]
8614: 	ldr	w9, [x22, x8]
8618: 	str	w9, [x20, x8]
861c: 	str	x0, [x20, x21]
8620: 	add	x21, x28, x21
8624: 	add	x8, x20, x21
8628: 	cmp	x23, #0x10
862c: 	b.hs	8654
8630: 	subs	x9, x23, #0x4
8634: 	b.hs	8698
8638: 	cmp	x23, #0x2
863c: 	b.hs	86e0
8640: 	tbnz	w23, #0x0, 86ec
8644: 	mov	x8, #0xff00ff00ff00ff0 
8648: 	cmp	x27, x8
864c: 	b.ne	8670
8650: 	b	86d4
8654: 	add	x0, x20, x21
8658: 	mov	x1, x24
865c: 	mov	x2, x23
8660: 	bl	0x101248638
8664: 	mov	x8, #0xff00ff00ff00ff0 
8668: 	cmp	x27, x8
866c: 	b.eq	86d4
8670: 	ldr	x9, [x19]
8674: 	cmp	x9, x8
8678: 	b.eq	86cc
867c: 	mov	x8, #0xff00ff00ff00ff0 
8680: 	movk	x8, #0xff1
8684: 	cmp	x9, x8
8688: 	b.ne	86c4
868c: 	ldr	x0, [x19, #0x8]
8690: 	bl	7584
8694: 	b	86cc
8698: 	cmp	x23, #0x7
869c: 	b.ls	8708
86a0: 	sub	x9, x23, #0x8
86a4: 	ldr	x10, [x24]
86a8: 	str	x10, [x8]
86ac: 	ldr	x10, [x24, x9]
86b0: 	str	x10, [x8, x9]
86b4: 	mov	x8, #0xff00ff00ff00ff0 
86b8: 	cmp	x27, x8
86bc: 	b.ne	8670
86c0: 	b	86d4
86c4: 	add	x0, x19, #0x20
86c8: 	bl	73e4
86cc: 	mov	x8, #0xff00ff00ff00ff0 
86d0: 	str	x8, [x19]
86d4: 	add	x8, x21, x26, lsl #32
86d8: 	add	x1, x8, x23
86dc: 	b	8580
86e0: 	ldrh	w9, [x24]
86e4: 	strh	w9, [x8]
86e8: 	tbz	w23, #0x0, 8644
86ec: 	sub	x9, x23, #0x1
86f0: 	ldrb	w10, [x24, x9]
86f4: 	strb	w10, [x8, x9]
86f8: 	mov	x8, #0xff00ff00ff00ff0 
86fc: 	cmp	x27, x8
8700: 	b.ne	8670
8704: 	b	86d4
8708: 	ldr	w10, [x24]
870c: 	str	w10, [x8]
8710: 	ldr	w10, [x24, x9]
8714: 	str	w10, [x8, x9]
8718: 	mov	x8, #0xff00ff00ff00ff0 
871c: 	cmp	x27, x8
8720: 	b.ne	8670
8724: 	b	86d4
8728: 	adrp	x0, 0x101760000
872c: 	add	x0, x0, #0x8d8
8730: 	bl	0x101245560
8734: 	brk	#0x1
8738: 	mov	x8, #0xff00ff00ff00ff0 
873c: 	str	x8, [x19]
8740: 	mov	x0, x20
8744: 	bl	7580
8748: 	b	8760
874c: 	bl	0x1012456f4
8750: 	mov	x0, x20
8754: 	bl	7584
8758: 	b	8760
875c: 	bl	0x1012456f4
8760: 	bl	0x101245830

0000000100008764
8764: 	stp	x29, x30, [sp, #-0x10]!
8768: 	mov	x29, sp
876c: 	ldr	x8, [x0]
8770: 	mov	x0, #0x0 
8774: 	blr	x8
8778: 	cbz	x0, 87ac
877c: 	ldr	x8, [x0, #0x20]
8780: 	mov	x9, #0x7fffffffffffffff 
8784: 	cmp	x8, x9
8788: 	b.hs	87a0
878c: 	ldr	x8, [x0, #0x28]
8790: 	cmp	x8, #0x0
8794: 	cset	w0, ne
8798: 	ldp	x29, x30, [sp], #0x10
879c: 	ret
87a0: 	adrp	x0, 0x101760000
87a4: 	add	x0, x0, #0x8d8
87a8: 	bl	0x101245560
87ac: 	adrp	x0, 0x101760000
87b0: 	add	x0, x0, #0x8a8
87b4: 	bl	0x10124434c

00000001000087b8
87b8: 	stp	x22, x21, [sp, #-0x30]!
87bc: 	stp	x20, x19, [sp, #0x10]
87c0: 	stp	x29, x30, [sp, #0x20]
87c4: 	add	x29, sp, #0x20
87c8: 	cbz	x0, 87e4
87cc: 	mov	x19, x0
87d0: 	and	x8, x0, #0x3
87d4: 	sub	x9, x8, #0x2
87d8: 	cmp	x9, #0x2
87dc: 	ccmp	x8, #0x0, #0x4, hs
87e0: 	b.ne	87f4
87e4: 	ldp	x29, x30, [sp, #0x20]
87e8: 	ldp	x20, x19, [sp, #0x10]
87ec: 	ldp	x22, x21, [sp], #0x30
87f0: 	ret
87f4: 	ldr	x20, [x19, #-0x1]!
87f8: 	ldr	x21, [x19, #0x8]
87fc: 	ldr	x8, [x21]
8800: 	cbz	x8, 880c
8804: 	mov	x0, x20
8808: 	blr	x8
880c: 	ldr	x8, [x21, #0x8]
8810: 	cbz	x8, 881c
8814: 	mov	x0, x20
8818: 	bl	0x101245ddc
881c: 	mov	x0, x19
8820: 	ldp	x29, x30, [sp, #0x20]
8824: 	ldp	x20, x19, [sp, #0x10]
8828: 	ldp	x22, x21, [sp], #0x30
882c: 	b	0x101245ddc
8830: 	mov	x8, x21
8834: 	mov	x21, x0
8838: 	ldr	x8, [x8, #0x8]
883c: 	cbz	x8, 8848
8840: 	mov	x0, x20
8844: 	bl	0x101245ddc
8848: 	mov	x0, x19
884c: 	bl	0x101245ddc
8850: 	mov	x0, x21
8854: 	bl	0x10124814c

0000000100008858
8858: 	stp	x20, x19, [sp, #-0x20]!
885c: 	stp	x29, x30, [sp, #0x10]
8860: 	add	x29, sp, #0x10
8864: 	ldr	x19, [x0]
8868: 	str	xzr, [x0]
886c: 	cbz	x19, 8888
8870: 	mov	x0, x19
8874: 	bl	0x101106b2c
8878: 	mov	x0, x19
887c: 	ldp	x29, x30, [sp, #0x10]
8880: 	ldp	x20, x19, [sp], #0x20
8884: 	b	0x101245ddc
8888: 	ldp	x29, x30, [sp, #0x10]
888c: 	ldp	x20, x19, [sp], #0x20
8890: 	ret
8894: 	mov	x20, x0
8898: 	mov	x0, x19
889c: 	bl	0x101245ddc
88a0: 	mov	x0, x20
88a4: 	bl	0x10124814c

00000001000088a8
88a8: 	mov	x8, x1
88ac: 	cmp	x1, x3
88b0: 	b.ne	88c0
88b4: 	mov	x1, x2
88b8: 	mov	x2, x8
88bc: 	b	0x101248638
88c0: 	stp	x29, x30, [sp, #-0x10]!
88c4: 	mov	x29, sp
88c8: 	mov	x0, x8
88cc: 	mov	x1, x3
88d0: 	mov	x2, x4
88d4: 	bl	0x101245da4

00000001000088d8
88d8: 	stp	x20, x19, [sp, #-0x20]!
88dc: 	stp	x29, x30, [sp, #0x10]
88e0: 	add	x29, sp, #0x10
88e4: 	mov	x19, x0
88e8: 	ldr	x8, [x0, #0x28]!
88ec: 	mov	w9, #0x2 
88f0: 	strb	w9, [x0, #0x20]
88f4: 	cbz	x8, 890c
88f8: 	ldr	x9, [x8]
88fc: 	subs	x9, x9, #0x1
8900: 	str	x9, [x8]
8904: 	b.ne	890c
8908: 	bl	0x100be907c
890c: 	ldr	x8, [x19, #0x8]!
8910: 	cbz	x8, 892c
8914: 	ldr	x9, [x8]
8918: 	subs	x9, x9, #0x1
891c: 	str	x9, [x8]
8920: 	b.ne	892c
8924: 	mov	x0, x19
8928: 	bl	0x100be907c
892c: 	ldp	x29, x30, [sp, #0x10]
8930: 	ldp	x20, x19, [sp], #0x20
8934: 	ret
8938: 	b	895c
893c: 	ldr	x8, [x19, #0x8]!
8940: 	cbz	x8, 895c
8944: 	ldr	x9, [x8]
8948: 	subs	x9, x9, #0x1
894c: 	str	x9, [x8]
8950: 	b.ne	895c
8954: 	mov	x0, x19
8958: 	bl	0x100be907c
895c: 	bl	0x1012262b0
8960: 	brk	#0x1
8964: 	bl	0x1012456f4
8968: 	bl	0x1012456f4

000000010000896c
896c: 	sub	sp, sp, #0x120
8970: 	stp	x22, x21, [sp, #0xf0]
8974: 	stp	x20, x19, [sp, #0x100]
8978: 	stp	x29, x30, [sp, #0x110]
897c: 	add	x29, sp, #0x110
8980: 	ldr	x8, [x0]
8984: 	ldp	x0, x20, [x8]
8988: 	str	xzr, [x8]
898c: 	cbz	x0, 8a94
8990: 	add	x21, sp, #0x80
8994: 	add	x8, sp, #0x80
8998: 	bl	0x100416cf8
899c: 	ldrb	w9, [sp, #0xe8]
89a0: 	cmp	w9, #0x2
89a4: 	b.eq	8a44
89a8: 	ldp	q0, q1, [x21, #0x30]
89ac: 	ldr	q2, [x21, #0x50]
89b0: 	stp	q1, q2, [sp, #0x50]
89b4: 	ldr	q1, [sp, #0x80]
89b8: 	ldp	q2, q3, [x21, #0x10]
89bc: 	stp	q1, q2, [sp, #0x10]
89c0: 	ldr	x8, [sp, #0xe0]
89c4: 	str	x8, [sp, #0x70]
89c8: 	stp	q3, q0, [sp, #0x30]
89cc: 	add	x8, sp, #0x10
89d0: 	ldur	w10, [x21, #0x69]
89d4: 	stur	w10, [sp, #0x79]
89d8: 	ldr	w10, [sp, #0xec]
89dc: 	str	w10, [sp, #0x7c]
89e0: 	strb	w9, [sp, #0x78]
89e4: 	tbz	w9, #0x0, 8a24
89e8: 	ldp	q0, q1, [sp, #0x50]
89ec: 	ldp	q3, q2, [sp, #0x30]
89f0: 	stp	q2, q0, [x21, #0x30]
89f4: 	str	q1, [x21, #0x50]
89f8: 	ldp	q0, q1, [sp, #0x10]
89fc: 	str	q0, [sp, #0x80]
8a00: 	ldr	x9, [sp, #0x70]
8a04: 	str	x9, [sp, #0xe0]
8a08: 	stp	q1, q3, [x21, #0x10]
8a0c: 	ldur	w9, [x8, #0x69]
8a10: 	str	w9, [sp, #0x8]
8a14: 	ldur	w9, [x8, #0x6c]
8a18: 	mov	w8, #0x1 
8a1c: 	stur	w9, [sp, #0xb]
8a20: 	b	8a48
8a24: 	add	x0, x8, #0x38
8a28: 	bl	0x10110db44
8a2c: 	ldr	x19, [sp, #0x48]
8a30: 	cbz	x19, 8a44
8a34: 	mov	x0, x19
8a38: 	bl	0x101106b2c
8a3c: 	mov	x0, x19
8a40: 	bl	0x101245ddc
8a44: 	mov	w8, #0x2 
8a48: 	ldp	q0, q1, [x21, #0x30]
8a4c: 	ldr	q2, [x21, #0x50]
8a50: 	stp	q1, q2, [x20, #0x40]
8a54: 	ldr	q1, [sp, #0x80]
8a58: 	ldp	q2, q3, [x21, #0x10]
8a5c: 	stp	q1, q2, [x20]
8a60: 	ldr	x9, [sp, #0xe0]
8a64: 	str	x9, [x20, #0x60]
8a68: 	stp	q3, q0, [x20, #0x20]
8a6c: 	strb	w8, [x20, #0x68]
8a70: 	ldr	w8, [sp, #0x8]
8a74: 	ldur	w9, [sp, #0xb]
8a78: 	str	w9, [x20, #0x6c]
8a7c: 	stur	w8, [x20, #0x69]
8a80: 	ldp	x29, x30, [sp, #0x110]
8a84: 	ldp	x20, x19, [sp, #0x100]
8a88: 	ldp	x22, x21, [sp, #0xf0]
8a8c: 	add	sp, sp, #0x120
8a90: 	ret
8a94: 	adrp	x0, 0x101760000
8a98: 	add	x0, x0, #0x8c0
8a9c: 	bl	0x101245634
8aa0: 	mov	x8, x19
8aa4: 	mov	x19, x0
