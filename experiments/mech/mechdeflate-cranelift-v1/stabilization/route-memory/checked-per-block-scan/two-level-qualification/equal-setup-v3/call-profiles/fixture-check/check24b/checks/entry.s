
/private/tmp/mech-corrections-1219/workercheck24b/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100007f88 <_mechdeflate_enter_v1>:
100008170:     	ldp	x8, x9, [x28, #0x70]
100008174:     	cmp	x8, x9
100008178:     	b.hs	0x10000818c <_mechdeflate_enter_v1+0x204>
10000817c:     	add	x8, x8, #0x1
100008180:     	stur	x8, [x28, #0x70]
100008184:     	mov	w0, #0x1                ; =1
100008188:     	b	0x10000819c <_mechdeflate_enter_v1+0x214>
10000818c:     	adrp	x1, 0x1017e4000 <_libdeflate_default_malloc_func>
100008190:     	add	x1, x1, #0x110
100008194:     	add	x0, x28, #0x70
100008198:     	bl	0x10123184c <__RNvMNtNtCs7fdMCt8k5K6_8mech_gpu15native_artifact4workNtB2_7LeafIds6refill>
10000819c:     	tbz	w0, #0x0, 0x1000081c0 <_mechdeflate_enter_v1+0x238>
1000081a0:     	ldp	x10, x9, [sp, #0x10]
1000081a4:     	cmp	x9, x10
1000081a8:     	b.ls	0x100008248 <_mechdeflate_enter_v1+0x2c0>
