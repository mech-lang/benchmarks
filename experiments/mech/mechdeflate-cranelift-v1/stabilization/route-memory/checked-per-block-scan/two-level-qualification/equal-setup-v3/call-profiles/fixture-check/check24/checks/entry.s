
/private/tmp/mech-corrections-1219/workercheck24/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100007f94 <_mechdeflate_enter_v1>:
100008180:     	ldp	x8, x9, [x28, #0x70]
100008184:     	cmp	x8, x9
100008188:     	b.hs	0x10000819c <_mechdeflate_enter_v1+0x208>
10000818c:     	add	x8, x8, #0x1
100008190:     	stur	x8, [x28, #0x70]
100008194:     	mov	w0, #0x1                ; =1
100008198:     	b	0x1000081ac <_mechdeflate_enter_v1+0x218>
10000819c:     	adrp	x1, 0x1017e0000 <_libdeflate_default_malloc_func>
1000081a0:     	add	x1, x1, #0x100
1000081a4:     	add	x0, x28, #0x70
1000081a8:     	bl	0x1012294c4 <__RNvMNtNtCs7fdMCt8k5K6_8mech_gpu15native_artifact4workNtB2_7LeafIds6refill>
1000081ac:     	adrp	x8, 0x10124b000 <_writev+0x10124b000>
1000081b0:     	add	x8, x8, #0x980
1000081b4:     	mov	w9, #0x25               ; =37
1000081b8:     	stp	x8, x9, [x29, #-0x90]
1000081bc:     	mov	w9, #0xc                ; =12
1000081c0:     	sturb	w9, [x29, #-0x98]
1000081c4:     	tbz	w0, #0x0, 0x1000081f4 <_mechdeflate_enter_v1+0x260>
1000081c8:     	sub	x0, x29, #0x98
1000081cc:     	bl	0x100007320 <__RINvNtCsgDHHaSskbIF_4core3ptr13drop_in_placeNtNtNtCs7fdMCt8k5K6_8mech_gpu15native_artifact7runtime20NativeExecutionErrorECsgabjeWii6gG_25mech_compact_library_host>
1000081d0:     	ldp	x8, x9, [sp, #0x10]
1000081d4:     	cmp	x9, x8
1000081d8:     	b.ls	0x100008280 <_mechdeflate_enter_v1+0x2ec>
