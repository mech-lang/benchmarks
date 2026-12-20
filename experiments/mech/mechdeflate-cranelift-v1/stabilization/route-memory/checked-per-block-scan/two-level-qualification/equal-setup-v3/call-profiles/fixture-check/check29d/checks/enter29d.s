
workercheck29d/paired:	file format mach-o arm64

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
8340: 	b.ne	858c
8344: 	cbz	w9, 858c
8348: 	sub	x8, x8, x0
834c: 	cmp	x8, #0x157
8350: 	b.lo	858c
8354: 	cmp	x5, x6
8358: 	b.hi	858c
835c: 	cmp	x2, x3
8360: 	b.hi	858c
8364: 	and	x8, x0, #0x7
8368: 	and	x9, x19, #0xf
836c: 	mov	x20, x1
8370: 	orr	x8, x9, x8
8374: 	cbnz	x8, 8590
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
83b0: 	csel	x23, x9, x10, eq
83b4: 	csel	x21, x2, x5, eq
83b8: 	csel	x26, x3, x6, eq
83bc: 	csel	x24, x10, x9, eq
83c0: 	csel	x22, x5, x2, eq
83c4: 	cmp	x26, #0x40
83c8: 	b.ls	83d8
83cc: 	mov	x1, #0x0 
83d0: 	mov	x20, #0x0 
83d4: 	b	8590
83d8: 	mov	x1, #0x0 
83dc: 	cmp	x8, #0x0
83e0: 	csel	x8, x6, x3, eq
83e4: 	mov	x20, #0x0 
83e8: 	subs	x25, x26, x21
83ec: 	b.lo	8590
83f0: 	cmp	x22, #0x40
83f4: 	b.hi	8590
83f8: 	cmp	x22, x8
83fc: 	b.hi	8590
8400: 	ldr	x9, [x0, #0xa8]
8404: 	ldp	x20, x28, [x0, #0xb8]
8408: 	adrp	x8, 0x101811000
840c: 	add	x8, x8, #0x4b0
8410: 	ldr	x8, [x8]
8414: 	cbz	x8, 84d0
8418: 	stp	x9, x0, [sp, #0x10]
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
8448: 	bl	0x1012443cc
844c: 	b	8740
8450: 	mov	x20, x0
8454: 	mov	x1, x21
8458: 	mov	x22, x2
845c: 	mov	x23, x3
8460: 	mov	x24, x4
8464: 	mov	x25, x5
8468: 	mov	x26, x6
846c: 	mov	x7, x19
8470: 	bl	0x1012261c8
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
849c: 	add	x1, x1, #0x8e4
84a0: 	str	x0, [sp, #0x8]
84a4: 	bl	0x1010fedec
84a8: 	mov	w8, #0x1 
84ac: 	ldr	x0, [sp, #0x8]
84b0: 	strb	w8, [x0, #0x48]
84b4: 	ldr	x8, [x0, #0x20]
84b8: 	mov	x9, #0x7fffffffffffffff 
84bc: 	cmp	x8, x9
84c0: 	b.hs	8734
84c4: 	ldr	x8, [x0, #0x28]
84c8: 	ldp	x9, x0, [sp, #0x10]
84cc: 	cbnz	x8, 83cc
84d0: 	mov	x1, #0x0 
84d4: 	adrp	x8, 0x1017dc000
84d8: 	add	x8, x8, #0x110
84dc: 	ldr	x8, [x8]
84e0: 	cmp	x28, x20
84e4: 	b.lo	858c
84e8: 	mov	x20, x1
84ec: 	cmn	x8, #0x1
84f0: 	b.eq	8590
84f4: 	mov	x28, x0
84f8: 	mov	x0, x22
84fc: 	mov	x1, x21
8500: 	mov	x2, x25
8504: 	blr	x9
8508: 	mov	x8, x1
850c: 	mov	x1, #0x0 
8510: 	and	x10, x8, #0xfffffffffffffeff
8514: 	tst	x8, #0x100
8518: 	csinc	x24, x24, xzr, ne
851c: 	sub	x9, x10, #0x9
8520: 	cmn	x9, #0x8
8524: 	b.lo	858c
8528: 	lsl	x8, x8, #55
852c: 	and	x22, x22, x8, asr #63
8530: 	add	x8, x22, x10
8534: 	cmp	x8, x25
8538: 	mov	x20, x1
853c: 	b.hi	8590
8540: 	ldr	x8, [x28, #0xa0]
8544: 	add	x8, x8, #0x80
8548: 	mov	w9, #0x1 
854c: 	swpab	w9, w8, [x8]
8550: 	cbnz	w8, 83cc
8554: 	ldr	x20, [x28, #0xa0]
8558: 	cmp	x21, #0xf
855c: 	b.hi	85b4
8560: 	subs	x8, x21, #0x4
8564: 	b.hs	85f8
8568: 	cmp	x21, #0x2
856c: 	b.lo	8578
8570: 	ldrh	w8, [x23]
8574: 	strh	w8, [x20]
8578: 	tbz	w21, #0x0, 8628
857c: 	sub	x8, x21, #0x1
8580: 	ldrb	w9, [x23, x8]
8584: 	strb	w9, [x20, x8]
8588: 	b	8628
858c: 	mov	x20, x1
8590: 	mov	x0, x20
8594: 	ldp	x29, x30, [sp, #0x70]
8598: 	ldp	x20, x19, [sp, #0x60]
859c: 	ldp	x22, x21, [sp, #0x50]
85a0: 	ldp	x24, x23, [sp, #0x40]
85a4: 	ldp	x26, x25, [sp, #0x30]
85a8: 	ldp	x28, x27, [sp, #0x20]
85ac: 	add	sp, sp, #0x80
85b0: 	ret
85b4: 	mov	x25, x0
85b8: 	mov	x0, x20
85bc: 	mov	x1, x23
85c0: 	mov	x2, x21
85c4: 	mov	x23, x10
85c8: 	bl	0x1012486b8
85cc: 	mov	x10, x23
85d0: 	mov	x0, x25
85d4: 	cmp	x21, #0x40
85d8: 	b.lo	8628
85dc: 	adrp	x3, 0x101760000
85e0: 	add	x3, x3, #0x808
85e4: 	mov	w0, #0x40 
85e8: 	mov	w1, #0x48 
85ec: 	mov	w2, #0x47 
85f0: 	bl	0x101245ae8
85f4: 	b	8740
85f8: 	cmp	x21, #0x7
85fc: 	b.ls	8618
8600: 	sub	x8, x21, #0x8
8604: 	ldr	x9, [x23]
8608: 	str	x9, [x20]
860c: 	ldr	x9, [x23, x8]
8610: 	str	x9, [x20, x8]
8614: 	b	8628
8618: 	ldr	w9, [x23]
861c: 	str	w9, [x20]
8620: 	ldr	w9, [x23, x8]
8624: 	str	w9, [x20, x8]
8628: 	str	x0, [x20, x21]
862c: 	add	x21, x10, x21
8630: 	add	x8, x20, x21
8634: 	cmp	x22, #0x10
8638: 	b.hs	8660
863c: 	subs	x9, x22, #0x4
8640: 	b.hs	86a4
8644: 	cmp	x22, #0x2
8648: 	b.hs	86ec
864c: 	tbnz	w22, #0x0, 86f8
8650: 	mov	x8, #0xff00ff00ff00ff0 
8654: 	cmp	x27, x8
8658: 	b.ne	867c
865c: 	b	86e0
8660: 	add	x0, x20, x21
8664: 	mov	x1, x24
8668: 	mov	x2, x22
866c: 	bl	0x1012486b8
8670: 	mov	x8, #0xff00ff00ff00ff0 
8674: 	cmp	x27, x8
8678: 	b.eq	86e0
867c: 	ldr	x9, [x19]
8680: 	cmp	x9, x8
8684: 	b.eq	86d8
8688: 	mov	x8, #0xff00ff00ff00ff0 
868c: 	movk	x8, #0xff1
8690: 	cmp	x9, x8
8694: 	b.ne	86d0
8698: 	ldr	x0, [x19, #0x8]
869c: 	bl	7584
86a0: 	b	86d8
86a4: 	cmp	x22, #0x7
86a8: 	b.ls	8714
86ac: 	sub	x9, x22, #0x8
86b0: 	ldr	x10, [x24]
86b4: 	str	x10, [x8]
86b8: 	ldr	x10, [x24, x9]
86bc: 	str	x10, [x8, x9]
86c0: 	mov	x8, #0xff00ff00ff00ff0 
86c4: 	cmp	x27, x8
86c8: 	b.ne	867c
86cc: 	b	86e0
86d0: 	add	x0, x19, #0x20
86d4: 	bl	73e4
86d8: 	mov	x8, #0xff00ff00ff00ff0 
86dc: 	str	x8, [x19]
86e0: 	add	x8, x21, x26, lsl #32
86e4: 	add	x1, x8, x22
86e8: 	b	8590
86ec: 	ldrh	w9, [x24]
86f0: 	strh	w9, [x8]
86f4: 	tbz	w22, #0x0, 8650
86f8: 	sub	x9, x22, #0x1
86fc: 	ldrb	w10, [x24, x9]
8700: 	strb	w10, [x8, x9]
8704: 	mov	x8, #0xff00ff00ff00ff0 
8708: 	cmp	x27, x8
870c: 	b.ne	867c
8710: 	b	86e0
8714: 	ldr	w10, [x24]
8718: 	str	w10, [x8]
871c: 	ldr	w10, [x24, x9]
8720: 	str	w10, [x8, x9]
8724: 	mov	x8, #0xff00ff00ff00ff0 
8728: 	cmp	x27, x8
872c: 	b.ne	867c
8730: 	b	86e0
8734: 	adrp	x0, 0x101760000
8738: 	add	x0, x0, #0x8d8
873c: 	bl	0x1012455e0
8740: 	brk	#0x1
8744: 	mov	x8, #0xff00ff00ff00ff0 
8748: 	str	x8, [x19]
874c: 	mov	x0, x20
8750: 	bl	7580
8754: 	b	876c
8758: 	bl	0x101245774
875c: 	mov	x0, x20
8760: 	bl	7584
8764: 	b	876c
8768: 	bl	0x101245774
876c: 	bl	0x1012458b0

0000000100008770
8770: 	stp	x29, x30, [sp, #-0x10]!
8774: 	mov	x29, sp
8778: 	ldr	x8, [x0]
877c: 	mov	x0, #0x0 
8780: 	blr	x8
8784: 	cbz	x0, 87b8
8788: 	ldr	x8, [x0, #0x20]
878c: 	mov	x9, #0x7fffffffffffffff 
8790: 	cmp	x8, x9
8794: 	b.hs	87ac
8798: 	ldr	x8, [x0, #0x28]
879c: 	cmp	x8, #0x0
87a0: 	cset	w0, ne
87a4: 	ldp	x29, x30, [sp], #0x10
87a8: 	ret
87ac: 	adrp	x0, 0x101760000
87b0: 	add	x0, x0, #0x8d8
87b4: 	bl	0x1012455e0
87b8: 	adrp	x0, 0x101760000
87bc: 	add	x0, x0, #0x8a8
87c0: 	bl	0x1012443cc

00000001000087c4
87c4: 	stp	x22, x21, [sp, #-0x30]!
87c8: 	stp	x20, x19, [sp, #0x10]
87cc: 	stp	x29, x30, [sp, #0x20]
87d0: 	add	x29, sp, #0x20
87d4: 	cbz	x0, 87f0
87d8: 	mov	x19, x0
87dc: 	and	x8, x0, #0x3
87e0: 	sub	x9, x8, #0x2
87e4: 	cmp	x9, #0x2
87e8: 	ccmp	x8, #0x0, #0x4, hs
87ec: 	b.ne	8800
87f0: 	ldp	x29, x30, [sp, #0x20]
87f4: 	ldp	x20, x19, [sp, #0x10]
87f8: 	ldp	x22, x21, [sp], #0x30
87fc: 	ret
8800: 	ldr	x20, [x19, #-0x1]!
8804: 	ldr	x21, [x19, #0x8]
8808: 	ldr	x8, [x21]
880c: 	cbz	x8, 8818
8810: 	mov	x0, x20
8814: 	blr	x8
8818: 	ldr	x8, [x21, #0x8]
881c: 	cbz	x8, 8828
8820: 	mov	x0, x20
8824: 	bl	0x101245e5c
8828: 	mov	x0, x19
882c: 	ldp	x29, x30, [sp, #0x20]
8830: 	ldp	x20, x19, [sp, #0x10]
8834: 	ldp	x22, x21, [sp], #0x30
8838: 	b	0x101245e5c
883c: 	mov	x8, x21
8840: 	mov	x21, x0
8844: 	ldr	x8, [x8, #0x8]
8848: 	cbz	x8, 8854
884c: 	mov	x0, x20
8850: 	bl	0x101245e5c
8854: 	mov	x0, x19
8858: 	bl	0x101245e5c
885c: 	mov	x0, x21
8860: 	bl	0x1012481cc

0000000100008864
8864: 	stp	x20, x19, [sp, #-0x20]!
8868: 	stp	x29, x30, [sp, #0x10]
886c: 	add	x29, sp, #0x10
8870: 	ldr	x19, [x0]
8874: 	str	xzr, [x0]
8878: 	cbz	x19, 8894
887c: 	mov	x0, x19
8880: 	bl	0x101106b60
8884: 	mov	x0, x19
8888: 	ldp	x29, x30, [sp, #0x10]
888c: 	ldp	x20, x19, [sp], #0x20
8890: 	b	0x101245e5c
8894: 	ldp	x29, x30, [sp, #0x10]
8898: 	ldp	x20, x19, [sp], #0x20
889c: 	ret
88a0: 	mov	x20, x0
88a4: 	mov	x0, x19
88a8: 	bl	0x101245e5c
88ac: 	mov	x0, x20
88b0: 	bl	0x1012481cc

00000001000088b4
88b4: 	mov	x8, x1
88b8: 	cmp	x1, x3
88bc: 	b.ne	88cc
88c0: 	mov	x1, x2
88c4: 	mov	x2, x8
88c8: 	b	0x1012486b8
88cc: 	stp	x29, x30, [sp, #-0x10]!
88d0: 	mov	x29, sp
88d4: 	mov	x0, x8
88d8: 	mov	x1, x3
88dc: 	mov	x2, x4
88e0: 	bl	0x101245e24

00000001000088e4
88e4: 	stp	x20, x19, [sp, #-0x20]!
88e8: 	stp	x29, x30, [sp, #0x10]
88ec: 	add	x29, sp, #0x10
88f0: 	mov	x19, x0
88f4: 	ldr	x8, [x0, #0x28]!
88f8: 	mov	w9, #0x2 
88fc: 	strb	w9, [x0, #0x20]
8900: 	cbz	x8, 8918
8904: 	ldr	x9, [x8]
8908: 	subs	x9, x9, #0x1
890c: 	str	x9, [x8]
8910: 	b.ne	8918
8914: 	bl	0x100be90b0
8918: 	ldr	x8, [x19, #0x8]!
891c: 	cbz	x8, 8938
8920: 	ldr	x9, [x8]
8924: 	subs	x9, x9, #0x1
8928: 	str	x9, [x8]
892c: 	b.ne	8938
8930: 	mov	x0, x19
8934: 	bl	0x100be90b0
8938: 	ldp	x29, x30, [sp, #0x10]
893c: 	ldp	x20, x19, [sp], #0x20
8940: 	ret
8944: 	b	8968
8948: 	ldr	x8, [x19, #0x8]!
894c: 	cbz	x8, 8968
8950: 	ldr	x9, [x8]
8954: 	subs	x9, x9, #0x1
8958: 	str	x9, [x8]
895c: 	b.ne	8968
8960: 	mov	x0, x19
8964: 	bl	0x100be90b0
8968: 	bl	0x101226330
896c: 	brk	#0x1
8970: 	bl	0x101245774
8974: 	bl	0x101245774

0000000100008978
8978: 	sub	sp, sp, #0x120
897c: 	stp	x22, x21, [sp, #0xf0]
8980: 	stp	x20, x19, [sp, #0x100]
8984: 	stp	x29, x30, [sp, #0x110]
8988: 	add	x29, sp, #0x110
898c: 	ldr	x8, [x0]
8990: 	ldp	x0, x20, [x8]
8994: 	str	xzr, [x8]
8998: 	cbz	x0, 8aa0
899c: 	add	x21, sp, #0x80
89a0: 	add	x8, sp, #0x80
89a4: 	bl	0x100418ae4
89a8: 	ldrb	w9, [sp, #0xe8]
89ac: 	cmp	w9, #0x2
89b0: 	b.eq	8a50
89b4: 	ldp	q0, q1, [x21, #0x30]
89b8: 	ldr	q2, [x21, #0x50]
89bc: 	stp	q1, q2, [sp, #0x50]
89c0: 	ldr	q1, [sp, #0x80]
89c4: 	ldp	q2, q3, [x21, #0x10]
89c8: 	stp	q1, q2, [sp, #0x10]
89cc: 	ldr	x8, [sp, #0xe0]
89d0: 	str	x8, [sp, #0x70]
89d4: 	stp	q3, q0, [sp, #0x30]
89d8: 	add	x8, sp, #0x10
89dc: 	ldur	w10, [x21, #0x69]
89e0: 	stur	w10, [sp, #0x79]
89e4: 	ldr	w10, [sp, #0xec]
89e8: 	str	w10, [sp, #0x7c]
89ec: 	strb	w9, [sp, #0x78]
89f0: 	tbz	w9, #0x0, 8a30
89f4: 	ldp	q0, q1, [sp, #0x50]
89f8: 	ldp	q3, q2, [sp, #0x30]
89fc: 	stp	q2, q0, [x21, #0x30]
8a00: 	str	q1, [x21, #0x50]
8a04: 	ldp	q0, q1, [sp, #0x10]
8a08: 	str	q0, [sp, #0x80]
8a0c: 	ldr	x9, [sp, #0x70]
8a10: 	str	x9, [sp, #0xe0]
8a14: 	stp	q1, q3, [x21, #0x10]
8a18: 	ldur	w9, [x8, #0x69]
8a1c: 	str	w9, [sp, #0x8]
8a20: 	ldur	w9, [x8, #0x6c]
8a24: 	mov	w8, #0x1 
8a28: 	stur	w9, [sp, #0xb]
8a2c: 	b	8a54
8a30: 	add	x0, x8, #0x38
8a34: 	bl	0x10110db78
8a38: 	ldr	x19, [sp, #0x48]
8a3c: 	cbz	x19, 8a50
8a40: 	mov	x0, x19
8a44: 	bl	0x101106b60
8a48: 	mov	x0, x19
8a4c: 	bl	0x101245e5c
8a50: 	mov	w8, #0x2 
8a54: 	ldp	q0, q1, [x21, #0x30]
8a58: 	ldr	q2, [x21, #0x50]
8a5c: 	stp	q1, q2, [x20, #0x40]
8a60: 	ldr	q1, [sp, #0x80]
8a64: 	ldp	q2, q3, [x21, #0x10]
8a68: 	stp	q1, q2, [x20]
8a6c: 	ldr	x9, [sp, #0xe0]
8a70: 	str	x9, [x20, #0x60]
8a74: 	stp	q3, q0, [x20, #0x20]
8a78: 	strb	w8, [x20, #0x68]
8a7c: 	ldr	w8, [sp, #0x8]
8a80: 	ldur	w9, [sp, #0xb]
8a84: 	str	w9, [x20, #0x6c]
8a88: 	stur	w8, [x20, #0x69]
8a8c: 	ldp	x29, x30, [sp, #0x110]
8a90: 	ldp	x20, x19, [sp, #0x100]
8a94: 	ldp	x22, x21, [sp, #0xf0]
8a98: 	add	sp, sp, #0x120
8a9c: 	ret
8aa0: 	adrp	x0, 0x101760000
8aa4: 	add	x0, x0, #0x8c0
