
workercheck29/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

00000001000082e8
82e8: 	sub	sp, sp, #0xa0
82ec: 	stp	x28, x27, [sp, #0x40]
82f0: 	stp	x26, x25, [sp, #0x50]
82f4: 	stp	x24, x23, [sp, #0x60]
82f8: 	stp	x22, x21, [sp, #0x70]
82fc: 	stp	x20, x19, [sp, #0x80]
8300: 	stp	x29, x30, [sp, #0x90]
8304: 	add	x29, sp, #0x90
8308: 	mov	x19, x7
830c: 	mov	x20, x1
8310: 	sub	x8, x0, #0x1
8314: 	sub	x9, x7, #0x1
8318: 	sub	x10, x1, #0x1
831c: 	sub	x11, x4, #0x1
8320: 	orr	x8, x10, x8
8324: 	orr	x9, x11, x9
8328: 	orr	x8, x8, x9
832c: 	orr	x9, x3, x6
8330: 	orr	x8, x8, x9
8334: 	tbnz	x8, #0x3f, 8498
8338: 	mov	x1, #0x0 
833c: 	add	x8, x19, #0x7f
8340: 	add	x10, x0, #0xd7
8344: 	add	x9, x3, #0xd7
8348: 	sub	x11, x8, x20
834c: 	sub	x12, x10, x20
8350: 	cmp	x12, x9
8354: 	add	x9, x3, #0x7f
8358: 	ccmp	x11, x9, #0x0, hs
835c: 	ccmp	x3, #0x0, #0x4, lo
8360: 	cset	w9, eq
8364: 	sub	x10, x10, x4
8368: 	add	x11, x6, #0x7f
836c: 	sub	x12, x8, x4
8370: 	cmp	x12, x11
8374: 	add	x11, x6, #0xd7
8378: 	ccmp	x10, x11, #0x0, hs
837c: 	ccmp	x6, #0x0, #0x4, lo
8380: 	b.ne	85f8
8384: 	cbz	w9, 85f8
8388: 	sub	x8, x8, x0
838c: 	cmp	x8, #0x157
8390: 	b.lo	85f8
8394: 	cmp	x5, x6
8398: 	b.hi	85f8
839c: 	cmp	x2, x3
83a0: 	b.hi	85f8
83a4: 	and	x9, x0, #0x7
83a8: 	and	x10, x19, #0xf
83ac: 	mov	x8, x1
83b0: 	orr	x9, x10, x9
83b4: 	cbnz	x9, 85fc
83b8: 	ldr	x26, [x19]
83bc: 	mov	x8, #-0xff00ff00ff00ff1 
83c0: 	movk	x8, #0xf010
83c4: 	add	x8, x26, x8
83c8: 	cmp	x8, #0x3
83cc: 	b.hs	840c
83d0: 	ldr	x8, [x0, #0xa0]
83d4: 	cbz	x8, 8418
83d8: 	cmp	x20, #0x0
83dc: 	csinc	x9, x20, xzr, ne
83e0: 	cmp	x4, #0x0
83e4: 	csinc	x10, x4, xzr, ne
83e8: 	ldr	x8, [x0, #0xb0]
83ec: 	cmp	x8, #0x0
83f0: 	csel	x20, x2, x5, eq
83f4: 	csel	x21, x9, x10, eq
83f8: 	csel	x25, x3, x6, eq
83fc: 	csel	x22, x10, x9, eq
8400: 	csel	x23, x5, x2, eq
8404: 	cmp	x25, #0x40
8408: 	b.ls	8420
840c: 	mov	x1, #0x0 
8410: 	mov	x8, #0x0 
8414: 	b	85fc
8418: 	mov	x1, #0x0 
841c: 	b	85fc
8420: 	mov	x1, #0x0 
8424: 	cmp	x8, #0x0
8428: 	csel	x9, x6, x3, eq
842c: 	mov	x8, #0x0 
8430: 	subs	x24, x25, x20
8434: 	b.lo	85fc
8438: 	cmp	x23, #0x40
843c: 	b.hi	85fc
8440: 	cmp	x23, x9
8444: 	b.hi	85fc
8448: 	ldr	x10, [x0, #0xa8]
844c: 	ldp	x28, x27, [x0, #0xb8]
8450: 	adrp	x8, 0x101819000
8454: 	add	x8, x8, #0x4b0
8458: 	ldr	x8, [x8]
845c: 	cbz	x8, 8518
8460: 	stp	x10, x0, [sp, #0x10]
8464: 	adrp	x0, 0x1017e6000
8468: 	add	x0, x0, #0x9c8
846c: 	ldr	x8, [x0]
8470: 	blr	x8
8474: 	ldrb	w8, [x0, #0x48]
8478: 	cmp	w8, #0x1
847c: 	b.eq	84fc
8480: 	cmp	w8, #0x2
8484: 	b.ne	84e0
8488: 	adrp	x0, 0x101768000
848c: 	add	x0, x0, #0x8a8
8490: 	bl	0x101249e7c
8494: 	b	8858
8498: 	mov	x21, x0
849c: 	mov	x1, x20
84a0: 	mov	x22, x2
84a4: 	mov	x23, x3
84a8: 	mov	x24, x4
84ac: 	mov	x25, x5
84b0: 	mov	x26, x6
84b4: 	mov	x7, x19
84b8: 	bl	0x10122b9c8
84bc: 	mov	x4, x24
84c0: 	mov	x2, x22
84c4: 	mov	x5, x25
84c8: 	mov	x3, x23
84cc: 	mov	x6, x26
84d0: 	mov	x8, x0
84d4: 	mov	x0, x21
84d8: 	tbnz	w8, #0x0, 83b8
84dc: 	b	840c
84e0: 	adrp	x1, 8000
84e4: 	add	x1, x1, #0x9f8
84e8: 	str	x0, [sp, #0x8]
84ec: 	bl	0x10110460c
84f0: 	mov	w8, #0x1 
84f4: 	ldr	x0, [sp, #0x8]
84f8: 	strb	w8, [x0, #0x48]
84fc: 	ldr	x8, [x0, #0x20]
8500: 	mov	x9, #0x7fffffffffffffff 
8504: 	cmp	x8, x9
8508: 	b.hs	884c
850c: 	ldr	x8, [x0, #0x28]
8510: 	ldp	x10, x0, [sp, #0x10]
8514: 	cbnz	x8, 840c
8518: 	mov	x1, #0x0 
851c: 	adrp	x8, 0x1017e4000
8520: 	add	x8, x8, #0x100
8524: 	ldr	x9, [x8]
8528: 	mov	x8, #0x0 
852c: 	cmp	x27, x28
8530: 	b.lo	85fc
8534: 	cmn	x9, #0x1
8538: 	b.eq	85fc
853c: 	mov	x28, x0
8540: 	mov	x0, x23
8544: 	mov	x1, x20
8548: 	mov	x2, x24
854c: 	blr	x10
8550: 	mov	x8, x1
8554: 	mov	x1, #0x0 
8558: 	and	x27, x8, #0xfffffffffffffeff
855c: 	tst	x8, #0x100
8560: 	csinc	x22, x22, xzr, ne
8564: 	sub	x9, x27, #0x9
8568: 	cmn	x9, #0x8
856c: 	b.lo	85f8
8570: 	lsl	x8, x8, #55
8574: 	and	x23, x23, x8, asr #63
8578: 	add	x8, x23, x27
857c: 	cmp	x8, x24
8580: 	mov	x8, x1
8584: 	b.hi	85fc
8588: 	ldr	x24, [x28, #0xa0]
858c: 	add	x8, x24, #0x50
8590: 	mov	w9, #0x1 
8594: 	swpab	w9, w8, [x8]
8598: 	cbnz	w8, 840c
859c: 	mov	w8, #0x1 
85a0: 	ldadd	x8, x8, [x24]
85a4: 	tbnz	x8, #0x3f, 8858
85a8: 	mov	x28, x0
85ac: 	add	x12, x27, x20
85b0: 	add	x13, x24, #0x10
85b4: 	cmp	x20, #0x10
85b8: 	b.hs	8620
85bc: 	subs	x9, x20, #0x4
85c0: 	b.hs	8668
85c4: 	cmp	x20, #0x2
85c8: 	b.hs	87ac
85cc: 	tbnz	w20, #0x0, 87b8
85d0: 	add	x21, x23, x12
85d4: 	add	x9, x13, x20
85d8: 	cmp	x27, #0x3
85dc: 	b.ls	8648
85e0: 	sub	x10, x27, #0x4
85e4: 	str	w28, [x9]
85e8: 	ubfiz	x11, x10, #3, #3
85ec: 	lsr	x8, x28, x11
85f0: 	str	w8, [x9, x10]
85f4: 	b	869c
85f8: 	mov	x8, x1
85fc: 	mov	x0, x8
8600: 	ldp	x29, x30, [sp, #0x90]
8604: 	ldp	x20, x19, [sp, #0x80]
8608: 	ldp	x22, x21, [sp, #0x70]
860c: 	ldp	x24, x23, [sp, #0x60]
8610: 	ldp	x26, x25, [sp, #0x50]
8614: 	ldp	x28, x27, [sp, #0x40]
8618: 	add	sp, sp, #0xa0
861c: 	ret
8620: 	add	x0, x24, #0x10
8624: 	mov	x1, x21
8628: 	mov	x2, x20
862c: 	bl	0x10124e168
8630: 	add	x13, x24, #0x10
8634: 	add	x12, x27, x20
8638: 	add	x21, x23, x12
863c: 	add	x9, x13, x20
8640: 	cmp	x27, #0x3
8644: 	b.hi	85e0
8648: 	cmp	x27, #0x1
864c: 	b.ls	8698
8650: 	sub	x10, x27, #0x2
8654: 	strh	w28, [x9]
8658: 	lsl	x11, x10, #3
865c: 	lsr	x8, x28, x11
8660: 	strh	w8, [x9, x10]
8664: 	b	869c
8668: 	cmp	x20, #0x7
866c: 	b.ls	87d8
8670: 	sub	x9, x20, #0x8
8674: 	ldr	x10, [x21]
8678: 	str	x10, [x13]
867c: 	ldr	x10, [x21, x9]
8680: 	str	x10, [x13, x9]
8684: 	add	x21, x23, x12
8688: 	add	x9, x13, x20
868c: 	cmp	x27, #0x3
8690: 	b.hi	85e0
8694: 	b	8648
8698: 	strb	w28, [x9]
869c: 	add	x0, x13, x12
86a0: 	cmp	x23, #0x10
86a4: 	b.hs	8724
86a8: 	subs	x8, x23, #0x4
86ac: 	b.hs	875c
86b0: 	cmp	x23, #0x2
86b4: 	b.hs	87fc
86b8: 	tbnz	w23, #0x0, 8808
86bc: 	stp	x21, x25, [sp, #0x28]
86c0: 	str	x24, [sp, #0x20]
86c4: 	cmp	x21, #0x41
86c8: 	b.hs	8740
86cc: 	mov	x8, #0xff00ff00ff00ff0 
86d0: 	cmp	x26, x8
86d4: 	b.eq	87a0
86d8: 	ldr	x9, [x19]
86dc: 	cmp	x9, x8
86e0: 	b.eq	8794
86e4: 	mov	x8, #0xff00ff00ff00ff0 
86e8: 	movk	x8, #0xff1
86ec: 	cmp	x9, x8
86f0: 	b.ne	878c
86f4: 	ldr	x8, [x19, #0x8]
86f8: 	sub	x9, x8, #0x10
86fc: 	str	x9, [sp, #0x38]
8700: 	stlurb	wzr, [x8, #0x40]
8704: 	mov	x8, #-0x1 
8708: 	ldaddl	x8, x8, [x9]
870c: 	cmp	x8, #0x1
8710: 	b.ne	8794
8714: 	dmb	ishld
8718: 	add	x0, sp, #0x38
871c: 	bl	0x1002ddcac
8720: 	b	8794
8724: 	mov	x1, x22
8728: 	mov	x2, x23
872c: 	bl	0x10124e168
8730: 	stp	x21, x25, [sp, #0x28]
8734: 	str	x24, [sp, #0x20]
8738: 	cmp	x21, #0x41
873c: 	b.lo	86cc
8740: 	adrp	x3, 0x101768000
8744: 	add	x3, x3, #0x850
8748: 	mov	x0, #0x0 
874c: 	mov	x1, x21
8750: 	mov	w2, #0x40 
8754: 	bl	0x10124b598
8758: 	b	8858
875c: 	cmp	x23, #0x7
8760: 	b.ls	8828
8764: 	sub	x8, x23, #0x8
8768: 	ldr	x9, [x22]
876c: 	str	x9, [x0]
8770: 	ldr	x9, [x22, x8]
8774: 	str	x9, [x0, x8]
8778: 	stp	x21, x25, [sp, #0x28]
877c: 	str	x24, [sp, #0x20]
8780: 	cmp	x21, #0x41
8784: 	b.lo	86cc
8788: 	b	8740
878c: 	add	x0, x19, #0x20
8790: 	bl	7414
8794: 	mov	x8, #0xff00ff00ff00ff0 
8798: 	str	x8, [x19]
879c: 	ldr	x24, [sp, #0x20]
87a0: 	orr	x1, x21, x25, lsl #32
87a4: 	add	x8, x24, #0x10
87a8: 	b	85fc
87ac: 	ldrh	w9, [x21]
87b0: 	strh	w9, [x13]
87b4: 	tbz	w20, #0x0, 85d0
87b8: 	sub	x9, x20, #0x1
87bc: 	ldrb	w10, [x21, x9]
87c0: 	strb	w10, [x13, x9]
87c4: 	add	x21, x23, x12
87c8: 	add	x9, x13, x20
87cc: 	cmp	x27, #0x3
87d0: 	b.hi	85e0
87d4: 	b	8648
87d8: 	ldr	w10, [x21]
87dc: 	str	w10, [x13]
87e0: 	ldr	w10, [x21, x9]
87e4: 	str	w10, [x13, x9]
87e8: 	add	x21, x23, x12
87ec: 	add	x9, x13, x20
87f0: 	cmp	x27, #0x3
87f4: 	b.hi	85e0
87f8: 	b	8648
87fc: 	ldrh	w8, [x22]
8800: 	strh	w8, [x0]
8804: 	tbz	w23, #0x0, 86bc
8808: 	sub	x8, x23, #0x1
880c: 	ldrb	w9, [x22, x8]
8810: 	strb	w9, [x0, x8]
8814: 	stp	x21, x25, [sp, #0x28]
8818: 	str	x24, [sp, #0x20]
881c: 	cmp	x21, #0x41
8820: 	b.lo	86cc
8824: 	b	8740
8828: 	ldr	w9, [x22]
882c: 	str	w9, [x0]
8830: 	ldr	w9, [x22, x8]
8834: 	str	w9, [x0, x8]
8838: 	stp	x21, x25, [sp, #0x28]
883c: 	str	x24, [sp, #0x20]
8840: 	cmp	x21, #0x41
8844: 	b.lo	86cc
8848: 	b	8740
884c: 	adrp	x0, 0x101768000
8850: 	add	x0, x0, #0x8d8
8854: 	bl	0x10124b090
8858: 	brk	#0x1
885c: 	mov	x8, #0xff00ff00ff00ff0 
8860: 	str	x8, [x19]
8864: 	b	8868
8868: 	add	x0, sp, #0x20
886c: 	bl	75b0
8870: 	bl	0x10124b360
8874: 	bl	0x10124b224
8878: 	bl	0x10124b360

000000010000887c
887c: 	stp	x29, x30, [sp, #-0x10]!
8880: 	mov	x29, sp
8884: 	ldr	x8, [x0]
8888: 	mov	x0, #0x0 
888c: 	blr	x8
8890: 	cbz	x0, 88c4
8894: 	ldr	x8, [x0, #0x20]
8898: 	mov	x9, #0x7fffffffffffffff 
889c: 	cmp	x8, x9
88a0: 	b.hs	88b8
88a4: 	ldr	x8, [x0, #0x28]
88a8: 	cmp	x8, #0x0
88ac: 	cset	w0, ne
88b0: 	ldp	x29, x30, [sp], #0x10
88b4: 	ret
88b8: 	adrp	x0, 0x101768000
88bc: 	add	x0, x0, #0x8d8
88c0: 	bl	0x10124b090
88c4: 	adrp	x0, 0x101768000
88c8: 	add	x0, x0, #0x8a8
88cc: 	bl	0x101249e7c

00000001000088d0
88d0: 	stp	x22, x21, [sp, #-0x30]!
88d4: 	stp	x20, x19, [sp, #0x10]
88d8: 	stp	x29, x30, [sp, #0x20]
88dc: 	add	x29, sp, #0x20
88e0: 	cbz	x0, 88fc
88e4: 	mov	x19, x0
88e8: 	and	x8, x0, #0x3
88ec: 	sub	x9, x8, #0x2
88f0: 	cmp	x9, #0x2
88f4: 	ccmp	x8, #0x0, #0x4, hs
88f8: 	b.ne	890c
88fc: 	ldp	x29, x30, [sp, #0x20]
8900: 	ldp	x20, x19, [sp, #0x10]
8904: 	ldp	x22, x21, [sp], #0x30
8908: 	ret
890c: 	ldr	x20, [x19, #-0x1]!
8910: 	ldr	x21, [x19, #0x8]
8914: 	ldr	x8, [x21]
8918: 	cbz	x8, 8924
891c: 	mov	x0, x20
8920: 	blr	x8
8924: 	ldr	x8, [x21, #0x8]
8928: 	cbz	x8, 8934
892c: 	mov	x0, x20
8930: 	bl	0x10124b90c
8934: 	mov	x0, x19
8938: 	ldp	x29, x30, [sp, #0x20]
893c: 	ldp	x20, x19, [sp, #0x10]
8940: 	ldp	x22, x21, [sp], #0x30
8944: 	b	0x10124b90c
8948: 	mov	x8, x21
894c: 	mov	x21, x0
8950: 	ldr	x8, [x8, #0x8]
8954: 	cbz	x8, 8960
8958: 	mov	x0, x20
895c: 	bl	0x10124b90c
8960: 	mov	x0, x19
8964: 	bl	0x10124b90c
8968: 	mov	x0, x21
896c: 	bl	0x10124dc7c

0000000100008970
8970: 	stp	x20, x19, [sp, #-0x20]!
8974: 	stp	x29, x30, [sp, #0x10]
8978: 	add	x29, sp, #0x10
897c: 	ldr	x19, [x0]
8980: 	str	xzr, [x0]
8984: 	cbz	x19, 89a0
8988: 	mov	x0, x19
898c: 	bl	0x10110c380
8990: 	mov	x0, x19
8994: 	ldp	x29, x30, [sp, #0x10]
8998: 	ldp	x20, x19, [sp], #0x20
899c: 	b	0x10124b90c
89a0: 	ldp	x29, x30, [sp, #0x10]
89a4: 	ldp	x20, x19, [sp], #0x20
89a8: 	ret
89ac: 	mov	x20, x0
89b0: 	mov	x0, x19
89b4: 	bl	0x10124b90c
89b8: 	mov	x0, x20
89bc: 	bl	0x10124dc7c

00000001000089c0
89c0: 	mov	x8, x1
89c4: 	cmp	x1, x3
89c8: 	b.ne	89d8
89cc: 	mov	x1, x2
89d0: 	mov	x2, x8
89d4: 	b	0x10124e168
89d8: 	stp	x29, x30, [sp, #-0x10]!
89dc: 	mov	x29, sp
89e0: 	mov	x0, x8
89e4: 	mov	x1, x3
89e8: 	mov	x2, x4
89ec: 	bl	0x10124b8d4

00000001000089f0
89f0: 	mov	w0, #0x10 
89f4: 	ret

00000001000089f8
89f8: 	stp	x20, x19, [sp, #-0x20]!
89fc: 	stp	x29, x30, [sp, #0x10]
8a00: 	add	x29, sp, #0x10
8a04: 	mov	x19, x0
8a08: 	ldr	x8, [x0, #0x28]!
8a0c: 	mov	w9, #0x2 
8a10: 	strb	w9, [x0, #0x20]
8a14: 	cbz	x8, 8a2c
8a18: 	ldr	x9, [x8]
8a1c: 	subs	x9, x9, #0x1
8a20: 	str	x9, [x8]
8a24: 	b.ne	8a2c
8a28: 	bl	0x100bee8e4
8a2c: 	ldr	x8, [x19, #0x8]!
8a30: 	cbz	x8, 8a4c
8a34: 	ldr	x9, [x8]
8a38: 	subs	x9, x9, #0x1
8a3c: 	str	x9, [x8]
8a40: 	b.ne	8a4c
8a44: 	mov	x0, x19
8a48: 	bl	0x100bee8e4
8a4c: 	ldp	x29, x30, [sp, #0x10]
8a50: 	ldp	x20, x19, [sp], #0x20
8a54: 	ret
8a58: 	b	8a7c
8a5c: 	ldr	x8, [x19, #0x8]!
8a60: 	cbz	x8, 8a7c
8a64: 	ldr	x9, [x8]
8a68: 	subs	x9, x9, #0x1
8a6c: 	str	x9, [x8]
8a70: 	b.ne	8a7c
8a74: 	mov	x0, x19
8a78: 	bl	0x100bee8e4
8a7c: 	bl	0x10122bb30
8a80: 	brk	#0x1
8a84: 	bl	0x10124b224
8a88: 	bl	0x10124b224

0000000100008a8c
8a8c: 	sub	sp, sp, #0x120
8a90: 	stp	x22, x21, [sp, #0xf0]
8a94: 	stp	x20, x19, [sp, #0x100]
8a98: 	stp	x29, x30, [sp, #0x110]
8a9c: 	add	x29, sp, #0x110
8aa0: 	ldr	x8, [x0]
8aa4: 	ldp	x0, x20, [x8]
8aa8: 	str	xzr, [x8]
8aac: 	cbz	x0, 8bb4
8ab0: 	add	x21, sp, #0x80
8ab4: 	add	x8, sp, #0x80
8ab8: 	bl	0x1002b6228
8abc: 	ldrb	w9, [sp, #0xe8]
8ac0: 	cmp	w9, #0x2
8ac4: 	b.eq	8b64
8ac8: 	ldp	q0, q1, [x21, #0x30]
8acc: 	ldr	q2, [x21, #0x50]
8ad0: 	stp	q1, q2, [sp, #0x50]
8ad4: 	ldr	q1, [sp, #0x80]
8ad8: 	ldp	q2, q3, [x21, #0x10]
8adc: 	stp	q1, q2, [sp, #0x10]
8ae0: 	ldr	x8, [sp, #0xe0]
8ae4: 	str	x8, [sp, #0x70]
