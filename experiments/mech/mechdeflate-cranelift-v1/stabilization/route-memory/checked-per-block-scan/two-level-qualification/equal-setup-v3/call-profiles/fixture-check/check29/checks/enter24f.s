
workercheck24f/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

00000001000082d4
82d4: 	sub	sp, sp, #0xa0
82d8: 	stp	x28, x27, [sp, #0x40]
82dc: 	stp	x26, x25, [sp, #0x50]
82e0: 	stp	x24, x23, [sp, #0x60]
82e4: 	stp	x22, x21, [sp, #0x70]
82e8: 	stp	x20, x19, [sp, #0x80]
82ec: 	stp	x29, x30, [sp, #0x90]
82f0: 	add	x29, sp, #0x90
82f4: 	mov	x19, x7
82f8: 	mov	x20, x1
82fc: 	sub	x8, x0, #0x1
8300: 	sub	x9, x7, #0x1
8304: 	sub	x10, x1, #0x1
8308: 	sub	x11, x4, #0x1
830c: 	orr	x8, x10, x8
8310: 	orr	x9, x11, x9
8314: 	orr	x8, x8, x9
8318: 	orr	x9, x3, x6
831c: 	orr	x8, x8, x9
8320: 	tbnz	x8, #0x3f, 8488
8324: 	mov	x1, #0x0 
8328: 	add	x8, x19, #0x7f
832c: 	add	x10, x0, #0xd7
8330: 	add	x9, x3, #0xd7
8334: 	sub	x11, x8, x20
8338: 	sub	x12, x10, x20
833c: 	cmp	x12, x9
8340: 	add	x9, x3, #0x7f
8344: 	ccmp	x11, x9, #0x0, hs
8348: 	ccmp	x3, #0x0, #0x4, lo
834c: 	cset	w9, eq
8350: 	sub	x10, x10, x4
8354: 	add	x11, x6, #0x7f
8358: 	sub	x12, x8, x4
835c: 	cmp	x12, x11
8360: 	add	x11, x6, #0xd7
8364: 	ccmp	x10, x11, #0x0, hs
8368: 	ccmp	x6, #0x0, #0x4, lo
836c: 	b.ne	85fc
8370: 	cbz	w9, 85fc
8374: 	sub	x8, x8, x0
8378: 	cmp	x8, #0x157
837c: 	b.lo	85fc
8380: 	cmp	x5, x6
8384: 	b.hi	85fc
8388: 	cmp	x2, x3
838c: 	b.hi	85fc
8390: 	and	x9, x0, #0x7
8394: 	and	x10, x19, #0xf
8398: 	mov	x8, x1
839c: 	orr	x9, x10, x9
83a0: 	cbnz	x9, 8600
83a4: 	ldr	x26, [x19]
83a8: 	mov	x8, #-0xff00ff00ff00ff1 
83ac: 	movk	x8, #0xf010
83b0: 	add	x8, x26, x8
83b4: 	cmp	x8, #0x3
83b8: 	b.hs	83f8
83bc: 	ldr	x8, [x0, #0xa0]
83c0: 	cbz	x8, 8404
83c4: 	cmp	x20, #0x0
83c8: 	csinc	x9, x20, xzr, ne
83cc: 	cmp	x4, #0x0
83d0: 	csinc	x10, x4, xzr, ne
83d4: 	ldr	x8, [x0, #0xb0]
83d8: 	cmp	x8, #0x0
83dc: 	csel	x20, x2, x5, eq
83e0: 	csel	x21, x9, x10, eq
83e4: 	csel	x25, x3, x6, eq
83e8: 	csel	x22, x10, x9, eq
83ec: 	csel	x23, x5, x2, eq
83f0: 	cmp	x25, #0x40
83f4: 	b.ls	840c
83f8: 	mov	x1, #0x0 
83fc: 	mov	x8, #0x0 
8400: 	b	8600
8404: 	mov	x1, #0x0 
8408: 	b	8600
840c: 	mov	x1, #0x0 
8410: 	cmp	x8, #0x0
8414: 	csel	x9, x6, x3, eq
8418: 	mov	x8, #0x0 
841c: 	subs	x24, x25, x20
8420: 	b.lo	8600
8424: 	cmp	x23, #0x40
8428: 	b.hi	8600
842c: 	cmp	x23, x9
8430: 	b.hi	8600
8434: 	ldr	x27, [x0, #0xa8]
8438: 	ldp	x13, x14, [x0, #0xb8]
843c: 	adrp	x8, 0x101819000
8440: 	add	x8, x8, #0x4b0
8444: 	ldr	x8, [x8]
8448: 	cbz	x8, 850c
844c: 	stp	x14, x13, [sp, #0x10]
8450: 	mov	x28, x0
8454: 	adrp	x0, 0x1017e6000
8458: 	add	x0, x0, #0x9c8
845c: 	ldr	x8, [x0]
8460: 	blr	x8
8464: 	ldrb	w8, [x0, #0x48]
8468: 	cmp	w8, #0x1
846c: 	b.eq	84ec
8470: 	cmp	w8, #0x2
8474: 	b.ne	84d0
8478: 	adrp	x0, 0x101768000
847c: 	add	x0, x0, #0x8a8
8480: 	bl	0x101249efc
8484: 	b	885c
8488: 	mov	x21, x0
848c: 	mov	x1, x20
8490: 	mov	x22, x2
8494: 	mov	x23, x3
8498: 	mov	x24, x4
849c: 	mov	x25, x5
84a0: 	mov	x26, x6
84a4: 	mov	x7, x19
84a8: 	bl	0x10122ba48
84ac: 	mov	x4, x24
84b0: 	mov	x2, x22
84b4: 	mov	x5, x25
84b8: 	mov	x3, x23
84bc: 	mov	x6, x26
84c0: 	mov	x8, x0
84c4: 	mov	x0, x21
84c8: 	tbnz	w8, #0x0, 83a4
84cc: 	b	83f8
84d0: 	adrp	x1, 8000
84d4: 	add	x1, x1, #0x9fc
84d8: 	str	x0, [sp, #0x8]
84dc: 	bl	0x10110466c
84e0: 	mov	w8, #0x1 
84e4: 	ldr	x0, [sp, #0x8]
84e8: 	strb	w8, [x0, #0x48]
84ec: 	ldr	x8, [x0, #0x20]
84f0: 	mov	x9, #0x7fffffffffffffff 
84f4: 	cmp	x8, x9
84f8: 	b.hs	8850
84fc: 	ldr	x8, [x0, #0x28]
8500: 	mov	x0, x28
8504: 	ldp	x14, x13, [sp, #0x10]
8508: 	cbnz	x8, 83f8
850c: 	adrp	x8, 0x1017e4000
8510: 	add	x8, x8, #0x100
8514: 	ldr	x9, [x8]
8518: 	cmn	x9, #0x1
851c: 	b.eq	83f8
8520: 	add	x10, x9, #0x1
8524: 	mov	x11, x9
8528: 	cas	x11, x10, [x8]
852c: 	cmp	x11, x9
8530: 	mov	x9, x11
8534: 	b.ne	8518
8538: 	cmp	x13, x14
853c: 	b.hi	83f8
8540: 	mov	x28, x0
8544: 	mov	x0, x23
8548: 	mov	x1, x20
854c: 	mov	x2, x24
8550: 	blr	x27
8554: 	mov	x8, x1
8558: 	mov	x1, #0x0 
855c: 	and	x27, x8, #0xfffffffffffffeff
8560: 	tst	x8, #0x100
8564: 	csinc	x22, x22, xzr, ne
8568: 	sub	x9, x27, #0x9
856c: 	cmn	x9, #0x8
8570: 	b.lo	85fc
8574: 	lsl	x8, x8, #55
8578: 	and	x23, x23, x8, asr #63
857c: 	add	x8, x23, x27
8580: 	cmp	x8, x24
8584: 	mov	x8, x1
8588: 	b.hi	8600
858c: 	ldr	x24, [x28, #0xa0]
8590: 	add	x8, x24, #0x50
8594: 	mov	w9, #0x1 
8598: 	swpab	w9, w8, [x8]
859c: 	cbnz	w8, 83f8
85a0: 	mov	w8, #0x1 
85a4: 	ldadd	x8, x8, [x24]
85a8: 	tbnz	x8, #0x3f, 885c
85ac: 	mov	x28, x0
85b0: 	add	x12, x27, x20
85b4: 	add	x13, x24, #0x10
85b8: 	cmp	x20, #0x10
85bc: 	b.hs	8624
85c0: 	subs	x9, x20, #0x4
85c4: 	b.hs	866c
85c8: 	cmp	x20, #0x2
85cc: 	b.hs	87b0
85d0: 	tbnz	w20, #0x0, 87bc
85d4: 	add	x21, x23, x12
85d8: 	add	x9, x13, x20
85dc: 	cmp	x27, #0x3
85e0: 	b.ls	864c
85e4: 	sub	x10, x27, #0x4
85e8: 	str	w28, [x9]
85ec: 	ubfiz	x11, x10, #3, #3
85f0: 	lsr	x8, x28, x11
85f4: 	str	w8, [x9, x10]
85f8: 	b	86a0
85fc: 	mov	x8, x1
8600: 	mov	x0, x8
8604: 	ldp	x29, x30, [sp, #0x90]
8608: 	ldp	x20, x19, [sp, #0x80]
860c: 	ldp	x22, x21, [sp, #0x70]
8610: 	ldp	x24, x23, [sp, #0x60]
8614: 	ldp	x26, x25, [sp, #0x50]
8618: 	ldp	x28, x27, [sp, #0x40]
861c: 	add	sp, sp, #0xa0
8620: 	ret
8624: 	add	x0, x24, #0x10
8628: 	mov	x1, x21
862c: 	mov	x2, x20
8630: 	bl	0x10124e1e8
8634: 	add	x13, x24, #0x10
8638: 	add	x12, x27, x20
863c: 	add	x21, x23, x12
8640: 	add	x9, x13, x20
8644: 	cmp	x27, #0x3
8648: 	b.hi	85e4
864c: 	cmp	x27, #0x1
8650: 	b.ls	869c
8654: 	sub	x10, x27, #0x2
8658: 	strh	w28, [x9]
865c: 	lsl	x11, x10, #3
8660: 	lsr	x8, x28, x11
8664: 	strh	w8, [x9, x10]
8668: 	b	86a0
866c: 	cmp	x20, #0x7
8670: 	b.ls	87dc
8674: 	sub	x9, x20, #0x8
8678: 	ldr	x10, [x21]
867c: 	str	x10, [x13]
8680: 	ldr	x10, [x21, x9]
8684: 	str	x10, [x13, x9]
8688: 	add	x21, x23, x12
868c: 	add	x9, x13, x20
8690: 	cmp	x27, #0x3
8694: 	b.hi	85e4
8698: 	b	864c
869c: 	strb	w28, [x9]
86a0: 	add	x0, x13, x12
86a4: 	cmp	x23, #0x10
86a8: 	b.hs	8728
86ac: 	subs	x8, x23, #0x4
86b0: 	b.hs	8760
86b4: 	cmp	x23, #0x2
86b8: 	b.hs	8800
86bc: 	tbnz	w23, #0x0, 880c
86c0: 	stp	x21, x25, [sp, #0x28]
86c4: 	str	x24, [sp, #0x20]
86c8: 	cmp	x21, #0x41
86cc: 	b.hs	8744
86d0: 	mov	x8, #0xff00ff00ff00ff0 
86d4: 	cmp	x26, x8
86d8: 	b.eq	87a4
86dc: 	ldr	x9, [x19]
86e0: 	cmp	x9, x8
86e4: 	b.eq	8798
86e8: 	mov	x8, #0xff00ff00ff00ff0 
86ec: 	movk	x8, #0xff1
86f0: 	cmp	x9, x8
86f4: 	b.ne	8790
86f8: 	ldr	x8, [x19, #0x8]
86fc: 	sub	x9, x8, #0x10
8700: 	str	x9, [sp, #0x38]
8704: 	stlurb	wzr, [x8, #0x40]
8708: 	mov	x8, #-0x1 
870c: 	ldaddl	x8, x8, [x9]
8710: 	cmp	x8, #0x1
8714: 	b.ne	8798
8718: 	dmb	ishld
871c: 	add	x0, sp, #0x38
8720: 	bl	0x100442afc
8724: 	b	8798
8728: 	mov	x1, x22
872c: 	mov	x2, x23
8730: 	bl	0x10124e1e8
8734: 	stp	x21, x25, [sp, #0x28]
8738: 	str	x24, [sp, #0x20]
873c: 	cmp	x21, #0x41
8740: 	b.lo	86d0
8744: 	adrp	x3, 0x101768000
8748: 	add	x3, x3, #0x850
874c: 	mov	x0, #0x0 
8750: 	mov	x1, x21
8754: 	mov	w2, #0x40 
8758: 	bl	0x10124b618
875c: 	b	885c
8760: 	cmp	x23, #0x7
8764: 	b.ls	882c
8768: 	sub	x8, x23, #0x8
876c: 	ldr	x9, [x22]
8770: 	str	x9, [x0]
8774: 	ldr	x9, [x22, x8]
8778: 	str	x9, [x0, x8]
877c: 	stp	x21, x25, [sp, #0x28]
8780: 	str	x24, [sp, #0x20]
8784: 	cmp	x21, #0x41
8788: 	b.lo	86d0
878c: 	b	8744
8790: 	add	x0, x19, #0x20
8794: 	bl	7414
8798: 	mov	x8, #0xff00ff00ff00ff0 
879c: 	str	x8, [x19]
87a0: 	ldr	x24, [sp, #0x20]
87a4: 	orr	x1, x21, x25, lsl #32
87a8: 	add	x8, x24, #0x10
87ac: 	b	8600
87b0: 	ldrh	w9, [x21]
87b4: 	strh	w9, [x13]
87b8: 	tbz	w20, #0x0, 85d4
87bc: 	sub	x9, x20, #0x1
87c0: 	ldrb	w10, [x21, x9]
87c4: 	strb	w10, [x13, x9]
87c8: 	add	x21, x23, x12
87cc: 	add	x9, x13, x20
87d0: 	cmp	x27, #0x3
87d4: 	b.hi	85e4
87d8: 	b	864c
87dc: 	ldr	w10, [x21]
87e0: 	str	w10, [x13]
87e4: 	ldr	w10, [x21, x9]
87e8: 	str	w10, [x13, x9]
87ec: 	add	x21, x23, x12
87f0: 	add	x9, x13, x20
87f4: 	cmp	x27, #0x3
87f8: 	b.hi	85e4
87fc: 	b	864c
8800: 	ldrh	w8, [x22]
8804: 	strh	w8, [x0]
8808: 	tbz	w23, #0x0, 86c0
880c: 	sub	x8, x23, #0x1
8810: 	ldrb	w9, [x22, x8]
8814: 	strb	w9, [x0, x8]
8818: 	stp	x21, x25, [sp, #0x28]
881c: 	str	x24, [sp, #0x20]
8820: 	cmp	x21, #0x41
8824: 	b.lo	86d0
8828: 	b	8744
882c: 	ldr	w9, [x22]
8830: 	str	w9, [x0]
8834: 	ldr	w9, [x22, x8]
8838: 	str	w9, [x0, x8]
883c: 	stp	x21, x25, [sp, #0x28]
8840: 	str	x24, [sp, #0x20]
8844: 	cmp	x21, #0x41
8848: 	b.lo	86d0
884c: 	b	8744
8850: 	adrp	x0, 0x101768000
8854: 	add	x0, x0, #0x8d8
8858: 	bl	0x10124b110
885c: 	brk	#0x1
8860: 	mov	x8, #0xff00ff00ff00ff0 
8864: 	str	x8, [x19]
8868: 	b	886c
886c: 	add	x0, sp, #0x20
8870: 	bl	75b0
8874: 	bl	0x10124b3e0
8878: 	bl	0x10124b2a4
887c: 	bl	0x10124b3e0

0000000100008880
8880: 	stp	x29, x30, [sp, #-0x10]!
8884: 	mov	x29, sp
8888: 	ldr	x8, [x0]
888c: 	mov	x0, #0x0 
8890: 	blr	x8
8894: 	cbz	x0, 88c8
8898: 	ldr	x8, [x0, #0x20]
889c: 	mov	x9, #0x7fffffffffffffff 
88a0: 	cmp	x8, x9
88a4: 	b.hs	88bc
88a8: 	ldr	x8, [x0, #0x28]
88ac: 	cmp	x8, #0x0
88b0: 	cset	w0, ne
88b4: 	ldp	x29, x30, [sp], #0x10
88b8: 	ret
88bc: 	adrp	x0, 0x101768000
88c0: 	add	x0, x0, #0x8d8
88c4: 	bl	0x10124b110
88c8: 	adrp	x0, 0x101768000
88cc: 	add	x0, x0, #0x8a8
88d0: 	bl	0x101249efc

00000001000088d4
88d4: 	stp	x22, x21, [sp, #-0x30]!
88d8: 	stp	x20, x19, [sp, #0x10]
88dc: 	stp	x29, x30, [sp, #0x20]
88e0: 	add	x29, sp, #0x20
88e4: 	cbz	x0, 8900
88e8: 	mov	x19, x0
88ec: 	and	x8, x0, #0x3
88f0: 	sub	x9, x8, #0x2
88f4: 	cmp	x9, #0x2
88f8: 	ccmp	x8, #0x0, #0x4, hs
88fc: 	b.ne	8910
8900: 	ldp	x29, x30, [sp, #0x20]
8904: 	ldp	x20, x19, [sp, #0x10]
8908: 	ldp	x22, x21, [sp], #0x30
890c: 	ret
8910: 	ldr	x20, [x19, #-0x1]!
8914: 	ldr	x21, [x19, #0x8]
8918: 	ldr	x8, [x21]
891c: 	cbz	x8, 8928
8920: 	mov	x0, x20
8924: 	blr	x8
8928: 	ldr	x8, [x21, #0x8]
892c: 	cbz	x8, 8938
8930: 	mov	x0, x20
8934: 	bl	0x10124b98c
8938: 	mov	x0, x19
893c: 	ldp	x29, x30, [sp, #0x20]
8940: 	ldp	x20, x19, [sp, #0x10]
8944: 	ldp	x22, x21, [sp], #0x30
8948: 	b	0x10124b98c
894c: 	mov	x8, x21
8950: 	mov	x21, x0
8954: 	ldr	x8, [x8, #0x8]
8958: 	cbz	x8, 8964
895c: 	mov	x0, x20
8960: 	bl	0x10124b98c
8964: 	mov	x0, x19
8968: 	bl	0x10124b98c
896c: 	mov	x0, x21
8970: 	bl	0x10124dcfc

0000000100008974
8974: 	stp	x20, x19, [sp, #-0x20]!
8978: 	stp	x29, x30, [sp, #0x10]
897c: 	add	x29, sp, #0x10
8980: 	ldr	x19, [x0]
8984: 	str	xzr, [x0]
8988: 	cbz	x19, 89a4
898c: 	mov	x0, x19
8990: 	bl	0x10110c3e0
8994: 	mov	x0, x19
8998: 	ldp	x29, x30, [sp, #0x10]
899c: 	ldp	x20, x19, [sp], #0x20
89a0: 	b	0x10124b98c
89a4: 	ldp	x29, x30, [sp, #0x10]
89a8: 	ldp	x20, x19, [sp], #0x20
89ac: 	ret
89b0: 	mov	x20, x0
89b4: 	mov	x0, x19
89b8: 	bl	0x10124b98c
89bc: 	mov	x0, x20
89c0: 	bl	0x10124dcfc

00000001000089c4
89c4: 	mov	x8, x1
89c8: 	cmp	x1, x3
89cc: 	b.ne	89dc
89d0: 	mov	x1, x2
89d4: 	mov	x2, x8
89d8: 	b	0x10124e1e8
89dc: 	stp	x29, x30, [sp, #-0x10]!
89e0: 	mov	x29, sp
89e4: 	mov	x0, x8
89e8: 	mov	x1, x3
89ec: 	mov	x2, x4
89f0: 	bl	0x10124b954

00000001000089f4
89f4: 	mov	w0, #0x10 
89f8: 	ret

00000001000089fc
89fc: 	stp	x20, x19, [sp, #-0x20]!
8a00: 	stp	x29, x30, [sp, #0x10]
8a04: 	add	x29, sp, #0x10
8a08: 	mov	x19, x0
8a0c: 	ldr	x8, [x0, #0x28]!
8a10: 	mov	w9, #0x2 
8a14: 	strb	w9, [x0, #0x20]
8a18: 	cbz	x8, 8a30
8a1c: 	ldr	x9, [x8]
8a20: 	subs	x9, x9, #0x1
8a24: 	str	x9, [x8]
8a28: 	b.ne	8a30
8a2c: 	bl	0x100bee904
8a30: 	ldr	x8, [x19, #0x8]!
8a34: 	cbz	x8, 8a50
8a38: 	ldr	x9, [x8]
8a3c: 	subs	x9, x9, #0x1
8a40: 	str	x9, [x8]
8a44: 	b.ne	8a50
8a48: 	mov	x0, x19
8a4c: 	bl	0x100bee904
8a50: 	ldp	x29, x30, [sp, #0x10]
8a54: 	ldp	x20, x19, [sp], #0x20
8a58: 	ret
8a5c: 	b	8a80
8a60: 	ldr	x8, [x19, #0x8]!
8a64: 	cbz	x8, 8a80
8a68: 	ldr	x9, [x8]
8a6c: 	subs	x9, x9, #0x1
8a70: 	str	x9, [x8]
8a74: 	b.ne	8a80
8a78: 	mov	x0, x19
8a7c: 	bl	0x100bee904
8a80: 	bl	0x10122bbb0
8a84: 	brk	#0x1
8a88: 	bl	0x10124b2a4
8a8c: 	bl	0x10124b2a4

0000000100008a90
8a90: 	sub	sp, sp, #0x120
8a94: 	stp	x22, x21, [sp, #0xf0]
8a98: 	stp	x20, x19, [sp, #0x100]
8a9c: 	stp	x29, x30, [sp, #0x110]
8aa0: 	add	x29, sp, #0x110
8aa4: 	ldr	x8, [x0]
8aa8: 	ldp	x0, x20, [x8]
8aac: 	str	xzr, [x8]
8ab0: 	cbz	x0, 8bb8
8ab4: 	add	x21, sp, #0x80
8ab8: 	add	x8, sp, #0x80
8abc: 	bl	0x10041b06c
8ac0: 	ldrb	w9, [sp, #0xe8]
8ac4: 	cmp	w9, #0x2
8ac8: 	b.eq	8b68
8acc: 	ldp	q0, q1, [x21, #0x30]
8ad0: 	ldr	q2, [x21, #0x50]
