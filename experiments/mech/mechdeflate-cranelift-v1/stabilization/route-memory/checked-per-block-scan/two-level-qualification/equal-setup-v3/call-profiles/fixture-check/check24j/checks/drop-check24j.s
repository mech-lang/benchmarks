
workercheck24j/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100007584
100007584:     	stp	x20, x19, [sp, #-0x20]!
100007588:     	stp	x29, x30, [sp, #0x10]
10000758c:     	add	x29, sp, #0x10
100007590:     	add	x8, x0, #0x40
100007594:     	swplb	wzr, w8, [x8]
100007598:     	cbz	w8, 0x1000075a8
10000759c:     	ldp	x29, x30, [sp, #0x10]
1000075a0:     	ldp	x20, x19, [sp], #0x20
1000075a4:     	ret
1000075a8:     	mov	x19, x0
1000075ac:     	dmb	ishld
1000075b0:     	add	x0, x0, #0x48
1000075b4:     	bl	0x101044858
1000075b8:     	ldur	x8, [x19, #0x48]
1000075bc:     	mov	x9, #-0x1
1000075c0:     	ldaddl	x9, x8, [x8]
1000075c4:     	cmp	x8, #0x1
1000075c8:     	b.ne	0x1000075d8
1000075cc:     	dmb	ishld
1000075d0:     	add	x0, x19, #0x48
1000075d4:     	bl	0x100ee094c
1000075d8:     	mov	x0, x19
1000075dc:     	ldp	x29, x30, [sp, #0x10]
1000075e0:     	ldp	x20, x19, [sp], #0x20
1000075e4:     	b	0x10124585c
1000075e8:     	mov	x20, x0
1000075ec:     	mov	x0, x19
1000075f0:     	bl	0x10124585c
1000075f4:     	mov	x0, x20
1000075f8:     	bl	0x101247bcc
1000075fc:     	mov	x20, x0
100007600:     	ldur	x8, [x19, #0x48]
100007604:     	mov	x9, #-0x1
100007608:     	ldaddl	x9, x8, [x8]
10000760c:     	cmp	x8, #0x1
100007610:     	b.ne	0x100007620
100007614:     	dmb	ishld
100007618:     	add	x0, x19, #0x48
10000761c:     	bl	0x100ee094c
100007620:     	mov	x0, x19
100007624:     	bl	0x10124585c
100007628:     	mov	x0, x20
10000762c:     	bl	0x101247bcc
100007630:     	bl	0x101245174
