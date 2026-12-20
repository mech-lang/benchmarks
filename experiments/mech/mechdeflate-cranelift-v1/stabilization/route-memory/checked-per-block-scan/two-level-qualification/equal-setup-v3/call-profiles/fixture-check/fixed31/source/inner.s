0000000000002180 <_mech_compact_numeric_41845_vector>:
    2180:      	pacibsp
    2184:      	stp	x29, x30, [sp, #-0x10]!
    2188:      	mov	x29, sp
    218c:      	stp	x27, x28, [sp, #-0x10]!
    2190:      	stp	x25, x26, [sp, #-0x10]!
    2194:      	stp	x23, x24, [sp, #-0x10]!
    2198:      	stp	x21, x22, [sp, #-0x10]!
    219c:      	stp	x19, x20, [sp, #-0x10]!
    21a0:      	sub	sp, sp, #0x90
    21a4:      	ldr	x0, [x1, #0x70]
    21a8:      	ldr	x0, [x1, #0x78]
    21ac:      	ldr	x11, [x1]
    21b0:      	ldr	x8, [x1, #0x8]
    21b4:      	stur	x8, [sp, #0x88]
    21b8:      	ldr	x3, [x1, #0x10]
    21bc:      	ldr	x4, [x1, #0x18]
    21c0:      	ldr	x6, [x1, #0x20]
    21c4:      	stur	x6, [sp, #0x80]
    21c8:      	ldr	x0, [x1, #0x28]
    21cc:      	stur	x0, [sp, #0x78]
    21d0:      	ldr	x7, [x1, #0x30]
    21d4:      	ldr	x8, [x1, #0x38]
    21d8:      	ldr	x0, [x1, #0x40]
    21dc:      	ldr	x0, [x1, #0x48]
    21e0:      	ldr	x10, [x1, #0x50]
    21e4:      	stur	x10, [sp, #0x70]
    21e8:      	ldr	x0, [x1, #0x58]
    21ec:      	stur	x0, [sp, #0x68]
    21f0:      	ldr	x0, [x1, #0x60]
    21f4:      	ldr	x0, [x1, #0x68]
    21f8:      	ldur	x0, [sp, #0x88]
    21fc:      	cmp	x0, x11
    2200:      	b.lo	0x3444 <_mech_compact_numeric_41845_vector+0x12c4>
    2204:      	sub	x14, x0, x11
    2208:      	cmp	x14, #0x2
    220c:      	cset	x5, hi
    2210:      	stur	x5, [sp, #0x60]
    2214:      	cmp	x14, #0x2
    2218:      	b.hi	0x2228 <_mech_compact_numeric_41845_vector+0xa8>
    221c:      	mov	x23, #0x0               ; =0
    2220:      	ldp	x28, x10, [sp, #0x68]
    2224:      	b	0x33dc <_mech_compact_numeric_41845_vector+0x125c>
    2228:      	mov	x13, #0x0               ; =0
    222c:      	cmp	x0, x11
    2230:      	b.hs	0x2244 <_mech_compact_numeric_41845_vector+0xc4>
    2234:      	ldur	x10, [sp, #0x70]
    2238:      	mov	x23, x13
    223c:      	ldur	x28, [sp, #0x68]
    2240:      	b	0x33dc <_mech_compact_numeric_41845_vector+0x125c>
    2244:      	cmp	x0, x11
    2248:      	b.lo	0x3454 <_mech_compact_numeric_41845_vector+0x12d4>
    224c:      	cmp	x14, #0x8
    2250:      	b.hs	0x27bc <_mech_compact_numeric_41845_vector+0x63c>
    2254:      	cmp	x14, #0x2
    2258:      	b.hi	0x2264 <_mech_compact_numeric_41845_vector+0xe4>
    225c:      	mov	x23, x13
    2260:      	b	0x27ac <_mech_compact_numeric_41845_vector+0x62c>
    2264:      	cmp	x14, #0x4
    2268:      	b.hs	0x22f4 <_mech_compact_numeric_41845_vector+0x174>
    226c:      	mov	x0, #0x1                ; =1
    2270:      	add	x1, x11, #0x1
    2274:      	cmp	x1, x11
    2278:      	b.lo	0x3464 <_mech_compact_numeric_41845_vector+0x12e4>
    227c:      	cmp	x11, x4
    2280:      	b.hs	0x3470 <_mech_compact_numeric_41845_vector+0x12f0>
    2284:      	ldrb	w5, [x3, x11]
    2288:      	cmp	x1, x11
    228c:      	b.lo	0x3484 <_mech_compact_numeric_41845_vector+0x1304>
    2290:      	add	x1, x11, #0x2
    2294:      	add	x6, x11, #0x1
    2298:      	cmp	x1, x6
    229c:      	b.lo	0x3490 <_mech_compact_numeric_41845_vector+0x1310>
    22a0:      	add	x1, x11, #0x1
    22a4:      	cmp	x1, x4
    22a8:      	b.hs	0x349c <_mech_compact_numeric_41845_vector+0x131c>
    22ac:      	add	x1, x11, #0x1
    22b0:      	ldrb	w6, [x3, x1]
    22b4:      	add	x10, x11, #0x2
    22b8:      	cmp	x10, x11
    22bc:      	b.lo	0x34b0 <_mech_compact_numeric_41845_vector+0x1330>
    22c0:      	add	x10, x11, #0x3
    22c4:      	add	x12, x11, #0x2
    22c8:      	cmp	x10, x12
    22cc:      	b.lo	0x34bc <_mech_compact_numeric_41845_vector+0x133c>
    22d0:      	add	x15, x11, #0x2
    22d4:      	cmp	x15, x4
    22d8:      	b.hs	0x34c8 <_mech_compact_numeric_41845_vector+0x1348>
    22dc:      	add	x0, x11, #0x2
    22e0:      	ldrb	w0, [x3, x0]
    22e4:      	lsl	x0, x0, #16
    22e8:      	orr	x0, x0, x6, lsl #8
    22ec:      	orr	x15, x5, x0
    22f0:      	b	0x23bc <_mech_compact_numeric_41845_vector+0x23c>
    22f4:      	mov	x0, #0x1                ; =1
    22f8:      	ldur	x6, [sp, #0x80]
    22fc:      	cmp	x6, #0x1
    2300:      	ldur	x1, [sp, #0x78]
    2304:      	ccmp	x1, x0, #0x4, ne
    2308:      	cset	x1, eq
    230c:      	cmp	x4, #0x4
    2310:      	cset	x5, hs
    2314:      	and	w1, w1, w5
    2318:      	sub	x5, x4, #0x4
    231c:      	cmp	x11, x5
    2320:      	cset	x5, ls
    2324:      	and	w1, w1, w5
    2328:      	uxtb	w1, w1
    232c:      	cbnz	x1, 0x23b8 <_mech_compact_numeric_41845_vector+0x238>
    2330:      	add	x12, x11, #0x1
    2334:      	cmp	x12, x11
    2338:      	b.lo	0x34dc <_mech_compact_numeric_41845_vector+0x135c>
    233c:      	cmp	x11, x4
    2340:      	b.hs	0x34e8 <_mech_compact_numeric_41845_vector+0x1368>
    2344:      	ldrb	w5, [x3, x11]
    2348:      	cmp	x12, x11
    234c:      	b.lo	0x34fc <_mech_compact_numeric_41845_vector+0x137c>
    2350:      	add	x6, x11, #0x2
    2354:      	cmp	x6, x12
    2358:      	b.lo	0x3508 <_mech_compact_numeric_41845_vector+0x1388>
    235c:      	cmp	x12, x4
    2360:      	b.hs	0x3514 <_mech_compact_numeric_41845_vector+0x1394>
    2364:      	ldrb	w12, [x3, x12]
    2368:      	cmp	x6, x11
    236c:      	b.lo	0x3528 <_mech_compact_numeric_41845_vector+0x13a8>
    2370:      	add	x19, x11, #0x3
    2374:      	cmp	x19, x6
    2378:      	b.lo	0x3534 <_mech_compact_numeric_41845_vector+0x13b4>
    237c:      	cmp	x6, x4
    2380:      	b.hs	0x3540 <_mech_compact_numeric_41845_vector+0x13c0>
    2384:      	ldrb	w15, [x3, x6]
    2388:      	cmp	x19, x11
    238c:      	b.lo	0x3554 <_mech_compact_numeric_41845_vector+0x13d4>
    2390:      	add	x1, x11, #0x4
    2394:      	cmp	x1, x19
    2398:      	b.lo	0x3560 <_mech_compact_numeric_41845_vector+0x13e0>
    239c:      	cmp	x19, x4
    23a0:      	b.hs	0x356c <_mech_compact_numeric_41845_vector+0x13ec>
    23a4:      	ldrb	w0, [x3, x19]
    23a8:      	orr	x1, x5, x12, lsl #8
    23ac:      	orr	x0, x15, x0, lsl #8
    23b0:      	orr	x15, x1, x0, lsl #16
    23b4:      	b	0x23bc <_mech_compact_numeric_41845_vector+0x23c>
    23b8:      	ldr	w15, [x3, x11]
    23bc:      	and	x0, x15, #0xffffff
    23c0:      	mov	w1, #0xa7bd             ; =42941
    23c4:      	movk	w1, #0x1e35, lsl #16
    23c8:      	mul	x1, x0, x1
    23cc:      	ubfx	x19, x1, #20, #12
    23d0:      	cmp	x19, x8
    23d4:      	b.hs	0x3580 <_mech_compact_numeric_41845_vector+0x1400>
    23d8:      	mov	x0, #0x1                ; =1
    23dc:      	ubfx	x20, x1, #20, #12
    23e0:      	ldrh	w21, [x7, x20, lsl #1]
    23e4:      	cmp	x21, #0x0
    23e8:      	cset	x12, ne
    23ec:      	ldur	x5, [sp, #0x60]
    23f0:      	and	w12, w12, w5
    23f4:      	tbnz	w12, #0x0, 0x2404 <_mech_compact_numeric_41845_vector+0x284>
    23f8:      	mov	x22, x13
    23fc:      	mov	x26, x15
    2400:      	b	0x26b4 <_mech_compact_numeric_41845_vector+0x534>
    2404:      	cmp	x14, #0x4
    2408:      	b.lo	0x2514 <_mech_compact_numeric_41845_vector+0x394>
    240c:      	ldur	x6, [sp, #0x80]
    2410:      	cmp	x6, #0x1
    2414:      	ldur	x9, [sp, #0x78]
    2418:      	ccmp	x9, x0, #0x4, ne
    241c:      	cset	x1, eq
    2420:      	cmp	x4, #0x4
    2424:      	cset	x5, hs
    2428:      	and	w1, w1, w5
    242c:      	sub	x5, x21, #0x1
    2430:      	sub	x6, x4, #0x4
    2434:      	cmp	x5, x6
    2438:      	cset	x5, ls
    243c:      	and	w1, w1, w5
    2440:      	uxtb	w1, w1
    2444:      	cbnz	x1, 0x2500 <_mech_compact_numeric_41845_vector+0x380>
    2448:      	sub	x1, x21, #0x1
    244c:      	cmp	x21, x1
    2450:      	b.lo	0x3594 <_mech_compact_numeric_41845_vector+0x1414>
    2454:      	sub	x5, x21, #0x1
    2458:      	cmp	x5, x4
    245c:      	b.hs	0x35a0 <_mech_compact_numeric_41845_vector+0x1420>
    2460:      	sub	x5, x21, #0x1
    2464:      	ldrb	w12, [x3, x5]
    2468:      	cmp	x21, x1
    246c:      	b.lo	0x35b4 <_mech_compact_numeric_41845_vector+0x1434>
    2470:      	add	x1, x21, #0x1
    2474:      	cmp	x1, x21
    2478:      	b.lo	0x35c0 <_mech_compact_numeric_41845_vector+0x1440>
    247c:      	cmp	x21, x4
    2480:      	b.hs	0x35cc <_mech_compact_numeric_41845_vector+0x144c>
    2484:      	ldrb	w5, [x3, x21]
    2488:      	add	x1, x21, #0x1
    248c:      	sub	x6, x21, #0x1
    2490:      	cmp	x1, x6
    2494:      	b.lo	0x35e0 <_mech_compact_numeric_41845_vector+0x1460>
    2498:      	add	x6, x21, #0x2
    249c:      	add	x10, x21, #0x1
    24a0:      	cmp	x6, x10
    24a4:      	b.lo	0x35ec <_mech_compact_numeric_41845_vector+0x146c>
    24a8:      	add	x10, x21, #0x1
    24ac:      	cmp	x10, x4
    24b0:      	b.hs	0x35f8 <_mech_compact_numeric_41845_vector+0x1478>
    24b4:      	add	x1, x21, #0x1
    24b8:      	ldrb	w6, [x3, x1]
    24bc:      	add	x1, x21, #0x2
    24c0:      	sub	x10, x21, #0x1
    24c4:      	cmp	x1, x10
    24c8:      	b.lo	0x360c <_mech_compact_numeric_41845_vector+0x148c>
    24cc:      	add	x1, x21, #0x3
    24d0:      	add	x10, x21, #0x2
    24d4:      	cmp	x1, x10
    24d8:      	b.lo	0x3618 <_mech_compact_numeric_41845_vector+0x1498>
    24dc:      	add	x1, x21, #0x2
    24e0:      	cmp	x1, x4
    24e4:      	b.hs	0x3624 <_mech_compact_numeric_41845_vector+0x14a4>
    24e8:      	add	x1, x21, #0x2
    24ec:      	ldrb	w1, [x3, x1]
    24f0:      	orr	x5, x12, x5, lsl #8
    24f4:      	orr	x1, x6, x1, lsl #8
    24f8:      	orr	x1, x5, x1, lsl #16
    24fc:      	b	0x2508 <_mech_compact_numeric_41845_vector+0x388>
    2500:      	sub	x1, x21, #0x1
    2504:      	ldr	w1, [x3, x1]
    2508:      	mov	x5, #0x4                ; =4
    250c:      	mov	x26, x15
    2510:      	b	0x2584 <_mech_compact_numeric_41845_vector+0x404>
    2514:      	sub	x6, x21, #0x1
    2518:      	cmp	x21, x6
    251c:      	b.lo	0x3638 <_mech_compact_numeric_41845_vector+0x14b8>
    2520:      	sub	x1, x21, #0x1
    2524:      	cmp	x1, x4
    2528:      	b.hs	0x3644 <_mech_compact_numeric_41845_vector+0x14c4>
    252c:      	ldrb	w5, [x3, x1]
    2530:      	cmp	x21, x6
    2534:      	b.lo	0x3658 <_mech_compact_numeric_41845_vector+0x14d8>
    2538:      	add	x22, x21, #0x1
    253c:      	cmp	x22, x21
    2540:      	b.lo	0x3664 <_mech_compact_numeric_41845_vector+0x14e4>
    2544:      	cmp	x21, x4
    2548:      	b.hs	0x3670 <_mech_compact_numeric_41845_vector+0x14f0>
    254c:      	ldrb	w12, [x3, x21]
    2550:      	cmp	x22, x6
    2554:      	b.lo	0x3684 <_mech_compact_numeric_41845_vector+0x1504>
    2558:      	add	x1, x21, #0x2
    255c:      	cmp	x1, x22
    2560:      	b.lo	0x3690 <_mech_compact_numeric_41845_vector+0x1510>
    2564:      	cmp	x22, x4
    2568:      	b.hs	0x369c <_mech_compact_numeric_41845_vector+0x151c>
    256c:      	ldrb	w1, [x3, x22]
    2570:      	lsl	x1, x1, #16
    2574:      	orr	x1, x1, x12, lsl #8
    2578:      	orr	x1, x5, x1
    257c:      	mov	x5, x14
    2580:      	mov	x26, x15
    2584:      	eor	x1, x1, x26
    2588:      	and	x6, x1, #0xffffff
    258c:      	cmp	x6, #0x0
    2590:      	b.eq	0x259c <_mech_compact_numeric_41845_vector+0x41c>
    2594:      	mov	x22, x13
    2598:      	b	0x26b4 <_mech_compact_numeric_41845_vector+0x534>
    259c:      	rbit	x1, x1
    25a0:      	clz	x1, x1
    25a4:      	lsr	x22, x1, #3
    25a8:      	cmp	x5, x22
    25ac:      	b.hs	0x25b4 <_mech_compact_numeric_41845_vector+0x434>
    25b0:      	mov	x22, x5
    25b4:      	cmp	x22, x5
    25b8:      	ccmp	x22, x14, #0x2, eq
    25bc:      	b.hs	0x26b4 <_mech_compact_numeric_41845_vector+0x534>
    25c0:      	add	x1, x11, x14
    25c4:      	cmp	x1, x11
    25c8:      	b.lo	0x36b0 <_mech_compact_numeric_41845_vector+0x1530>
    25cc:      	sub	x23, x21, #0x1
    25d0:      	cmp	x1, x4
    25d4:      	ccmp	x23, x11, #0x2, ls
    25d8:      	b.hs	0x36bc <_mech_compact_numeric_41845_vector+0x153c>
    25dc:      	add	x1, x22, #0x8
    25e0:      	cmp	x1, x22
    25e4:      	b.lo	0x36cc <_mech_compact_numeric_41845_vector+0x154c>
    25e8:      	cmp	x1, x14
    25ec:      	b.ls	0x265c <_mech_compact_numeric_41845_vector+0x4dc>
    25f0:      	mov	x6, x11
    25f4:      	cmp	x22, x14
    25f8:      	b.hs	0x264c <_mech_compact_numeric_41845_vector+0x4cc>
    25fc:      	add	x1, x11, x22
    2600:      	cmp	x1, x4
    2604:      	b.lo	0x2610 <_mech_compact_numeric_41845_vector+0x490>
    2608:      	mov	x5, x13
    260c:      	b	0x2620 <_mech_compact_numeric_41845_vector+0x4a0>
    2610:      	add	x5, x1, #0x1
    2614:      	cmp	x5, x1
    2618:      	b.lo	0x36d8 <_mech_compact_numeric_41845_vector+0x1558>
    261c:      	ldrb	w5, [x3, x1]
    2620:      	add	x10, x23, x22
    2624:      	cmp	x10, x4
    2628:      	b.lo	0x2634 <_mech_compact_numeric_41845_vector+0x4b4>
    262c:      	mov	x1, x13
    2630:      	b	0x2644 <_mech_compact_numeric_41845_vector+0x4c4>
    2634:      	add	x1, x22, x21
    2638:      	cmp	x1, x10
    263c:      	b.lo	0x36e4 <_mech_compact_numeric_41845_vector+0x1564>
    2640:      	ldrb	w1, [x3, x10]
    2644:      	cmp	x5, x1
    2648:      	b.eq	0x2654 <_mech_compact_numeric_41845_vector+0x4d4>
    264c:      	mov	x11, x6
    2650:      	b	0x26b4 <_mech_compact_numeric_41845_vector+0x534>
    2654:      	add	x22, x22, #0x1
    2658:      	b	0x25f4 <_mech_compact_numeric_41845_vector+0x474>
    265c:      	add	x1, x11, x22
    2660:      	sub	x5, x4, #0x7
    2664:      	cmp	x4, #0x6
    2668:      	csel	x6, x5, x13, hi
    266c:      	cmp	x1, x6
    2670:      	b.lo	0x267c <_mech_compact_numeric_41845_vector+0x4fc>
    2674:      	mov	x5, x13
    2678:      	b	0x2680 <_mech_compact_numeric_41845_vector+0x500>
    267c:      	ldr	x5, [x3, x1]
    2680:      	add	x10, x23, x22
    2684:      	cmp	x10, x6
    2688:      	b.lo	0x2694 <_mech_compact_numeric_41845_vector+0x514>
    268c:      	mov	x1, x13
    2690:      	b	0x2698 <_mech_compact_numeric_41845_vector+0x518>
    2694:      	ldr	x1, [x3, x10]
    2698:      	eor	x1, x1, x5
    269c:      	cmp	x1, #0x0
    26a0:      	b.eq	0x27b4 <_mech_compact_numeric_41845_vector+0x634>
    26a4:      	rbit	x1, x1
    26a8:      	clz	x1, x1
    26ac:      	lsr	x1, x1, #3
    26b0:      	add	x22, x22, x1
    26b4:      	cmp	x22, #0x0
    26b8:      	b.ne	0x26c4 <_mech_compact_numeric_41845_vector+0x544>
    26bc:      	mov	x23, #0x7ff             ; =2047
    26c0:      	b	0x272c <_mech_compact_numeric_41845_vector+0x5ac>
    26c4:      	add	x1, x11, #0x1
    26c8:      	cmp	x1, x11
    26cc:      	b.lo	0x36f0 <_mech_compact_numeric_41845_vector+0x1570>
    26d0:      	ldur	x10, [sp, #0x68]
    26d4:      	cmp	x22, x10
    26d8:      	b.hs	0x36fc <_mech_compact_numeric_41845_vector+0x157c>
    26dc:      	ldur	x1, [sp, #0x70]
    26e0:      	ldrh	w5, [x1, x22, lsl #1]
    26e4:      	mov	x14, #0x3e              ; =62
    26e8:      	add	x12, x11, #0x1
    26ec:      	sub	x12, x12, x21
    26f0:      	sub	x1, x12, #0x1
    26f4:      	orr	x1, x1, #0x3
    26f8:      	clz	x1, x1
    26fc:      	sub	x6, x14, x1
    2700:      	cmp	x5, x6
    2704:      	b.lo	0x271c <_mech_compact_numeric_41845_vector+0x59c>
    2708:      	sub	x13, x14, x1
    270c:      	cmp	x5, x13
    2710:      	b.lo	0x3710 <_mech_compact_numeric_41845_vector+0x1590>
    2714:      	sub	x0, x1, #0x3e
    2718:      	add	x13, x5, x0
    271c:      	mov	x0, #0x7ff              ; =2047
    2720:      	sub	x0, x0, x12
    2724:      	orr	x0, x0, x22, lsl #11
    2728:      	orr	x23, x0, x13, lsl #32
    272c:      	cmp	x21, #0x0
    2730:      	b.eq	0x2744 <_mech_compact_numeric_41845_vector+0x5c4>
    2734:      	mov	x0, #0x7ff              ; =2047
    2738:      	cmp	x23, #0x7fe
    273c:      	b.hi	0x2744 <_mech_compact_numeric_41845_vector+0x5c4>
    2740:      	mov	x23, x0
    2744:      	cmp	x19, x8
    2748:      	b.hs	0x371c <_mech_compact_numeric_41845_vector+0x159c>
    274c:      	add	w5, w11, #0x1
    2750:      	strh	w5, [x7, x20, lsl #1]
    2754:      	and	x12, x15, #0xffffffffff
    2758:      	mov	x13, #0x7c15            ; =31765
    275c:      	movk	x13, #0x7f4a, lsl #16
    2760:      	movk	x13, #0x79b9, lsl #32
    2764:      	movk	x13, #0x9e37, lsl #48
    2768:      	mul	x12, x12, x13
    276c:      	lsr	x12, x12, #52
    2770:      	add	x13, x12, #0x1, lsl #12 ; =0x1000
    2774:      	cmp	x13, x8
    2778:      	b.hs	0x3730 <_mech_compact_numeric_41845_vector+0x15b0>
    277c:      	add	w14, w11, #0x1
    2780:      	add	x15, x12, #0x1, lsl #12 ; =0x1000
    2784:      	strh	w14, [x7, x15, lsl #1]
    2788:      	lsr	x0, x23, #32
    278c:      	cmp	x0, #0x0
    2790:      	b.ne	0x27ac <_mech_compact_numeric_41845_vector+0x62c>
    2794:      	and	x0, x26, #0xff
    2798:      	add	x0, x0, x0
    279c:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    27a0:      	ldrh	w1, [x7, x0]
    27a4:      	add	w1, w1, #0x1
    27a8:      	strh	w1, [x7, x0]
    27ac:      	ldp	x28, x10, [sp, #0x68]
    27b0:      	b	0x33dc <_mech_compact_numeric_41845_vector+0x125c>
    27b4:      	add	x22, x22, #0x8
    27b8:      	b	0x25dc <_mech_compact_numeric_41845_vector+0x45c>
    27bc:      	cmp	x14, #0x102
    27c0:      	b.ls	0x27c8 <_mech_compact_numeric_41845_vector+0x648>
    27c4:      	mov	x14, #0x102             ; =258
    27c8:      	mov	x0, #0x1                ; =1
    27cc:      	ldur	x6, [sp, #0x80]
    27d0:      	cmp	x6, #0x1
    27d4:      	ldur	x9, [sp, #0x78]
    27d8:      	ccmp	x9, x0, #0x4, ne
    27dc:      	cset	x1, eq
    27e0:      	cmp	x4, #0x8
    27e4:      	cset	x5, hs
    27e8:      	and	w24, w1, w5
    27ec:      	sub	x25, x4, #0x8
    27f0:      	cmp	x11, x25
    27f4:      	cset	x1, ls
    27f8:      	and	w1, w24, w1
    27fc:      	uxtb	w1, w1
    2800:      	cbnz	x1, 0x295c <_mech_compact_numeric_41845_vector+0x7dc>
    2804:      	add	x6, x11, #0x1
    2808:      	cmp	x6, x11
    280c:      	b.lo	0x3744 <_mech_compact_numeric_41845_vector+0x15c4>
    2810:      	cmp	x11, x4
    2814:      	b.hs	0x3750 <_mech_compact_numeric_41845_vector+0x15d0>
    2818:      	ldrb	w15, [x3, x11]
    281c:      	cmp	x6, x11
    2820:      	b.lo	0x3764 <_mech_compact_numeric_41845_vector+0x15e4>
    2824:      	add	x5, x11, #0x2
    2828:      	cmp	x5, x6
    282c:      	b.lo	0x3770 <_mech_compact_numeric_41845_vector+0x15f0>
    2830:      	cmp	x6, x4
    2834:      	b.hs	0x377c <_mech_compact_numeric_41845_vector+0x15fc>
    2838:      	ldrb	w28, [x3, x6]
    283c:      	cmp	x5, x11
    2840:      	b.lo	0x3790 <_mech_compact_numeric_41845_vector+0x1610>
    2844:      	add	x6, x11, #0x3
    2848:      	cmp	x6, x5
    284c:      	b.lo	0x379c <_mech_compact_numeric_41845_vector+0x161c>
    2850:      	cmp	x5, x4
    2854:      	b.hs	0x37a8 <_mech_compact_numeric_41845_vector+0x1628>
    2858:      	ldrb	w19, [x3, x5]
    285c:      	cmp	x6, x11
    2860:      	b.lo	0x37bc <_mech_compact_numeric_41845_vector+0x163c>
    2864:      	add	x1, x11, #0x4
    2868:      	cmp	x1, x6
    286c:      	b.lo	0x37c8 <_mech_compact_numeric_41845_vector+0x1648>
    2870:      	cmp	x6, x4
    2874:      	b.hs	0x37d4 <_mech_compact_numeric_41845_vector+0x1654>
    2878:      	ldrb	w20, [x3, x6]
    287c:      	add	x5, x11, #0x4
    2880:      	cmp	x5, x11
    2884:      	b.lo	0x37e8 <_mech_compact_numeric_41845_vector+0x1668>
    2888:      	add	x12, x11, #0x5
    288c:      	add	x1, x11, #0x4
    2890:      	cmp	x12, x1
    2894:      	b.lo	0x37f4 <_mech_compact_numeric_41845_vector+0x1674>
    2898:      	add	x1, x11, #0x4
    289c:      	cmp	x1, x4
    28a0:      	b.hs	0x3800 <_mech_compact_numeric_41845_vector+0x1680>
    28a4:      	add	x1, x11, #0x4
    28a8:      	ldrb	w12, [x3, x1]
    28ac:      	add	x1, x11, #0x5
    28b0:      	cmp	x1, x11
    28b4:      	b.lo	0x3814 <_mech_compact_numeric_41845_vector+0x1694>
    28b8:      	add	x1, x11, #0x6
    28bc:      	add	x5, x11, #0x5
    28c0:      	cmp	x1, x5
    28c4:      	b.lo	0x3820 <_mech_compact_numeric_41845_vector+0x16a0>
    28c8:      	add	x1, x11, #0x5
    28cc:      	cmp	x1, x4
    28d0:      	b.hs	0x382c <_mech_compact_numeric_41845_vector+0x16ac>
    28d4:      	add	x1, x11, #0x5
    28d8:      	ldrb	w5, [x3, x1]
    28dc:      	add	x1, x11, #0x6
    28e0:      	cmp	x1, x11
    28e4:      	b.lo	0x3840 <_mech_compact_numeric_41845_vector+0x16c0>
    28e8:      	add	x1, x11, #0x7
    28ec:      	add	x6, x11, #0x6
    28f0:      	cmp	x1, x6
    28f4:      	b.lo	0x384c <_mech_compact_numeric_41845_vector+0x16cc>
    28f8:      	add	x1, x11, #0x6
    28fc:      	cmp	x1, x4
    2900:      	b.hs	0x3858 <_mech_compact_numeric_41845_vector+0x16d8>
    2904:      	add	x1, x11, #0x6
    2908:      	ldrb	w6, [x3, x1]
    290c:      	add	x1, x11, #0x7
    2910:      	cmp	x1, x11
    2914:      	b.lo	0x386c <_mech_compact_numeric_41845_vector+0x16ec>
    2918:      	add	x1, x11, #0x8
    291c:      	add	x21, x11, #0x7
    2920:      	cmp	x1, x21
    2924:      	b.lo	0x3878 <_mech_compact_numeric_41845_vector+0x16f8>
    2928:      	add	x1, x11, #0x7
    292c:      	cmp	x1, x4
    2930:      	b.hs	0x3884 <_mech_compact_numeric_41845_vector+0x1704>
    2934:      	add	x1, x11, #0x7
    2938:      	ldrb	w1, [x3, x1]
    293c:      	orr	x15, x15, x28, lsl #8
    2940:      	orr	x19, x19, x20, lsl #8
    2944:      	orr	x15, x15, x19, lsl #16
    2948:      	orr	x5, x12, x5, lsl #8
    294c:      	orr	x1, x6, x1, lsl #8
    2950:      	orr	x1, x5, x1, lsl #16
    2954:      	orr	x15, x15, x1, lsl #32
    2958:      	b	0x2960 <_mech_compact_numeric_41845_vector+0x7e0>
    295c:      	ldr	x15, [x3, x11]
    2960:      	and	x1, x15, #0xffffff
    2964:      	mov	w5, #0xa7bd             ; =42941
    2968:      	movk	w5, #0x1e35, lsl #16
    296c:      	mul	x1, x1, x5
    2970:      	ubfx	x20, x1, #20, #12
    2974:      	cmp	x20, x8
    2978:      	b.hs	0x3898 <_mech_compact_numeric_41845_vector+0x1718>
    297c:      	ubfx	x19, x1, #20, #12
    2980:      	ldrh	w26, [x7, x19, lsl #1]
    2984:      	cmp	x26, #0x0
    2988:      	b.ne	0x29a0 <_mech_compact_numeric_41845_vector+0x820>
    298c:      	mov	x23, #0x7ff             ; =2047
    2990:      	ldur	x10, [sp, #0x70]
    2994:      	mov	x22, x15
    2998:      	ldur	x28, [sp, #0x68]
    299c:      	b	0x3378 <_mech_compact_numeric_41845_vector+0x11f8>
    29a0:      	and	x1, x15, #0xffffffffff
    29a4:      	mov	x5, #0x7c15             ; =31765
    29a8:      	movk	x5, #0x7f4a, lsl #16
    29ac:      	movk	x5, #0x79b9, lsl #32
    29b0:      	movk	x5, #0x9e37, lsl #48
    29b4:      	mul	x1, x1, x5
    29b8:      	lsr	x1, x1, #52
    29bc:      	add	x5, x1, #0x1, lsl #12   ; =0x1000
    29c0:      	cmp	x5, x8
    29c4:      	b.hs	0x38ac <_mech_compact_numeric_41845_vector+0x172c>
    29c8:      	add	x1, x1, #0x1, lsl #12   ; =0x1000
    29cc:      	ldrh	w21, [x7, x1, lsl #1]
    29d0:      	sub	x1, x26, #0x1
    29d4:      	cmp	x1, x25
    29d8:      	cset	x1, ls
    29dc:      	and	w1, w24, w1
    29e0:      	uxtb	w1, w1
    29e4:      	cbnz	x1, 0x2b74 <_mech_compact_numeric_41845_vector+0x9f4>
    29e8:      	sub	x1, x26, #0x1
    29ec:      	cmp	x26, x1
    29f0:      	b.lo	0x38c0 <_mech_compact_numeric_41845_vector+0x1740>
    29f4:      	sub	x5, x26, #0x1
    29f8:      	cmp	x5, x4
    29fc:      	b.hs	0x38cc <_mech_compact_numeric_41845_vector+0x174c>
    2a00:      	sub	x12, x26, #0x1
    2a04:      	ldrb	w22, [x3, x12]
    2a08:      	cmp	x26, x1
    2a0c:      	b.lo	0x38e0 <_mech_compact_numeric_41845_vector+0x1760>
    2a10:      	add	x1, x26, #0x1
    2a14:      	cmp	x1, x26
    2a18:      	b.lo	0x38ec <_mech_compact_numeric_41845_vector+0x176c>
    2a1c:      	cmp	x26, x4
    2a20:      	b.hs	0x38f8 <_mech_compact_numeric_41845_vector+0x1778>
    2a24:      	ldrb	w27, [x3, x26]
    2a28:      	add	x1, x26, #0x1
    2a2c:      	sub	x5, x26, #0x1
    2a30:      	cmp	x1, x5
    2a34:      	b.lo	0x390c <_mech_compact_numeric_41845_vector+0x178c>
    2a38:      	add	x1, x26, #0x2
    2a3c:      	add	x5, x26, #0x1
    2a40:      	cmp	x1, x5
    2a44:      	b.lo	0x3918 <_mech_compact_numeric_41845_vector+0x1798>
    2a48:      	add	x1, x26, #0x1
    2a4c:      	cmp	x1, x4
    2a50:      	b.hs	0x3924 <_mech_compact_numeric_41845_vector+0x17a4>
    2a54:      	add	x1, x26, #0x1
    2a58:      	ldrb	w23, [x3, x1]
    2a5c:      	add	x1, x26, #0x2
    2a60:      	sub	x5, x26, #0x1
    2a64:      	cmp	x1, x5
    2a68:      	b.lo	0x3938 <_mech_compact_numeric_41845_vector+0x17b8>
    2a6c:      	add	x5, x26, #0x3
    2a70:      	add	x1, x26, #0x2
    2a74:      	cmp	x5, x1
    2a78:      	b.lo	0x3944 <_mech_compact_numeric_41845_vector+0x17c4>
    2a7c:      	add	x1, x26, #0x2
    2a80:      	cmp	x1, x4
    2a84:      	b.hs	0x3950 <_mech_compact_numeric_41845_vector+0x17d0>
    2a88:      	add	x1, x26, #0x2
    2a8c:      	ldrb	w28, [x3, x1]
    2a90:      	sub	x1, x26, #0x1
    2a94:      	cmp	x5, x1
    2a98:      	b.lo	0x3964 <_mech_compact_numeric_41845_vector+0x17e4>
    2a9c:      	add	x6, x26, #0x4
    2aa0:      	cmp	x6, x5
    2aa4:      	b.lo	0x3970 <_mech_compact_numeric_41845_vector+0x17f0>
    2aa8:      	cmp	x5, x4
    2aac:      	b.hs	0x397c <_mech_compact_numeric_41845_vector+0x17fc>
    2ab0:      	ldrb	w12, [x3, x5]
    2ab4:      	add	x1, x26, #0x4
    2ab8:      	sub	x5, x26, #0x1
    2abc:      	cmp	x1, x5
    2ac0:      	b.lo	0x3990 <_mech_compact_numeric_41845_vector+0x1810>
    2ac4:      	add	x1, x26, #0x5
    2ac8:      	add	x5, x26, #0x4
    2acc:      	cmp	x1, x5
    2ad0:      	b.lo	0x399c <_mech_compact_numeric_41845_vector+0x181c>
    2ad4:      	add	x1, x26, #0x4
    2ad8:      	cmp	x1, x4
    2adc:      	b.hs	0x39a8 <_mech_compact_numeric_41845_vector+0x1828>
    2ae0:      	add	x1, x26, #0x4
    2ae4:      	ldrb	w5, [x3, x1]
    2ae8:      	add	x1, x26, #0x5
    2aec:      	sub	x6, x26, #0x1
    2af0:      	cmp	x1, x6
    2af4:      	b.lo	0x39bc <_mech_compact_numeric_41845_vector+0x183c>
    2af8:      	add	x1, x26, #0x6
    2afc:      	add	x6, x26, #0x5
    2b00:      	cmp	x1, x6
    2b04:      	b.lo	0x39c8 <_mech_compact_numeric_41845_vector+0x1848>
    2b08:      	add	x1, x26, #0x5
    2b0c:      	cmp	x1, x4
    2b10:      	b.hs	0x39d4 <_mech_compact_numeric_41845_vector+0x1854>
    2b14:      	add	x1, x26, #0x5
    2b18:      	ldrb	w6, [x3, x1]
    2b1c:      	add	x1, x26, #0x6
    2b20:      	sub	x10, x26, #0x1
    2b24:      	cmp	x1, x10
    2b28:      	b.lo	0x39e8 <_mech_compact_numeric_41845_vector+0x1868>
    2b2c:      	add	x1, x26, #0x7
    2b30:      	add	x10, x26, #0x6
    2b34:      	cmp	x1, x10
    2b38:      	b.lo	0x39f4 <_mech_compact_numeric_41845_vector+0x1874>
    2b3c:      	add	x1, x26, #0x6
    2b40:      	cmp	x1, x4
    2b44:      	b.hs	0x3a00 <_mech_compact_numeric_41845_vector+0x1880>
    2b48:      	add	x10, x26, #0x6
    2b4c:      	ldrb	w1, [x3, x10]
    2b50:      	orr	x22, x22, x27, lsl #8
    2b54:      	orr	x10, x23, x28, lsl #8
    2b58:      	orr	x22, x22, x10, lsl #16
    2b5c:      	orr	x5, x12, x5, lsl #8
    2b60:      	orr	x1, x6, x1, lsl #8
    2b64:      	orr	x1, x5, x1, lsl #16
    2b68:      	orr	x1, x22, x1, lsl #32
    2b6c:      	mov	x22, x15
    2b70:      	b	0x2b80 <_mech_compact_numeric_41845_vector+0xa00>
    2b74:      	sub	x1, x26, #0x1
    2b78:      	ldr	x1, [x3, x1]
    2b7c:      	mov	x22, x15
    2b80:      	eor	x1, x1, x22
    2b84:      	and	x5, x1, #0xffffff
    2b88:      	cmp	x5, #0x0
    2b8c:      	b.eq	0x2b98 <_mech_compact_numeric_41845_vector+0xa18>
    2b90:      	mov	x23, x13
    2b94:      	b	0x2e1c <_mech_compact_numeric_41845_vector+0xc9c>
    2b98:      	rbit	x1, x1
    2b9c:      	clz	x1, x1
    2ba0:      	lsr	x23, x1, #3
    2ba4:      	cmp	x23, #0x8
    2ba8:      	b.ls	0x2bb0 <_mech_compact_numeric_41845_vector+0xa30>
    2bac:      	mov	x23, #0x8               ; =8
    2bb0:      	cmp	x23, #0x8
    2bb4:      	ccmp	x23, x14, #0x2, eq
    2bb8:      	b.hs	0x2e1c <_mech_compact_numeric_41845_vector+0xc9c>
    2bbc:      	add	x1, x11, x14
    2bc0:      	cmp	x1, x11
    2bc4:      	b.lo	0x3a14 <_mech_compact_numeric_41845_vector+0x1894>
    2bc8:      	sub	x5, x26, #0x1
    2bcc:      	cmp	x1, x4
    2bd0:      	ccmp	x5, x11, #0x2, ls
    2bd4:      	b.hs	0x3a20 <_mech_compact_numeric_41845_vector+0x18a0>
    2bd8:      	mov	x1, #0x8                ; =8
    2bdc:      	mov	x5, #-0x9               ; =-9
    2be0:      	cmp	x23, x14
    2be4:      	ccmp	x14, x1, #0x0, ls
    2be8:      	ccmp	x14, x5, #0x2, hs
    2bec:      	b.ls	0x2c78 <_mech_compact_numeric_41845_vector+0xaf8>
    2bf0:      	add	x1, x23, #0x8
    2bf4:      	cmp	x1, x23
    2bf8:      	b.lo	0x3a30 <_mech_compact_numeric_41845_vector+0x18b0>
    2bfc:      	cmp	x1, x14
    2c00:      	b.ls	0x2c10 <_mech_compact_numeric_41845_vector+0xa90>
    2c04:      	mov	x5, x11
    2c08:      	mov	x6, x14
    2c0c:      	b	0x2d88 <_mech_compact_numeric_41845_vector+0xc08>
    2c10:      	add	x1, x11, x23
    2c14:      	sub	x5, x4, #0x7
    2c18:      	cmp	x4, #0x6
    2c1c:      	csel	x6, x5, x13, hi
    2c20:      	cmp	x1, x6
    2c24:      	b.lo	0x2c30 <_mech_compact_numeric_41845_vector+0xab0>
    2c28:      	mov	x5, x13
    2c2c:      	b	0x2c34 <_mech_compact_numeric_41845_vector+0xab4>
    2c30:      	ldr	x5, [x3, x1]
    2c34:      	sub	x1, x26, #0x1
    2c38:      	add	x1, x1, x23
    2c3c:      	cmp	x1, x6
    2c40:      	b.lo	0x2c4c <_mech_compact_numeric_41845_vector+0xacc>
    2c44:      	mov	x1, x13
    2c48:      	b	0x2c50 <_mech_compact_numeric_41845_vector+0xad0>
    2c4c:      	ldr	x1, [x3, x1]
    2c50:      	eor	x5, x1, x5
    2c54:      	cmp	x5, #0x0
    2c58:      	b.eq	0x2c70 <_mech_compact_numeric_41845_vector+0xaf0>
    2c5c:      	rbit	x12, x5
    2c60:      	clz	x1, x12
    2c64:      	lsr	x1, x1, #3
    2c68:      	add	x23, x23, x1
    2c6c:      	b	0x2e1c <_mech_compact_numeric_41845_vector+0xc9c>
    2c70:      	add	x23, x23, #0x8
    2c74:      	b	0x2bf0 <_mech_compact_numeric_41845_vector+0xa70>
    2c78:      	sub	x1, x14, x23
    2c7c:      	cmp	x1, #0x8
    2c80:      	b.lo	0x2d74 <_mech_compact_numeric_41845_vector+0xbf4>
    2c84:      	sub	x1, x26, #0x1
    2c88:      	add	x12, x3, x1
    2c8c:      	ldr	x1, [x12, x23]
    2c90:      	add	x27, x3, x11
    2c94:      	ldr	x5, [x27, x23]
    2c98:      	eor	x5, x1, x5
    2c9c:      	cbnz	x5, 0x2e0c <_mech_compact_numeric_41845_vector+0xc8c>
    2ca0:      	add	x23, x23, #0x8
    2ca4:      	sub	x1, x14, x23
    2ca8:      	cmp	x1, #0x40
    2cac:      	b.lo	0x2d24 <_mech_compact_numeric_41845_vector+0xba4>
    2cb0:      	ldr	q27, [x12, x23]
    2cb4:      	ldr	q28, [x27, x23]
    2cb8:      	add	x1, x12, #0x10
    2cbc:      	ldr	q29, [x1, x23]
    2cc0:      	add	x1, x27, #0x10
    2cc4:      	ldr	q30, [x1, x23]
    2cc8:      	add	x1, x12, #0x20
    2ccc:      	ldr	q31, [x1, x23]
    2cd0:      	add	x1, x27, #0x20
    2cd4:      	ldr	q0, [x1, x23]
    2cd8:      	add	x1, x12, #0x30
    2cdc:      	ldr	q1, [x1, x23]
    2ce0:      	add	x1, x27, #0x30
    2ce4:      	ldr	q2, [x1, x23]
    2ce8:      	eor.16b	v27, v27, v28
    2cec:      	eor.16b	v28, v29, v30
    2cf0:      	orr.16b	v27, v27, v28
    2cf4:      	eor.16b	v28, v31, v0
    2cf8:      	orr.16b	v27, v27, v28
    2cfc:      	eor.16b	v28, v1, v2
    2d00:      	orr.16b	v27, v27, v28
    2d04:      	mov.d	x1, v27[0]
    2d08:      	mov.d	x5, v27[1]
    2d0c:      	orr	x1, x1, x5
    2d10:      	cbnz	x1, 0x2d74 <_mech_compact_numeric_41845_vector+0xbf4>
    2d14:      	add	x23, x23, #0x40
    2d18:      	sub	x1, x14, #0x40
    2d1c:      	cmp	x23, x1
    2d20:      	b.ls	0x2cb0 <_mech_compact_numeric_41845_vector+0xb30>
    2d24:      	sub	x1, x14, x23
    2d28:      	cmp	x1, #0x10
    2d2c:      	b.lo	0x2d74 <_mech_compact_numeric_41845_vector+0xbf4>
    2d30:      	ldr	q0, [x12, x23]
    2d34:      	ldr	q1, [x27, x23]
    2d38:      	eor.16b	v0, v0, v1
    2d3c:      	mov.d	x1, v0[0]
    2d40:      	mov.d	x5, v0[1]
    2d44:      	orr	x6, x1, x5
    2d48:      	cbnz	x6, 0x2d60 <_mech_compact_numeric_41845_vector+0xbe0>
    2d4c:      	add	x23, x23, #0x10
    2d50:      	sub	x1, x14, #0x10
    2d54:      	cmp	x23, x1
    2d58:      	b.ls	0x2d30 <_mech_compact_numeric_41845_vector+0xbb0>
    2d5c:      	b	0x2d74 <_mech_compact_numeric_41845_vector+0xbf4>
    2d60:      	cmp	x1, xzr
    2d64:      	csel	x5, x1, x5, ne
    2d68:      	add	x6, x23, #0x8
    2d6c:      	csel	x23, x23, x6, ne
    2d70:      	b	0x2e0c <_mech_compact_numeric_41845_vector+0xc8c>
    2d74:      	add	x1, x23, #0x8
    2d78:      	cmp	x1, x14
    2d7c:      	b.ls	0x2de0 <_mech_compact_numeric_41845_vector+0xc60>
    2d80:      	mov	x5, x11
    2d84:      	mov	x6, x14
    2d88:      	cmp	x23, x14
    2d8c:      	b.hs	0x2dcc <_mech_compact_numeric_41845_vector+0xc4c>
    2d90:      	add	x1, x11, x23
    2d94:      	cmp	x1, x4
    2d98:      	b.lo	0x2da4 <_mech_compact_numeric_41845_vector+0xc24>
    2d9c:      	mov	x12, x13
    2da0:      	b	0x2da8 <_mech_compact_numeric_41845_vector+0xc28>
    2da4:      	ldrb	w12, [x3, x1]
    2da8:      	sub	x1, x26, #0x1
    2dac:      	add	x1, x1, x23
    2db0:      	cmp	x1, x4
    2db4:      	b.lo	0x2dc0 <_mech_compact_numeric_41845_vector+0xc40>
    2db8:      	mov	x1, x13
    2dbc:      	b	0x2dc4 <_mech_compact_numeric_41845_vector+0xc44>
    2dc0:      	ldrb	w1, [x3, x1]
    2dc4:      	cmp	x12, x1
    2dc8:      	b.eq	0x2dd8 <_mech_compact_numeric_41845_vector+0xc58>
    2dcc:      	mov	x11, x5
    2dd0:      	mov	x14, x6
    2dd4:      	b	0x2e1c <_mech_compact_numeric_41845_vector+0xc9c>
    2dd8:      	add	x23, x23, #0x1
    2ddc:      	b	0x2d88 <_mech_compact_numeric_41845_vector+0xc08>
    2de0:      	add	x12, x3, x11
    2de4:      	ldr	x12, [x12, x23]
    2de8:      	mov	x1, x23
    2dec:      	sub	x5, x26, #0x1
    2df0:      	add	x5, x3, x5
    2df4:      	ldr	x1, [x5, x1]
    2df8:      	eor	x5, x1, x12
    2dfc:      	cmp	x5, #0x0
    2e00:      	b.ne	0x2e0c <_mech_compact_numeric_41845_vector+0xc8c>
    2e04:      	add	x23, x23, #0x8
    2e08:      	b	0x2d74 <_mech_compact_numeric_41845_vector+0xbf4>
    2e0c:      	rbit	x1, x5
    2e10:      	clz	x1, x1
    2e14:      	lsr	x1, x1, #3
    2e18:      	add	x23, x23, x1
    2e1c:      	cmp	x23, #0x0
    2e20:      	b.ne	0x2e30 <_mech_compact_numeric_41845_vector+0xcb0>
    2e24:      	mov	x23, #0x7ff             ; =2047
    2e28:      	ldp	x28, x10, [sp, #0x68]
    2e2c:      	b	0x2ea0 <_mech_compact_numeric_41845_vector+0xd20>
    2e30:      	add	x5, x11, #0x1
    2e34:      	cmp	x5, x11
    2e38:      	b.lo	0x3a3c <_mech_compact_numeric_41845_vector+0x18bc>
    2e3c:      	ldur	x28, [sp, #0x68]
    2e40:      	cmp	x23, x28
    2e44:      	b.hs	0x3a48 <_mech_compact_numeric_41845_vector+0x18c8>
    2e48:      	ldur	x10, [sp, #0x70]
    2e4c:      	ldrh	w6, [x10, x23, lsl #1]
    2e50:      	mov	x1, #0x3e               ; =62
    2e54:      	add	x5, x11, #0x1
    2e58:      	sub	x5, x5, x26
    2e5c:      	sub	x12, x5, #0x1
    2e60:      	orr	x12, x12, #0x3
    2e64:      	clz	x12, x12
    2e68:      	sub	x27, x1, x12
    2e6c:      	cmp	x6, x27
    2e70:      	b.lo	0x2e8c <_mech_compact_numeric_41845_vector+0xd0c>
    2e74:      	sub	x1, x1, x12
    2e78:      	cmp	x6, x1
    2e7c:      	b.lo	0x3a5c <_mech_compact_numeric_41845_vector+0x18dc>
    2e80:      	sub	x1, x12, #0x3e
    2e84:      	add	x6, x6, x1
    2e88:      	b	0x2e90 <_mech_compact_numeric_41845_vector+0xd10>
    2e8c:      	mov	x6, x13
    2e90:      	mov	x1, #0x7ff              ; =2047
    2e94:      	sub	x1, x1, x5
    2e98:      	orr	x1, x1, x23, lsl #11
    2e9c:      	orr	x23, x1, x6, lsl #32
    2ea0:      	cmp	x21, #0x0
    2ea4:      	ccmp	x21, x26, #0x4, ne
    2ea8:      	b.eq	0x3378 <_mech_compact_numeric_41845_vector+0x11f8>
    2eac:      	sub	x1, x21, #0x1
    2eb0:      	cmp	x1, x25
    2eb4:      	cset	x1, ls
    2eb8:      	and	w1, w24, w1
    2ebc:      	uxtb	w1, w1
    2ec0:      	cbnz	x1, 0x304c <_mech_compact_numeric_41845_vector+0xecc>
    2ec4:      	sub	x1, x21, #0x1
    2ec8:      	cmp	x21, x1
    2ecc:      	b.lo	0x3a68 <_mech_compact_numeric_41845_vector+0x18e8>
    2ed0:      	sub	x5, x21, #0x1
    2ed4:      	cmp	x5, x4
    2ed8:      	b.hs	0x3a74 <_mech_compact_numeric_41845_vector+0x18f4>
    2edc:      	sub	x5, x21, #0x1
    2ee0:      	ldrb	w24, [x3, x5]
    2ee4:      	cmp	x21, x1
    2ee8:      	b.lo	0x3a88 <_mech_compact_numeric_41845_vector+0x1908>
    2eec:      	add	x12, x21, #0x1
    2ef0:      	cmp	x12, x21
    2ef4:      	b.lo	0x3a94 <_mech_compact_numeric_41845_vector+0x1914>
    2ef8:      	cmp	x21, x4
    2efc:      	b.hs	0x3aa0 <_mech_compact_numeric_41845_vector+0x1920>
    2f00:      	ldrb	w25, [x3, x21]
    2f04:      	add	x1, x21, #0x1
    2f08:      	sub	x5, x21, #0x1
    2f0c:      	cmp	x1, x5
    2f10:      	b.lo	0x3ab4 <_mech_compact_numeric_41845_vector+0x1934>
    2f14:      	add	x1, x21, #0x2
    2f18:      	add	x5, x21, #0x1
    2f1c:      	cmp	x1, x5
    2f20:      	b.lo	0x3ac0 <_mech_compact_numeric_41845_vector+0x1940>
    2f24:      	add	x1, x21, #0x1
    2f28:      	cmp	x1, x4
    2f2c:      	b.hs	0x3acc <_mech_compact_numeric_41845_vector+0x194c>
    2f30:      	add	x1, x21, #0x1
    2f34:      	ldrb	w26, [x3, x1]
    2f38:      	add	x1, x21, #0x2
    2f3c:      	sub	x5, x21, #0x1
    2f40:      	cmp	x1, x5
    2f44:      	b.lo	0x3ae0 <_mech_compact_numeric_41845_vector+0x1960>
    2f48:      	add	x5, x21, #0x3
    2f4c:      	add	x1, x21, #0x2
    2f50:      	cmp	x5, x1
    2f54:      	b.lo	0x3aec <_mech_compact_numeric_41845_vector+0x196c>
    2f58:      	add	x1, x21, #0x2
    2f5c:      	cmp	x1, x4
    2f60:      	b.hs	0x3af8 <_mech_compact_numeric_41845_vector+0x1978>
    2f64:      	add	x1, x21, #0x2
    2f68:      	ldrb	w27, [x3, x1]
    2f6c:      	sub	x1, x21, #0x1
    2f70:      	cmp	x5, x1
    2f74:      	b.lo	0x3b0c <_mech_compact_numeric_41845_vector+0x198c>
    2f78:      	add	x6, x21, #0x4
    2f7c:      	cmp	x6, x5
    2f80:      	b.lo	0x3b18 <_mech_compact_numeric_41845_vector+0x1998>
    2f84:      	cmp	x5, x4
    2f88:      	b.hs	0x3b24 <_mech_compact_numeric_41845_vector+0x19a4>
    2f8c:      	ldrb	w12, [x3, x5]
    2f90:      	add	x1, x21, #0x4
    2f94:      	sub	x5, x21, #0x1
    2f98:      	cmp	x1, x5
    2f9c:      	b.lo	0x3b38 <_mech_compact_numeric_41845_vector+0x19b8>
    2fa0:      	add	x1, x21, #0x5
    2fa4:      	add	x5, x21, #0x4
    2fa8:      	cmp	x1, x5
    2fac:      	b.lo	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    2fb0:      	add	x1, x21, #0x4
    2fb4:      	cmp	x1, x4
    2fb8:      	b.hs	0x3b50 <_mech_compact_numeric_41845_vector+0x19d0>
    2fbc:      	add	x1, x21, #0x4
    2fc0:      	ldrb	w5, [x3, x1]
    2fc4:      	add	x1, x21, #0x5
    2fc8:      	sub	x6, x21, #0x1
    2fcc:      	cmp	x1, x6
    2fd0:      	b.lo	0x3b64 <_mech_compact_numeric_41845_vector+0x19e4>
    2fd4:      	add	x1, x21, #0x6
    2fd8:      	add	x6, x21, #0x5
    2fdc:      	cmp	x1, x6
    2fe0:      	b.lo	0x3b70 <_mech_compact_numeric_41845_vector+0x19f0>
    2fe4:      	add	x1, x21, #0x5
    2fe8:      	cmp	x1, x4
    2fec:      	b.hs	0x3b7c <_mech_compact_numeric_41845_vector+0x19fc>
    2ff0:      	add	x1, x21, #0x5
    2ff4:      	ldrb	w6, [x3, x1]
    2ff8:      	add	x1, x21, #0x6
    2ffc:      	sub	x9, x21, #0x1
    3000:      	cmp	x1, x9
    3004:      	b.lo	0x3b90 <_mech_compact_numeric_41845_vector+0x1a10>
    3008:      	add	x1, x21, #0x7
    300c:      	add	x9, x21, #0x6
    3010:      	cmp	x1, x9
    3014:      	b.lo	0x3b9c <_mech_compact_numeric_41845_vector+0x1a1c>
    3018:      	add	x1, x21, #0x6
    301c:      	cmp	x1, x4
    3020:      	b.hs	0x3ba8 <_mech_compact_numeric_41845_vector+0x1a28>
    3024:      	add	x9, x21, #0x6
    3028:      	ldrb	w1, [x3, x9]
    302c:      	orr	x24, x24, x25, lsl #8
    3030:      	orr	x9, x26, x27, lsl #8
    3034:      	orr	x24, x24, x9, lsl #16
    3038:      	orr	x5, x12, x5, lsl #8
    303c:      	orr	x1, x6, x1, lsl #8
    3040:      	orr	x1, x5, x1, lsl #16
    3044:      	orr	x1, x24, x1, lsl #32
    3048:      	b	0x3054 <_mech_compact_numeric_41845_vector+0xed4>
    304c:      	sub	x1, x21, #0x1
    3050:      	ldr	x1, [x3, x1]
    3054:      	eor	x1, x1, x22
    3058:      	and	x5, x1, #0xffffff
    305c:      	cmp	x5, #0x0
    3060:      	b.eq	0x306c <_mech_compact_numeric_41845_vector+0xeec>
    3064:      	mov	x24, x13
    3068:      	b	0x32fc <_mech_compact_numeric_41845_vector+0x117c>
    306c:      	rbit	x1, x1
    3070:      	clz	x1, x1
    3074:      	lsr	x24, x1, #3
    3078:      	cmp	x24, #0x8
    307c:      	b.ls	0x3084 <_mech_compact_numeric_41845_vector+0xf04>
    3080:      	mov	x24, #0x8               ; =8
    3084:      	cmp	x24, #0x8
    3088:      	ccmp	x24, x14, #0x2, eq
    308c:      	b.hs	0x32fc <_mech_compact_numeric_41845_vector+0x117c>
    3090:      	add	x1, x11, x14
    3094:      	cmp	x1, x11
    3098:      	b.lo	0x3bbc <_mech_compact_numeric_41845_vector+0x1a3c>
    309c:      	sub	x5, x21, #0x1
    30a0:      	cmp	x1, x4
    30a4:      	ccmp	x5, x11, #0x2, ls
    30a8:      	b.hs	0x3bc8 <_mech_compact_numeric_41845_vector+0x1a48>
    30ac:      	mov	x1, #0x8                ; =8
    30b0:      	mov	x5, #-0x9               ; =-9
    30b4:      	cmp	x24, x14
    30b8:      	ccmp	x14, x1, #0x0, ls
    30bc:      	ccmp	x14, x5, #0x2, hs
    30c0:      	b.ls	0x3148 <_mech_compact_numeric_41845_vector+0xfc8>
    30c4:      	add	x12, x24, #0x8
    30c8:      	cmp	x12, x24
    30cc:      	b.lo	0x3bd8 <_mech_compact_numeric_41845_vector+0x1a58>
    30d0:      	cmp	x12, x14
    30d4:      	b.ls	0x30e0 <_mech_compact_numeric_41845_vector+0xf60>
    30d8:      	mov	x9, x11
    30dc:      	b	0x3254 <_mech_compact_numeric_41845_vector+0x10d4>
    30e0:      	add	x1, x11, x24
    30e4:      	sub	x5, x4, #0x7
    30e8:      	cmp	x4, #0x6
    30ec:      	csel	x6, x5, x13, hi
    30f0:      	cmp	x1, x6
    30f4:      	b.lo	0x3100 <_mech_compact_numeric_41845_vector+0xf80>
    30f8:      	mov	x5, x13
    30fc:      	b	0x3104 <_mech_compact_numeric_41845_vector+0xf84>
    3100:      	ldr	x5, [x3, x1]
    3104:      	sub	x1, x21, #0x1
    3108:      	add	x1, x1, x24
    310c:      	cmp	x1, x6
    3110:      	b.lo	0x311c <_mech_compact_numeric_41845_vector+0xf9c>
    3114:      	mov	x12, x13
    3118:      	b	0x3120 <_mech_compact_numeric_41845_vector+0xfa0>
    311c:      	ldr	x12, [x3, x1]
    3120:      	eor	x5, x12, x5
    3124:      	cmp	x5, #0x0
    3128:      	b.eq	0x3140 <_mech_compact_numeric_41845_vector+0xfc0>
    312c:      	rbit	x12, x5
    3130:      	clz	x12, x12
    3134:      	lsr	x12, x12, #3
    3138:      	add	x24, x24, x12
    313c:      	b	0x32fc <_mech_compact_numeric_41845_vector+0x117c>
    3140:      	add	x24, x24, #0x8
    3144:      	b	0x30c4 <_mech_compact_numeric_41845_vector+0xf44>
    3148:      	sub	x1, x14, x24
    314c:      	cmp	x1, #0x8
    3150:      	b.lo	0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    3154:      	sub	x1, x21, #0x1
    3158:      	add	x12, x3, x1
    315c:      	ldr	x1, [x12, x24]
    3160:      	add	x25, x3, x11
    3164:      	ldr	x5, [x25, x24]
    3168:      	eor	x5, x1, x5
    316c:      	cbnz	x5, 0x32ec <_mech_compact_numeric_41845_vector+0x116c>
    3170:      	add	x24, x24, #0x8
    3174:      	sub	x1, x14, x24
    3178:      	cmp	x1, #0x40
    317c:      	b.lo	0x31f4 <_mech_compact_numeric_41845_vector+0x1074>
    3180:      	ldr	q25, [x12, x24]
    3184:      	ldr	q26, [x25, x24]
    3188:      	add	x1, x12, #0x10
    318c:      	ldr	q27, [x1, x24]
    3190:      	add	x1, x25, #0x10
    3194:      	ldr	q28, [x1, x24]
    3198:      	add	x1, x12, #0x20
    319c:      	ldr	q29, [x1, x24]
    31a0:      	add	x1, x25, #0x20
    31a4:      	ldr	q30, [x1, x24]
    31a8:      	add	x1, x12, #0x30
    31ac:      	ldr	q31, [x1, x24]
    31b0:      	add	x1, x25, #0x30
    31b4:      	ldr	q0, [x1, x24]
    31b8:      	eor.16b	v25, v25, v26
    31bc:      	eor.16b	v26, v27, v28
    31c0:      	orr.16b	v25, v25, v26
    31c4:      	eor.16b	v26, v29, v30
    31c8:      	orr.16b	v25, v25, v26
    31cc:      	eor.16b	v26, v31, v0
    31d0:      	orr.16b	v25, v25, v26
    31d4:      	mov.d	x1, v25[0]
    31d8:      	mov.d	x5, v25[1]
    31dc:      	orr	x1, x1, x5
    31e0:      	cbnz	x1, 0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    31e4:      	add	x24, x24, #0x40
    31e8:      	sub	x1, x14, #0x40
    31ec:      	cmp	x24, x1
    31f0:      	b.ls	0x3180 <_mech_compact_numeric_41845_vector+0x1000>
    31f4:      	sub	x1, x14, x24
    31f8:      	cmp	x1, #0x10
    31fc:      	b.lo	0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    3200:      	ldr	q0, [x12, x24]
    3204:      	ldr	q1, [x25, x24]
    3208:      	eor.16b	v0, v0, v1
    320c:      	mov.d	x1, v0[0]
    3210:      	mov.d	x5, v0[1]
    3214:      	orr	x6, x1, x5
    3218:      	cbnz	x6, 0x3230 <_mech_compact_numeric_41845_vector+0x10b0>
    321c:      	add	x24, x24, #0x10
    3220:      	sub	x1, x14, #0x10
    3224:      	cmp	x24, x1
    3228:      	b.ls	0x3200 <_mech_compact_numeric_41845_vector+0x1080>
    322c:      	b	0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    3230:      	cmp	x1, xzr
    3234:      	csel	x5, x1, x5, ne
    3238:      	add	x6, x24, #0x8
    323c:      	csel	x24, x24, x6, ne
    3240:      	b	0x32ec <_mech_compact_numeric_41845_vector+0x116c>
    3244:      	add	x1, x24, #0x8
    3248:      	cmp	x1, x14
    324c:      	b.ls	0x32c0 <_mech_compact_numeric_41845_vector+0x1140>
    3250:      	mov	x9, x11
    3254:      	cmp	x24, x14
    3258:      	b.hs	0x32b0 <_mech_compact_numeric_41845_vector+0x1130>
    325c:      	add	x1, x11, x24
    3260:      	cmp	x1, x4
    3264:      	b.lo	0x3270 <_mech_compact_numeric_41845_vector+0x10f0>
    3268:      	mov	x5, x13
    326c:      	b	0x3280 <_mech_compact_numeric_41845_vector+0x1100>
    3270:      	add	x5, x1, #0x1
    3274:      	cmp	x5, x1
    3278:      	b.lo	0x3be4 <_mech_compact_numeric_41845_vector+0x1a64>
    327c:      	ldrb	w5, [x3, x1]
    3280:      	sub	x1, x21, #0x1
    3284:      	add	x1, x1, x24
    3288:      	cmp	x1, x4
    328c:      	b.lo	0x3298 <_mech_compact_numeric_41845_vector+0x1118>
    3290:      	mov	x1, x13
    3294:      	b	0x32a8 <_mech_compact_numeric_41845_vector+0x1128>
    3298:      	add	x6, x24, x21
    329c:      	cmp	x6, x1
    32a0:      	b.lo	0x3bf0 <_mech_compact_numeric_41845_vector+0x1a70>
    32a4:      	ldrb	w1, [x3, x1]
    32a8:      	cmp	x5, x1
    32ac:      	b.eq	0x32b8 <_mech_compact_numeric_41845_vector+0x1138>
    32b0:      	mov	x11, x9
    32b4:      	b	0x32fc <_mech_compact_numeric_41845_vector+0x117c>
    32b8:      	add	x24, x24, #0x1
    32bc:      	b	0x3254 <_mech_compact_numeric_41845_vector+0x10d4>
    32c0:      	add	x1, x3, x11
    32c4:      	ldr	x5, [x1, x24]
    32c8:      	mov	x6, x24
    32cc:      	sub	x1, x21, #0x1
    32d0:      	add	x1, x3, x1
    32d4:      	ldr	x1, [x1, x6]
    32d8:      	eor	x5, x1, x5
    32dc:      	cmp	x5, #0x0
    32e0:      	b.ne	0x32ec <_mech_compact_numeric_41845_vector+0x116c>
    32e4:      	add	x24, x24, #0x8
    32e8:      	b	0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    32ec:      	rbit	x1, x5
    32f0:      	clz	x1, x1
    32f4:      	lsr	x1, x1, #3
    32f8:      	add	x24, x24, x1
    32fc:      	cmp	x24, #0x0
    3300:      	b.ne	0x330c <_mech_compact_numeric_41845_vector+0x118c>
    3304:      	mov	x0, #0x7ff              ; =2047
    3308:      	b	0x336c <_mech_compact_numeric_41845_vector+0x11ec>
    330c:      	add	x9, x11, #0x1
    3310:      	cmp	x9, x11
    3314:      	b.lo	0x3bfc <_mech_compact_numeric_41845_vector+0x1a7c>
    3318:      	cmp	x24, x28
    331c:      	b.hs	0x3c08 <_mech_compact_numeric_41845_vector+0x1a88>
    3320:      	ldrh	w6, [x10, x24, lsl #1]
    3324:      	mov	x1, #0x3e               ; =62
    3328:      	add	x5, x11, #0x1
    332c:      	sub	x5, x5, x21
    3330:      	sub	x9, x5, #0x1
    3334:      	orr	x9, x9, #0x3
    3338:      	clz	x12, x9
    333c:      	sub	x9, x1, x12
    3340:      	cmp	x6, x9
    3344:      	b.lo	0x335c <_mech_compact_numeric_41845_vector+0x11dc>
    3348:      	sub	x1, x1, x12
    334c:      	cmp	x6, x1
    3350:      	b.lo	0x3c1c <_mech_compact_numeric_41845_vector+0x1a9c>
    3354:      	sub	x0, x12, #0x3e
    3358:      	add	x13, x6, x0
    335c:      	mov	x0, #0x7ff              ; =2047
    3360:      	sub	x0, x0, x5
    3364:      	orr	x0, x0, x24, lsl #11
    3368:      	orr	x0, x0, x13, lsl #32
    336c:      	cmp	x23, x0
    3370:      	b.hs	0x3378 <_mech_compact_numeric_41845_vector+0x11f8>
    3374:      	mov	x23, x0
    3378:      	cmp	x20, x8
    337c:      	b.hs	0x3c28 <_mech_compact_numeric_41845_vector+0x1aa8>
    3380:      	add	w6, w11, #0x1
    3384:      	strh	w6, [x7, x19, lsl #1]
    3388:      	and	x12, x15, #0xffffffffff
    338c:      	mov	x13, #0x7c15            ; =31765
    3390:      	movk	x13, #0x7f4a, lsl #16
    3394:      	movk	x13, #0x79b9, lsl #32
    3398:      	movk	x13, #0x9e37, lsl #48
    339c:      	mul	x12, x12, x13
    33a0:      	lsr	x12, x12, #52
    33a4:      	add	x12, x12, #0x1, lsl #12 ; =0x1000
    33a8:      	cmp	x12, x8
    33ac:      	b.hs	0x3c3c <_mech_compact_numeric_41845_vector+0x1abc>
    33b0:      	add	w0, w11, #0x1
    33b4:      	strh	w0, [x7, x12, lsl #1]
    33b8:      	lsr	x0, x23, #32
    33bc:      	cmp	x0, #0x0
    33c0:      	b.ne	0x33dc <_mech_compact_numeric_41845_vector+0x125c>
    33c4:      	and	x0, x22, #0xff
    33c8:      	add	x0, x0, x0
    33cc:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    33d0:      	ldrh	w1, [x7, x0]
    33d4:      	add	w1, w1, #0x1
    33d8:      	strh	w1, [x7, x0]
    33dc:      	lsr	x0, x23, #32
    33e0:      	mov	x1, #0x0                ; =0
    33e4:      	cmp	x0, #0x0
    33e8:      	cset	x0, eq
    33ec:      	ldur	x5, [sp, #0x60]
    33f0:      	and	w5, w5, w0
    33f4:      	mov	x0, #0x1                ; =1
    33f8:      	tbnz	w5, #0x0, 0x342c <_mech_compact_numeric_41845_vector+0x12ac>
    33fc:      	str	x23, [x2, #0x28]
    3400:      	str	x11, [x2, #0x30]
    3404:      	mov	x0, x1
    3408:      	add	sp, sp, #0x90
    340c:      	ldp	x19, x20, [sp], #0x10
    3410:      	ldp	x21, x22, [sp], #0x10
    3414:      	ldp	x23, x24, [sp], #0x10
    3418:      	ldp	x25, x26, [sp], #0x10
    341c:      	ldp	x27, x28, [sp], #0x10
    3420:      	ldp	x29, x30, [sp], #0x10
    3424:      	autibsp
    3428:      	ret
    342c:      	add	x9, x11, #0x1
    3430:      	cmp	x9, x11
    3434:      	b.lo	0x3c50 <_mech_compact_numeric_41845_vector+0x1ad0>
    3438:      	add	x11, x11, #0x1
    343c:      	stp	x28, x10, [sp, #0x68]
    3440:      	b	0x21f8 <_mech_compact_numeric_41845_vector+0x78>
    3444:      	mov	x0, #0xa37f             ; =41855
    3448:      	str	x0, [x2]
    344c:      	mov	x0, #0x1                ; =1
    3450:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3454:      	mov	x9, #0xa38d             ; =41869
    3458:      	str	x9, [x2]
    345c:      	mov	x0, #0x1                ; =1
    3460:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3464:      	mov	x1, #0xa744             ; =42820
    3468:      	str	x1, [x2]
    346c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3470:      	mov	x0, #0xa745             ; =42821
    3474:      	str	x0, [x2]
    3478:      	mov	w0, #0x9301             ; =37633
    347c:      	movk	w0, #0x1, lsl #16
    3480:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3484:      	mov	x1, #0xa747             ; =42823
    3488:      	str	x1, [x2]
    348c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3490:      	mov	x1, #0xa748             ; =42824
    3494:      	str	x1, [x2]
    3498:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    349c:      	mov	x0, #0xa749             ; =42825
    34a0:      	str	x0, [x2]
    34a4:      	mov	w0, #0x9301             ; =37633
    34a8:      	movk	w0, #0x1, lsl #16
    34ac:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34b0:      	mov	x5, #0xa74c             ; =42828
    34b4:      	str	x5, [x2]
    34b8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34bc:      	mov	x10, #0xa74d            ; =42829
    34c0:      	str	x10, [x2]
    34c4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34c8:      	mov	x0, #0xa74e             ; =42830
    34cc:      	str	x0, [x2]
    34d0:      	mov	w0, #0x9301             ; =37633
    34d4:      	movk	w0, #0x1, lsl #16
    34d8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34dc:      	mov	x1, #0xa72a             ; =42794
    34e0:      	str	x1, [x2]
    34e4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34e8:      	mov	x0, #0xa72b             ; =42795
    34ec:      	str	x0, [x2]
    34f0:      	mov	w0, #0x9301             ; =37633
    34f4:      	movk	w0, #0x1, lsl #16
    34f8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    34fc:      	mov	x1, #0xa72d             ; =42797
    3500:      	str	x1, [x2]
    3504:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3508:      	mov	x1, #0xa72e             ; =42798
    350c:      	str	x1, [x2]
    3510:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3514:      	mov	x0, #0xa72f             ; =42799
    3518:      	str	x0, [x2]
    351c:      	mov	w0, #0x9301             ; =37633
    3520:      	movk	w0, #0x1, lsl #16
    3524:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3528:      	mov	x1, #0xa733             ; =42803
    352c:      	str	x1, [x2]
    3530:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3534:      	mov	x5, #0xa734             ; =42804
    3538:      	str	x5, [x2]
    353c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3540:      	mov	x11, #0xa735            ; =42805
    3544:      	str	x11, [x2]
    3548:      	mov	w0, #0x9301             ; =37633
    354c:      	movk	w0, #0x1, lsl #16
    3550:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3554:      	mov	x1, #0xa737             ; =42807
    3558:      	str	x1, [x2]
    355c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3560:      	mov	x1, #0xa738             ; =42808
    3564:      	str	x1, [x2]
    3568:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    356c:      	mov	x0, #0xa739             ; =42809
    3570:      	str	x0, [x2]
    3574:      	mov	w0, #0x9301             ; =37633
    3578:      	movk	w0, #0x1, lsl #16
    357c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3580:      	mov	x0, #0xa761             ; =42849
    3584:      	str	x0, [x2]
    3588:      	mov	w0, #0x9301             ; =37633
    358c:      	movk	w0, #0x1, lsl #16
    3590:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3594:      	mov	x1, #0xa7c4             ; =42948
    3598:      	str	x1, [x2]
    359c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35a0:      	mov	x0, #0xa7c5             ; =42949
    35a4:      	str	x0, [x2]
    35a8:      	mov	w0, #0x9301             ; =37633
    35ac:      	movk	w0, #0x1, lsl #16
    35b0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35b4:      	mov	x1, #0xa7c7             ; =42951
    35b8:      	str	x1, [x2]
    35bc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35c0:      	mov	x1, #0xa7c8             ; =42952
    35c4:      	str	x1, [x2]
    35c8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35cc:      	mov	x0, #0xa7c9             ; =42953
    35d0:      	str	x0, [x2]
    35d4:      	mov	w0, #0x9301             ; =37633
    35d8:      	movk	w0, #0x1, lsl #16
    35dc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35e0:      	mov	x1, #0xa7cd             ; =42957
    35e4:      	str	x1, [x2]
    35e8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35ec:      	mov	x5, #0xa7ce             ; =42958
    35f0:      	str	x5, [x2]
    35f4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    35f8:      	mov	x11, #0xa7cf            ; =42959
    35fc:      	str	x11, [x2]
    3600:      	mov	w0, #0x9301             ; =37633
    3604:      	movk	w0, #0x1, lsl #16
    3608:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    360c:      	mov	x1, #0xa7d1             ; =42961
    3610:      	str	x1, [x2]
    3614:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3618:      	mov	x1, #0xa7d2             ; =42962
    361c:      	str	x1, [x2]
    3620:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3624:      	mov	x0, #0xa7d3             ; =42963
    3628:      	str	x0, [x2]
    362c:      	mov	w0, #0x9301             ; =37633
    3630:      	movk	w0, #0x1, lsl #16
    3634:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3638:      	mov	x1, #0xa7de             ; =42974
    363c:      	str	x1, [x2]
    3640:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3644:      	mov	x0, #0xa7df             ; =42975
    3648:      	str	x0, [x2]
    364c:      	mov	w0, #0x9301             ; =37633
    3650:      	movk	w0, #0x1, lsl #16
    3654:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3658:      	mov	x1, #0xa7e1             ; =42977
    365c:      	str	x1, [x2]
    3660:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3664:      	mov	x1, #0xa7e2             ; =42978
    3668:      	str	x1, [x2]
    366c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3670:      	mov	x3, #0xa7e3             ; =42979
    3674:      	str	x3, [x2]
    3678:      	mov	w0, #0x9301             ; =37633
    367c:      	movk	w0, #0x1, lsl #16
    3680:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3684:      	mov	x10, #0xa7e6            ; =42982
    3688:      	str	x10, [x2]
    368c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3690:      	mov	x15, #0xa7e7            ; =42983
    3694:      	str	x15, [x2]
    3698:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    369c:      	mov	x0, #0xa7e8             ; =42984
    36a0:      	str	x0, [x2]
    36a4:      	mov	w0, #0x9301             ; =37633
    36a8:      	movk	w0, #0x1, lsl #16
    36ac:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36b0:      	mov	x1, #0xa808             ; =43016
    36b4:      	str	x1, [x2]
    36b8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36bc:      	mov	x12, #0xa80f            ; =43023
    36c0:      	str	x12, [x2]
    36c4:      	mov	x0, #0x9                ; =9
    36c8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36cc:      	mov	x1, #0xa81d             ; =43037
    36d0:      	str	x1, [x2]
    36d4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36d8:      	mov	x1, #0xa83f             ; =43071
    36dc:      	str	x1, [x2]
    36e0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36e4:      	mov	x1, #0xa84d             ; =43085
    36e8:      	str	x1, [x2]
    36ec:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36f0:      	mov	x1, #0xa90b             ; =43275
    36f4:      	str	x1, [x2]
    36f8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    36fc:      	mov	x3, #0xa915             ; =43285
    3700:      	str	x3, [x2]
    3704:      	mov	w0, #0x9301             ; =37633
    3708:      	movk	w0, #0x1, lsl #16
    370c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3710:      	mov	x14, #0xa91f            ; =43295
    3714:      	str	x14, [x2]
    3718:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    371c:      	mov	x0, #0xaaf3             ; =43763
    3720:      	str	x0, [x2]
    3724:      	mov	w0, #0x9301             ; =37633
    3728:      	movk	w0, #0x1, lsl #16
    372c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3730:      	mov	x11, #0xaaf6            ; =43766
    3734:      	str	x11, [x2]
    3738:      	mov	w0, #0x9301             ; =37633
    373c:      	movk	w0, #0x1, lsl #16
    3740:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3744:      	mov	x3, #0xa39d             ; =41885
    3748:      	str	x3, [x2]
    374c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3750:      	mov	x9, #0xa39e             ; =41886
    3754:      	str	x9, [x2]
    3758:      	mov	w0, #0x9301             ; =37633
    375c:      	movk	w0, #0x1, lsl #16
    3760:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3764:      	mov	x15, #0xa3a0            ; =41888
    3768:      	str	x15, [x2]
    376c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3770:      	mov	x1, #0xa3a1             ; =41889
    3774:      	str	x1, [x2]
    3778:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    377c:      	mov	x0, #0xa3a2             ; =41890
    3780:      	str	x0, [x2]
    3784:      	mov	w0, #0x9301             ; =37633
    3788:      	movk	w0, #0x1, lsl #16
    378c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3790:      	mov	x1, #0xa3a6             ; =41894
    3794:      	str	x1, [x2]
    3798:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    379c:      	mov	x1, #0xa3a7             ; =41895
    37a0:      	str	x1, [x2]
    37a4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37a8:      	mov	x0, #0xa3a8             ; =41896
    37ac:      	str	x0, [x2]
    37b0:      	mov	w0, #0x9301             ; =37633
    37b4:      	movk	w0, #0x1, lsl #16
    37b8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37bc:      	mov	x1, #0xa3aa             ; =41898
    37c0:      	str	x1, [x2]
    37c4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37c8:      	mov	x1, #0xa3ab             ; =41899
    37cc:      	str	x1, [x2]
    37d0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37d4:      	mov	x0, #0xa3ac             ; =41900
    37d8:      	str	x0, [x2]
    37dc:      	mov	w0, #0x9301             ; =37633
    37e0:      	movk	w0, #0x1, lsl #16
    37e4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37e8:      	mov	x7, #0xa3b0             ; =41904
    37ec:      	str	x7, [x2]
    37f0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    37f4:      	mov	x12, #0xa3b1            ; =41905
    37f8:      	str	x12, [x2]
    37fc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3800:      	mov	x0, #0xa3b2             ; =41906
    3804:      	str	x0, [x2]
    3808:      	mov	w0, #0x9301             ; =37633
    380c:      	movk	w0, #0x1, lsl #16
    3810:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3814:      	mov	x1, #0xa3b4             ; =41908
    3818:      	str	x1, [x2]
    381c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3820:      	mov	x1, #0xa3b5             ; =41909
    3824:      	str	x1, [x2]
    3828:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    382c:      	mov	x0, #0xa3b6             ; =41910
    3830:      	str	x0, [x2]
    3834:      	mov	w0, #0x9301             ; =37633
    3838:      	movk	w0, #0x1, lsl #16
    383c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3840:      	mov	x1, #0xa3ba             ; =41914
    3844:      	str	x1, [x2]
    3848:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    384c:      	mov	x1, #0xa3bb             ; =41915
    3850:      	str	x1, [x2]
    3854:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3858:      	mov	x0, #0xa3bc             ; =41916
    385c:      	str	x0, [x2]
    3860:      	mov	w0, #0x9301             ; =37633
    3864:      	movk	w0, #0x1, lsl #16
    3868:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    386c:      	mov	x1, #0xa3be             ; =41918
    3870:      	str	x1, [x2]
    3874:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3878:      	mov	x3, #0xa3bf             ; =41919
    387c:      	str	x3, [x2]
    3880:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3884:      	mov	x8, #0xa3c0             ; =41920
    3888:      	str	x8, [x2]
    388c:      	mov	w0, #0x9301             ; =37633
    3890:      	movk	w0, #0x1, lsl #16
    3894:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3898:      	mov	x0, #0xa3d6             ; =41942
    389c:      	str	x0, [x2]
    38a0:      	mov	w0, #0x9301             ; =37633
    38a4:      	movk	w0, #0x1, lsl #16
    38a8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38ac:      	mov	x0, #0xa3dd             ; =41949
    38b0:      	str	x0, [x2]
    38b4:      	mov	w0, #0x9301             ; =37633
    38b8:      	movk	w0, #0x1, lsl #16
    38bc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38c0:      	mov	x1, #0xa3e5             ; =41957
    38c4:      	str	x1, [x2]
    38c8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38cc:      	mov	x5, #0xa3e6             ; =41958
    38d0:      	str	x5, [x2]
    38d4:      	mov	w0, #0x9301             ; =37633
    38d8:      	movk	w0, #0x1, lsl #16
    38dc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38e0:      	mov	x11, #0xa3e8            ; =41960
    38e4:      	str	x11, [x2]
    38e8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38ec:      	mov	x1, #0xa3e9             ; =41961
    38f0:      	str	x1, [x2]
    38f4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    38f8:      	mov	x0, #0xa3ea             ; =41962
    38fc:      	str	x0, [x2]
    3900:      	mov	w0, #0x9301             ; =37633
    3904:      	movk	w0, #0x1, lsl #16
    3908:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    390c:      	mov	x1, #0xa3ee             ; =41966
    3910:      	str	x1, [x2]
    3914:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3918:      	mov	x1, #0xa3ef             ; =41967
    391c:      	str	x1, [x2]
    3920:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3924:      	mov	x0, #0xa3f0             ; =41968
    3928:      	str	x0, [x2]
    392c:      	mov	w0, #0x9301             ; =37633
    3930:      	movk	w0, #0x1, lsl #16
    3934:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3938:      	mov	x1, #0xa3f2             ; =41970
    393c:      	str	x1, [x2]
    3940:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3944:      	mov	x1, #0xa3f3             ; =41971
    3948:      	str	x1, [x2]
    394c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3950:      	mov	x0, #0xa3f4             ; =41972
    3954:      	str	x0, [x2]
    3958:      	mov	w0, #0x9301             ; =37633
    395c:      	movk	w0, #0x1, lsl #16
    3960:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3964:      	mov	x3, #0xa3f8             ; =41976
    3968:      	str	x3, [x2]
    396c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3970:      	mov	x8, #0xa3f9             ; =41977
    3974:      	str	x8, [x2]
    3978:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    397c:      	mov	x14, #0xa3fa            ; =41978
    3980:      	str	x14, [x2]
    3984:      	mov	w0, #0x9301             ; =37633
    3988:      	movk	w0, #0x1, lsl #16
    398c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3990:      	mov	x1, #0xa3fc             ; =41980
    3994:      	str	x1, [x2]
    3998:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    399c:      	mov	x1, #0xa3fd             ; =41981
    39a0:      	str	x1, [x2]
    39a4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39a8:      	mov	x0, #0xa3fe             ; =41982
    39ac:      	str	x0, [x2]
    39b0:      	mov	w0, #0x9301             ; =37633
    39b4:      	movk	w0, #0x1, lsl #16
    39b8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39bc:      	mov	x1, #0xa402             ; =41986
    39c0:      	str	x1, [x2]
    39c4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39c8:      	mov	x1, #0xa403             ; =41987
    39cc:      	str	x1, [x2]
    39d0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39d4:      	mov	x0, #0xa404             ; =41988
    39d8:      	str	x0, [x2]
    39dc:      	mov	w0, #0x9301             ; =37633
    39e0:      	movk	w0, #0x1, lsl #16
    39e4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39e8:      	mov	x1, #0xa406             ; =41990
    39ec:      	str	x1, [x2]
    39f0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    39f4:      	mov	x1, #0xa407             ; =41991
    39f8:      	str	x1, [x2]
    39fc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a00:      	mov	x4, #0xa408             ; =41992
    3a04:      	str	x4, [x2]
    3a08:      	mov	w0, #0x9301             ; =37633
    3a0c:      	movk	w0, #0x1, lsl #16
    3a10:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a14:      	mov	x1, #0xa42b             ; =42027
    3a18:      	str	x1, [x2]
    3a1c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a20:      	mov	x0, #0xa432             ; =42034
    3a24:      	str	x0, [x2]
    3a28:      	mov	x0, #0x9                ; =9
    3a2c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a30:      	mov	x1, #0xa440             ; =42048
    3a34:      	str	x1, [x2]
    3a38:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a3c:      	mov	x5, #0xa52e             ; =42286
    3a40:      	str	x5, [x2]
    3a44:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a48:      	mov	x0, #0xa538             ; =42296
    3a4c:      	str	x0, [x2]
    3a50:      	mov	w0, #0x9301             ; =37633
    3a54:      	movk	w0, #0x1, lsl #16
    3a58:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a5c:      	mov	x1, #0xa542             ; =42306
    3a60:      	str	x1, [x2]
    3a64:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a68:      	mov	x1, #0xa557             ; =42327
    3a6c:      	str	x1, [x2]
    3a70:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a74:      	mov	x3, #0xa558             ; =42328
    3a78:      	str	x3, [x2]
    3a7c:      	mov	w0, #0x9301             ; =37633
    3a80:      	movk	w0, #0x1, lsl #16
    3a84:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a88:      	mov	x9, #0xa55a             ; =42330
    3a8c:      	str	x9, [x2]
    3a90:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3a94:      	mov	x14, #0xa55b            ; =42331
    3a98:      	str	x14, [x2]
    3a9c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3aa0:      	mov	x0, #0xa55c             ; =42332
    3aa4:      	str	x0, [x2]
    3aa8:      	mov	w0, #0x9301             ; =37633
    3aac:      	movk	w0, #0x1, lsl #16
    3ab0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3ab4:      	mov	x1, #0xa560             ; =42336
    3ab8:      	str	x1, [x2]
    3abc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3ac0:      	mov	x1, #0xa561             ; =42337
    3ac4:      	str	x1, [x2]
    3ac8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3acc:      	mov	x0, #0xa562             ; =42338
    3ad0:      	str	x0, [x2]
    3ad4:      	mov	w0, #0x9301             ; =37633
    3ad8:      	movk	w0, #0x1, lsl #16
    3adc:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3ae0:      	mov	x1, #0xa564             ; =42340
    3ae4:      	str	x1, [x2]
    3ae8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3aec:      	mov	x1, #0xa565             ; =42341
    3af0:      	str	x1, [x2]
    3af4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3af8:      	mov	x0, #0xa566             ; =42342
    3afc:      	str	x0, [x2]
    3b00:      	mov	w0, #0x9301             ; =37633
    3b04:      	movk	w0, #0x1, lsl #16
    3b08:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b0c:      	mov	x1, #0xa56a             ; =42346
    3b10:      	str	x1, [x2]
    3b14:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b18:      	mov	x6, #0xa56b             ; =42347
    3b1c:      	str	x6, [x2]
    3b20:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b24:      	mov	x12, #0xa56c            ; =42348
    3b28:      	str	x12, [x2]
    3b2c:      	mov	w0, #0x9301             ; =37633
    3b30:      	movk	w0, #0x1, lsl #16
    3b34:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b38:      	mov	x1, #0xa56e             ; =42350
    3b3c:      	str	x1, [x2]
    3b40:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b44:      	mov	x1, #0xa56f             ; =42351
    3b48:      	str	x1, [x2]
    3b4c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b50:      	mov	x0, #0xa570             ; =42352
    3b54:      	str	x0, [x2]
    3b58:      	mov	w0, #0x9301             ; =37633
    3b5c:      	movk	w0, #0x1, lsl #16
    3b60:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b64:      	mov	x1, #0xa574             ; =42356
    3b68:      	str	x1, [x2]
    3b6c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b70:      	mov	x1, #0xa575             ; =42357
    3b74:      	str	x1, [x2]
    3b78:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b7c:      	mov	x0, #0xa576             ; =42358
    3b80:      	str	x0, [x2]
    3b84:      	mov	w0, #0x9301             ; =37633
    3b88:      	movk	w0, #0x1, lsl #16
    3b8c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b90:      	mov	x1, #0xa578             ; =42360
    3b94:      	str	x1, [x2]
    3b98:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3b9c:      	mov	x1, #0xa579             ; =42361
    3ba0:      	str	x1, [x2]
    3ba4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3ba8:      	mov	x3, #0xa57a             ; =42362
    3bac:      	str	x3, [x2]
    3bb0:      	mov	w0, #0x9301             ; =37633
    3bb4:      	movk	w0, #0x1, lsl #16
    3bb8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3bbc:      	mov	x1, #0xa59d             ; =42397
    3bc0:      	str	x1, [x2]
    3bc4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3bc8:      	mov	x0, #0xa5a4             ; =42404
    3bcc:      	str	x0, [x2]
    3bd0:      	mov	x0, #0x9                ; =9
    3bd4:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3bd8:      	mov	x14, #0xa5b2            ; =42418
    3bdc:      	str	x14, [x2]
    3be0:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3be4:      	mov	x1, #0xa5d4             ; =42452
    3be8:      	str	x1, [x2]
    3bec:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3bf0:      	mov	x1, #0xa5e2             ; =42466
    3bf4:      	str	x1, [x2]
    3bf8:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3bfc:      	mov	x9, #0xa6a0             ; =42656
    3c00:      	str	x9, [x2]
    3c04:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3c08:      	mov	x0, #0xa6aa             ; =42666
    3c0c:      	str	x0, [x2]
    3c10:      	mov	w0, #0x9301             ; =37633
    3c14:      	movk	w0, #0x1, lsl #16
    3c18:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3c1c:      	mov	x1, #0xa6b4             ; =42676
    3c20:      	str	x1, [x2]
    3c24:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3c28:      	mov	x3, #0xa6d0             ; =42704
    3c2c:      	str	x3, [x2]
    3c30:      	mov	w0, #0x9301             ; =37633
    3c34:      	movk	w0, #0x1, lsl #16
    3c38:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3c3c:      	mov	x15, #0xa6d3            ; =42707
    3c40:      	str	x15, [x2]
    3c44:      	mov	w0, #0x9301             ; =37633
    3c48:      	movk	w0, #0x1, lsl #16
    3c4c:      	b	0x3c58 <_mech_compact_numeric_41845_vector+0x1ad8>
    3c50:      	mov	x9, #0xab1f             ; =43807
    3c54:      	str	x9, [x2]
    3c58:      	ldr	x1, [x2]
    3c5c:      	add	sp, sp, #0x90
    3c60:      	ldp	x19, x20, [sp], #0x10
    3c64:      	ldp	x21, x22, [sp], #0x10
    3c68:      	ldp	x23, x24, [sp], #0x10
    3c6c:      	ldp	x25, x26, [sp], #0x10
    3c70:      	ldp	x27, x28, [sp], #0x10
    3c74:      	ldp	x29, x30, [sp], #0x10
    3c78:      	autibsp
    3c7c:      	ret
