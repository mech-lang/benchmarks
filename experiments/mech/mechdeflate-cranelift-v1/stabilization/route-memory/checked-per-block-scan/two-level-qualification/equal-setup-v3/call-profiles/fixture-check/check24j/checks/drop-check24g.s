
workercheck24g/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100007584
100007584:     	stp	x20, x19, [sp, #-0x20]!
100007588:     	stp	x29, x30, [sp, #0x10]
10000758c:     	add	x29, sp, #0x10
100007590:     	add	x8, x0, #0x40
100007594:     	swpalb	wzr, w8, [x8]
100007598:     	cbz	w8, 0x1000075a8
10000759c:     	ldp	x29, x30, [sp, #0x10]
1000075a0:     	ldp	x20, x19, [sp], #0x20
1000075a4:     	ret
1000075a8:     	mov	x19, x0
1000075ac:     	add	x0, x0, #0x48
1000075b0:     	bl	0x101044858
1000075b4:     	ldur	x8, [x19, #0x48]
1000075b8:     	mov	x9, #-0x1
1000075bc:     	ldaddl	x9, x8, [x8]
1000075c0:     	cmp	x8, #0x1
1000075c4:     	b.ne	0x1000075d4
1000075c8:     	dmb	ishld
1000075cc:     	add	x0, x19, #0x48
1000075d0:     	bl	0x100ee094c
1000075d4:     	mov	x0, x19
1000075d8:     	ldp	x29, x30, [sp, #0x10]
1000075dc:     	ldp	x20, x19, [sp], #0x20
1000075e0:     	b	0x10124585c
1000075e4:     	mov	x20, x0
1000075e8:     	mov	x0, x19
1000075ec:     	bl	0x10124585c
1000075f0:     	mov	x0, x20
1000075f4:     	bl	0x101247bcc
1000075f8:     	mov	x20, x0
1000075fc:     	ldur	x8, [x19, #0x48]
100007600:     	mov	x9, #-0x1
100007604:     	ldaddl	x9, x8, [x8]
100007608:     	cmp	x8, #0x1
10000760c:     	b.ne	0x10000761c
100007610:     	dmb	ishld
100007614:     	add	x0, x19, #0x48
100007618:     	bl	0x100ee094c
10000761c:     	mov	x0, x19
100007620:     	bl	0x10124585c
100007624:     	mov	x0, x20
100007628:     	bl	0x101247bcc
10000762c:     	bl	0x101245174
