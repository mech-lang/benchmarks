
/private/tmp/mech-corrections-1219/workercheck24f/paired:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100008290 <_mechdeflate_return_lease_v1>:
100008290:     	sub	sp, sp, #0x20
100008294:     	stp	x29, x30, [sp, #0x10]
100008298:     	add	x29, sp, #0x10
10000829c:     	sub	x8, x0, #0x10
1000082a0:     	str	x8, [sp, #0x8]
1000082a4:     	stlurb	wzr, [x0, #0x40]
1000082a8:     	mov	x9, #-0x1               ; =-1
1000082ac:     	ldaddl	x9, x8, [x8]
1000082b0:     	cmp	x8, #0x1
1000082b4:     	b.ne	0x1000082c4 <_mechdeflate_return_lease_v1+0x34>
1000082b8:     	dmb	ishld
1000082bc:     	add	x0, sp, #0x8
1000082c0:     	bl	0x100442afc <__RNvMsn_NtCsgKscDXrlV49_5alloc4syncINtB5_3ArcNtNtNtNtNtCs7fdMCt8k5K6_8mech_gpu15native_artifact7program18compact_invocation8terminal7StorageE9drop_slowBQ_>
1000082c4:     	ldp	x29, x30, [sp, #0x10]
1000082c8:     	add	sp, sp, #0x20
1000082cc:     	ret
1000082d0:     	bl	0x10124b3e0 <__RNvNtCsgDHHaSskbIF_4core9panicking19panic_cannot_unwind>
