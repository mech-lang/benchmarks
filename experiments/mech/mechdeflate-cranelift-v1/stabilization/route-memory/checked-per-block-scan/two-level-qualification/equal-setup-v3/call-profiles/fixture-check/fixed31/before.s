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
    21b0:      	ldr	x7, [x1, #0x8]
    21b4:      	stur	x7, [sp, #0x88]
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
    2200:      	b.lo	0x347c <_mech_compact_numeric_41845_vector+0x12fc>
    2204:      	sub	x14, x0, x11
    2208:      	cmp	x14, #0x2
    220c:      	cset	x10, hi
    2210:      	stur	x10, [sp, #0x60]
    2214:      	cmp	x14, #0x2
    2218:      	b.hi	0x2228 <_mech_compact_numeric_41845_vector+0xa8>
    221c:      	mov	x23, #0x0               ; =0
    2220:      	ldp	x28, x10, [sp, #0x68]
    2224:      	b	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    2228:      	mov	x13, #0x0               ; =0
    222c:      	ldur	x1, [sp, #0x88]
    2230:      	cmp	x1, x11
    2234:      	b.hs	0x2248 <_mech_compact_numeric_41845_vector+0xc8>
    2238:      	ldur	x10, [sp, #0x70]
    223c:      	mov	x23, x13
    2240:      	ldur	x28, [sp, #0x68]
    2244:      	b	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    2248:      	ldur	x9, [sp, #0x88]
    224c:      	cmp	x9, x11
    2250:      	b.lo	0x348c <_mech_compact_numeric_41845_vector+0x130c>
    2254:      	cmp	x14, #0x8
    2258:      	b.hs	0x27dc <_mech_compact_numeric_41845_vector+0x65c>
    225c:      	cmp	x14, #0x2
    2260:      	b.hi	0x226c <_mech_compact_numeric_41845_vector+0xec>
    2264:      	mov	x23, x13
    2268:      	b	0x27cc <_mech_compact_numeric_41845_vector+0x64c>
    226c:      	cmp	x14, #0x4
    2270:      	b.hs	0x22fc <_mech_compact_numeric_41845_vector+0x17c>
    2274:      	mov	x0, #0x1                ; =1
    2278:      	add	x1, x11, #0x1
    227c:      	cmp	x1, x11
    2280:      	b.lo	0x349c <_mech_compact_numeric_41845_vector+0x131c>
    2284:      	cmp	x11, x4
    2288:      	b.hs	0x34a8 <_mech_compact_numeric_41845_vector+0x1328>
    228c:      	ldrb	w5, [x3, x11]
    2290:      	cmp	x1, x11
    2294:      	b.lo	0x34bc <_mech_compact_numeric_41845_vector+0x133c>
    2298:      	add	x6, x11, #0x2
    229c:      	add	x10, x11, #0x1
    22a0:      	cmp	x6, x10
    22a4:      	b.lo	0x34c8 <_mech_compact_numeric_41845_vector+0x1348>
    22a8:      	add	x12, x11, #0x1
    22ac:      	cmp	x12, x4
    22b0:      	b.hs	0x34d4 <_mech_compact_numeric_41845_vector+0x1354>
    22b4:      	add	x1, x11, #0x1
    22b8:      	ldrb	w6, [x3, x1]
    22bc:      	add	x1, x11, #0x2
    22c0:      	cmp	x1, x11
    22c4:      	b.lo	0x34e8 <_mech_compact_numeric_41845_vector+0x1368>
    22c8:      	add	x1, x11, #0x3
    22cc:      	add	x10, x11, #0x2
    22d0:      	cmp	x1, x10
    22d4:      	b.lo	0x34f4 <_mech_compact_numeric_41845_vector+0x1374>
    22d8:      	add	x0, x11, #0x2
    22dc:      	cmp	x0, x4
    22e0:      	b.hs	0x3500 <_mech_compact_numeric_41845_vector+0x1380>
    22e4:      	add	x0, x11, #0x2
    22e8:      	ldrb	w0, [x3, x0]
    22ec:      	lsl	x0, x0, #16
    22f0:      	orr	x0, x0, x6, lsl #8
    22f4:      	orr	x15, x5, x0
    22f8:      	b	0x23c4 <_mech_compact_numeric_41845_vector+0x244>
    22fc:      	mov	x0, #0x1                ; =1
    2300:      	ldur	x6, [sp, #0x80]
    2304:      	cmp	x6, #0x1
    2308:      	ldur	x1, [sp, #0x78]
    230c:      	ccmp	x1, x0, #0x4, ne
    2310:      	cset	x1, eq
    2314:      	cmp	x4, #0x4
    2318:      	cset	x5, hs
    231c:      	and	w1, w1, w5
    2320:      	sub	x5, x4, #0x4
    2324:      	cmp	x11, x5
    2328:      	cset	x5, ls
    232c:      	and	w1, w1, w5
    2330:      	uxtb	w1, w1
    2334:      	cbnz	x1, 0x23c0 <_mech_compact_numeric_41845_vector+0x240>
    2338:      	add	x12, x11, #0x1
    233c:      	cmp	x12, x11
    2340:      	b.lo	0x3514 <_mech_compact_numeric_41845_vector+0x1394>
    2344:      	cmp	x11, x4
    2348:      	b.hs	0x3520 <_mech_compact_numeric_41845_vector+0x13a0>
    234c:      	ldrb	w5, [x3, x11]
    2350:      	cmp	x12, x11
    2354:      	b.lo	0x3534 <_mech_compact_numeric_41845_vector+0x13b4>
    2358:      	add	x6, x11, #0x2
    235c:      	cmp	x6, x12
    2360:      	b.lo	0x3540 <_mech_compact_numeric_41845_vector+0x13c0>
    2364:      	cmp	x12, x4
    2368:      	b.hs	0x354c <_mech_compact_numeric_41845_vector+0x13cc>
    236c:      	ldrb	w12, [x3, x12]
    2370:      	cmp	x6, x11
    2374:      	b.lo	0x3560 <_mech_compact_numeric_41845_vector+0x13e0>
    2378:      	add	x15, x11, #0x3
    237c:      	cmp	x15, x6
    2380:      	b.lo	0x356c <_mech_compact_numeric_41845_vector+0x13ec>
    2384:      	cmp	x6, x4
    2388:      	b.hs	0x3578 <_mech_compact_numeric_41845_vector+0x13f8>
    238c:      	ldrb	w6, [x3, x6]
    2390:      	cmp	x15, x11
    2394:      	b.lo	0x358c <_mech_compact_numeric_41845_vector+0x140c>
    2398:      	add	x1, x11, #0x4
    239c:      	cmp	x1, x15
    23a0:      	b.lo	0x3598 <_mech_compact_numeric_41845_vector+0x1418>
    23a4:      	cmp	x15, x4
    23a8:      	b.hs	0x35a4 <_mech_compact_numeric_41845_vector+0x1424>
    23ac:      	ldrb	w0, [x3, x15]
    23b0:      	orr	x1, x5, x12, lsl #8
    23b4:      	orr	x0, x6, x0, lsl #8
    23b8:      	orr	x15, x1, x0, lsl #16
    23bc:      	b	0x23c4 <_mech_compact_numeric_41845_vector+0x244>
    23c0:      	ldr	w15, [x3, x11]
    23c4:      	and	x10, x15, #0xffffff
    23c8:      	mov	w12, #0xa7bd            ; =42941
    23cc:      	movk	w12, #0x1e35, lsl #16
    23d0:      	mul	x10, x10, x12
    23d4:      	ubfx	x19, x10, #20, #12
    23d8:      	cmp	x19, x8
    23dc:      	b.hs	0x35b8 <_mech_compact_numeric_41845_vector+0x1438>
    23e0:      	mov	x0, #0x1                ; =1
    23e4:      	ubfx	x20, x10, #20, #12
    23e8:      	ldrh	w21, [x7, x20, lsl #1]
    23ec:      	cmp	x21, #0x0
    23f0:      	cset	x1, ne
    23f4:      	ldur	x10, [sp, #0x60]
    23f8:      	and	w1, w1, w10
    23fc:      	tbnz	w1, #0x0, 0x240c <_mech_compact_numeric_41845_vector+0x28c>
    2400:      	mov	x22, x13
    2404:      	mov	x26, x15
    2408:      	b	0x26bc <_mech_compact_numeric_41845_vector+0x53c>
    240c:      	cmp	x14, #0x4
    2410:      	b.lo	0x251c <_mech_compact_numeric_41845_vector+0x39c>
    2414:      	ldur	x6, [sp, #0x80]
    2418:      	cmp	x6, #0x1
    241c:      	ldur	x9, [sp, #0x78]
    2420:      	ccmp	x9, x0, #0x4, ne
    2424:      	cset	x1, eq
    2428:      	cmp	x4, #0x4
    242c:      	cset	x5, hs
    2430:      	and	w1, w1, w5
    2434:      	sub	x5, x21, #0x1
    2438:      	sub	x6, x4, #0x4
    243c:      	cmp	x5, x6
    2440:      	cset	x5, ls
    2444:      	and	w1, w1, w5
    2448:      	uxtb	w1, w1
    244c:      	cbnz	x1, 0x2508 <_mech_compact_numeric_41845_vector+0x388>
    2450:      	sub	x1, x21, #0x1
    2454:      	cmp	x21, x1
    2458:      	b.lo	0x35cc <_mech_compact_numeric_41845_vector+0x144c>
    245c:      	sub	x5, x21, #0x1
    2460:      	cmp	x5, x4
    2464:      	b.hs	0x35d8 <_mech_compact_numeric_41845_vector+0x1458>
    2468:      	sub	x5, x21, #0x1
    246c:      	ldrb	w12, [x3, x5]
    2470:      	cmp	x21, x1
    2474:      	b.lo	0x35ec <_mech_compact_numeric_41845_vector+0x146c>
    2478:      	add	x1, x21, #0x1
    247c:      	cmp	x1, x21
    2480:      	b.lo	0x35f8 <_mech_compact_numeric_41845_vector+0x1478>
    2484:      	cmp	x21, x4
    2488:      	b.hs	0x3604 <_mech_compact_numeric_41845_vector+0x1484>
    248c:      	ldrb	w5, [x3, x21]
    2490:      	add	x1, x21, #0x1
    2494:      	sub	x6, x21, #0x1
    2498:      	cmp	x1, x6
    249c:      	b.lo	0x3618 <_mech_compact_numeric_41845_vector+0x1498>
    24a0:      	add	x1, x21, #0x2
    24a4:      	add	x6, x21, #0x1
    24a8:      	cmp	x1, x6
    24ac:      	b.lo	0x3624 <_mech_compact_numeric_41845_vector+0x14a4>
    24b0:      	add	x1, x21, #0x1
    24b4:      	cmp	x1, x4
    24b8:      	b.hs	0x3630 <_mech_compact_numeric_41845_vector+0x14b0>
    24bc:      	add	x1, x21, #0x1
    24c0:      	ldrb	w6, [x3, x1]
    24c4:      	add	x1, x21, #0x2
    24c8:      	sub	x10, x21, #0x1
    24cc:      	cmp	x1, x10
    24d0:      	b.lo	0x3644 <_mech_compact_numeric_41845_vector+0x14c4>
    24d4:      	add	x1, x21, #0x3
    24d8:      	add	x10, x21, #0x2
    24dc:      	cmp	x1, x10
    24e0:      	b.lo	0x3650 <_mech_compact_numeric_41845_vector+0x14d0>
    24e4:      	add	x1, x21, #0x2
    24e8:      	cmp	x1, x4
    24ec:      	b.hs	0x365c <_mech_compact_numeric_41845_vector+0x14dc>
    24f0:      	add	x1, x21, #0x2
    24f4:      	ldrb	w1, [x3, x1]
    24f8:      	orr	x5, x12, x5, lsl #8
    24fc:      	orr	x1, x6, x1, lsl #8
    2500:      	orr	x1, x5, x1, lsl #16
    2504:      	b	0x2510 <_mech_compact_numeric_41845_vector+0x390>
    2508:      	sub	x1, x21, #0x1
    250c:      	ldr	w1, [x3, x1]
    2510:      	mov	x5, #0x4                ; =4
    2514:      	mov	x26, x15
    2518:      	b	0x258c <_mech_compact_numeric_41845_vector+0x40c>
    251c:      	sub	x6, x21, #0x1
    2520:      	cmp	x21, x6
    2524:      	b.lo	0x3670 <_mech_compact_numeric_41845_vector+0x14f0>
    2528:      	sub	x1, x21, #0x1
    252c:      	cmp	x1, x4
    2530:      	b.hs	0x367c <_mech_compact_numeric_41845_vector+0x14fc>
    2534:      	ldrb	w5, [x3, x1]
    2538:      	cmp	x21, x6
    253c:      	b.lo	0x3690 <_mech_compact_numeric_41845_vector+0x1510>
    2540:      	add	x22, x21, #0x1
    2544:      	cmp	x22, x21
    2548:      	b.lo	0x369c <_mech_compact_numeric_41845_vector+0x151c>
    254c:      	cmp	x21, x4
    2550:      	b.hs	0x36a8 <_mech_compact_numeric_41845_vector+0x1528>
    2554:      	ldrb	w12, [x3, x21]
    2558:      	cmp	x22, x6
    255c:      	b.lo	0x36bc <_mech_compact_numeric_41845_vector+0x153c>
    2560:      	add	x1, x21, #0x2
    2564:      	cmp	x1, x22
    2568:      	b.lo	0x36c8 <_mech_compact_numeric_41845_vector+0x1548>
    256c:      	cmp	x22, x4
    2570:      	b.hs	0x36d4 <_mech_compact_numeric_41845_vector+0x1554>
    2574:      	ldrb	w1, [x3, x22]
    2578:      	lsl	x1, x1, #16
    257c:      	orr	x1, x1, x12, lsl #8
    2580:      	orr	x1, x5, x1
    2584:      	mov	x5, x14
    2588:      	mov	x26, x15
    258c:      	eor	x1, x1, x26
    2590:      	and	x6, x1, #0xffffff
    2594:      	cmp	x6, #0x0
    2598:      	b.eq	0x25a4 <_mech_compact_numeric_41845_vector+0x424>
    259c:      	mov	x22, x13
    25a0:      	b	0x26bc <_mech_compact_numeric_41845_vector+0x53c>
    25a4:      	rbit	x1, x1
    25a8:      	clz	x1, x1
    25ac:      	lsr	x22, x1, #3
    25b0:      	cmp	x5, x22
    25b4:      	b.hs	0x25bc <_mech_compact_numeric_41845_vector+0x43c>
    25b8:      	mov	x22, x5
    25bc:      	cmp	x22, x5
    25c0:      	ccmp	x22, x14, #0x2, eq
    25c4:      	b.hs	0x26bc <_mech_compact_numeric_41845_vector+0x53c>
    25c8:      	add	x1, x11, x14
    25cc:      	cmp	x1, x11
    25d0:      	b.lo	0x36e8 <_mech_compact_numeric_41845_vector+0x1568>
    25d4:      	sub	x24, x21, #0x1
    25d8:      	cmp	x1, x4
    25dc:      	ccmp	x24, x11, #0x2, ls
    25e0:      	b.hs	0x36f4 <_mech_compact_numeric_41845_vector+0x1574>
    25e4:      	add	x1, x22, #0x8
    25e8:      	cmp	x1, x22
    25ec:      	b.lo	0x3704 <_mech_compact_numeric_41845_vector+0x1584>
    25f0:      	cmp	x1, x14
    25f4:      	b.ls	0x2664 <_mech_compact_numeric_41845_vector+0x4e4>
    25f8:      	mov	x9, x11
    25fc:      	cmp	x22, x14
    2600:      	b.hs	0x2654 <_mech_compact_numeric_41845_vector+0x4d4>
    2604:      	add	x10, x11, x22
    2608:      	cmp	x10, x4
    260c:      	b.lo	0x2618 <_mech_compact_numeric_41845_vector+0x498>
    2610:      	mov	x5, x13
    2614:      	b	0x2628 <_mech_compact_numeric_41845_vector+0x4a8>
    2618:      	add	x1, x10, #0x1
    261c:      	cmp	x1, x10
    2620:      	b.lo	0x3710 <_mech_compact_numeric_41845_vector+0x1590>
    2624:      	ldrb	w5, [x3, x10]
    2628:      	add	x1, x24, x22
    262c:      	cmp	x1, x4
    2630:      	b.lo	0x263c <_mech_compact_numeric_41845_vector+0x4bc>
    2634:      	mov	x1, x13
    2638:      	b	0x264c <_mech_compact_numeric_41845_vector+0x4cc>
    263c:      	add	x6, x22, x21
    2640:      	cmp	x6, x1
    2644:      	b.lo	0x371c <_mech_compact_numeric_41845_vector+0x159c>
    2648:      	ldrb	w1, [x3, x1]
    264c:      	cmp	x5, x1
    2650:      	b.eq	0x265c <_mech_compact_numeric_41845_vector+0x4dc>
    2654:      	mov	x11, x9
    2658:      	b	0x26bc <_mech_compact_numeric_41845_vector+0x53c>
    265c:      	add	x22, x22, #0x1
    2660:      	b	0x25fc <_mech_compact_numeric_41845_vector+0x47c>
    2664:      	add	x1, x11, x22
    2668:      	sub	x5, x4, #0x7
    266c:      	cmp	x4, #0x6
    2670:      	csel	x6, x5, x13, hi
    2674:      	cmp	x1, x6
    2678:      	b.lo	0x2684 <_mech_compact_numeric_41845_vector+0x504>
    267c:      	mov	x5, x13
    2680:      	b	0x2688 <_mech_compact_numeric_41845_vector+0x508>
    2684:      	ldr	x5, [x3, x1]
    2688:      	add	x1, x24, x22
    268c:      	cmp	x1, x6
    2690:      	b.lo	0x269c <_mech_compact_numeric_41845_vector+0x51c>
    2694:      	mov	x1, x13
    2698:      	b	0x26a0 <_mech_compact_numeric_41845_vector+0x520>
    269c:      	ldr	x1, [x3, x1]
    26a0:      	eor	x1, x1, x5
    26a4:      	cmp	x1, #0x0
    26a8:      	b.eq	0x27d4 <_mech_compact_numeric_41845_vector+0x654>
    26ac:      	rbit	x1, x1
    26b0:      	clz	x1, x1
    26b4:      	lsr	x1, x1, #3
    26b8:      	add	x22, x22, x1
    26bc:      	cmp	x22, #0x0
    26c0:      	b.ne	0x26cc <_mech_compact_numeric_41845_vector+0x54c>
    26c4:      	mov	x23, #0x7ff             ; =2047
    26c8:      	b	0x2734 <_mech_compact_numeric_41845_vector+0x5b4>
    26cc:      	add	x5, x11, #0x1
    26d0:      	cmp	x5, x11
    26d4:      	b.lo	0x3728 <_mech_compact_numeric_41845_vector+0x15a8>
    26d8:      	ldur	x10, [sp, #0x68]
    26dc:      	cmp	x22, x10
    26e0:      	b.hs	0x3734 <_mech_compact_numeric_41845_vector+0x15b4>
    26e4:      	ldur	x5, [sp, #0x70]
    26e8:      	ldrh	w6, [x5, x22, lsl #1]
    26ec:      	mov	x1, #0x3e               ; =62
    26f0:      	add	x5, x11, #0x1
    26f4:      	sub	x5, x5, x21
    26f8:      	sub	x12, x5, #0x1
    26fc:      	orr	x12, x12, #0x3
    2700:      	clz	x12, x12
    2704:      	sub	x14, x1, x12
    2708:      	cmp	x6, x14
    270c:      	b.lo	0x2724 <_mech_compact_numeric_41845_vector+0x5a4>
    2710:      	sub	x1, x1, x12
    2714:      	cmp	x6, x1
    2718:      	b.lo	0x3748 <_mech_compact_numeric_41845_vector+0x15c8>
    271c:      	sub	x0, x12, #0x3e
    2720:      	add	x13, x6, x0
    2724:      	mov	x0, #0x7ff              ; =2047
    2728:      	sub	x0, x0, x5
    272c:      	orr	x0, x0, x22, lsl #11
    2730:      	orr	x23, x0, x13, lsl #32
    2734:      	cmp	x21, #0x0
    2738:      	b.eq	0x274c <_mech_compact_numeric_41845_vector+0x5cc>
    273c:      	mov	x0, #0x7ff              ; =2047
    2740:      	cmp	x23, #0x7fe
    2744:      	b.hi	0x274c <_mech_compact_numeric_41845_vector+0x5cc>
    2748:      	mov	x23, x0
    274c:      	cmp	x19, x8
    2750:      	b.hs	0x3754 <_mech_compact_numeric_41845_vector+0x15d4>
    2754:      	add	w0, w11, #0x1
    2758:      	strh	w0, [x7, x20, lsl #1]
    275c:      	and	x0, x15, #0xffffffffff
    2760:      	mov	x1, #0x7c15             ; =31765
    2764:      	movk	x1, #0x7f4a, lsl #16
    2768:      	movk	x1, #0x79b9, lsl #32
    276c:      	movk	x1, #0x9e37, lsl #48
    2770:      	mul	x0, x0, x1
    2774:      	lsr	x0, x0, #52
    2778:      	add	x1, x0, #0x1, lsl #12   ; =0x1000
    277c:      	cmp	x1, x8
    2780:      	b.hs	0x3768 <_mech_compact_numeric_41845_vector+0x15e8>
    2784:      	add	w1, w11, #0x1
    2788:      	add	x0, x0, #0x1, lsl #12   ; =0x1000
    278c:      	strh	w1, [x7, x0, lsl #1]
    2790:      	lsr	x0, x23, #32
    2794:      	cmp	x0, #0x0
    2798:      	b.ne	0x27cc <_mech_compact_numeric_41845_vector+0x64c>
    279c:      	and	x0, x26, #0xff
    27a0:      	add	x0, x0, #0x2, lsl #12   ; =0x2000
    27a4:      	cmp	x0, x8
    27a8:      	b.hs	0x377c <_mech_compact_numeric_41845_vector+0x15fc>
    27ac:      	and	x1, x26, #0xff
    27b0:      	add	x1, x1, x1
    27b4:      	add	x1, x1, #0x4, lsl #12   ; =0x4000
    27b8:      	ldrh	w5, [x7, x1]
    27bc:      	cmp	x0, x8
    27c0:      	b.hs	0x3790 <_mech_compact_numeric_41845_vector+0x1610>
    27c4:      	add	w0, w5, #0x1
    27c8:      	strh	w0, [x7, x1]
    27cc:      	ldp	x28, x10, [sp, #0x68]
    27d0:      	b	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    27d4:      	add	x22, x22, #0x8
    27d8:      	b	0x25e4 <_mech_compact_numeric_41845_vector+0x464>
    27dc:      	cmp	x14, #0x102
    27e0:      	b.ls	0x27e8 <_mech_compact_numeric_41845_vector+0x668>
    27e4:      	mov	x14, #0x102             ; =258
    27e8:      	mov	x0, #0x1                ; =1
    27ec:      	ldur	x6, [sp, #0x80]
    27f0:      	cmp	x6, #0x1
    27f4:      	ldur	x9, [sp, #0x78]
    27f8:      	ccmp	x9, x0, #0x4, ne
    27fc:      	cset	x1, eq
    2800:      	cmp	x4, #0x8
    2804:      	cset	x5, hs
    2808:      	and	w25, w1, w5
    280c:      	sub	x26, x4, #0x8
    2810:      	cmp	x11, x26
    2814:      	cset	x1, ls
    2818:      	and	w1, w25, w1
    281c:      	uxtb	w1, w1
    2820:      	cbnz	x1, 0x297c <_mech_compact_numeric_41845_vector+0x7fc>
    2824:      	add	x6, x11, #0x1
    2828:      	cmp	x6, x11
    282c:      	b.lo	0x37a4 <_mech_compact_numeric_41845_vector+0x1624>
    2830:      	cmp	x11, x4
    2834:      	b.hs	0x37b0 <_mech_compact_numeric_41845_vector+0x1630>
    2838:      	ldrb	w15, [x3, x11]
    283c:      	cmp	x6, x11
    2840:      	b.lo	0x37c4 <_mech_compact_numeric_41845_vector+0x1644>
    2844:      	add	x5, x11, #0x2
    2848:      	cmp	x5, x6
    284c:      	b.lo	0x37d0 <_mech_compact_numeric_41845_vector+0x1650>
    2850:      	cmp	x6, x4
    2854:      	b.hs	0x37dc <_mech_compact_numeric_41845_vector+0x165c>
    2858:      	ldrb	w19, [x3, x6]
    285c:      	cmp	x5, x11
    2860:      	b.lo	0x37f0 <_mech_compact_numeric_41845_vector+0x1670>
    2864:      	add	x6, x11, #0x3
    2868:      	cmp	x6, x5
    286c:      	b.lo	0x37fc <_mech_compact_numeric_41845_vector+0x167c>
    2870:      	cmp	x5, x4
    2874:      	b.hs	0x3808 <_mech_compact_numeric_41845_vector+0x1688>
    2878:      	ldrb	w20, [x3, x5]
    287c:      	cmp	x6, x11
    2880:      	b.lo	0x381c <_mech_compact_numeric_41845_vector+0x169c>
    2884:      	add	x1, x11, #0x4
    2888:      	cmp	x1, x6
    288c:      	b.lo	0x3828 <_mech_compact_numeric_41845_vector+0x16a8>
    2890:      	cmp	x6, x4
    2894:      	b.hs	0x3834 <_mech_compact_numeric_41845_vector+0x16b4>
    2898:      	ldrb	w27, [x3, x6]
    289c:      	add	x1, x11, #0x4
    28a0:      	cmp	x1, x11
    28a4:      	b.lo	0x3848 <_mech_compact_numeric_41845_vector+0x16c8>
    28a8:      	add	x1, x11, #0x5
    28ac:      	add	x5, x11, #0x4
    28b0:      	cmp	x1, x5
    28b4:      	b.lo	0x3854 <_mech_compact_numeric_41845_vector+0x16d4>
    28b8:      	add	x1, x11, #0x4
    28bc:      	cmp	x1, x4
    28c0:      	b.hs	0x3860 <_mech_compact_numeric_41845_vector+0x16e0>
    28c4:      	add	x1, x11, #0x4
    28c8:      	ldrb	w12, [x3, x1]
    28cc:      	add	x1, x11, #0x5
    28d0:      	cmp	x1, x11
    28d4:      	b.lo	0x3874 <_mech_compact_numeric_41845_vector+0x16f4>
    28d8:      	add	x1, x11, #0x6
    28dc:      	add	x5, x11, #0x5
    28e0:      	cmp	x1, x5
    28e4:      	b.lo	0x3880 <_mech_compact_numeric_41845_vector+0x1700>
    28e8:      	add	x1, x11, #0x5
    28ec:      	cmp	x1, x4
    28f0:      	b.hs	0x388c <_mech_compact_numeric_41845_vector+0x170c>
    28f4:      	add	x1, x11, #0x5
    28f8:      	ldrb	w5, [x3, x1]
    28fc:      	add	x6, x11, #0x6
    2900:      	cmp	x6, x11
    2904:      	b.lo	0x38a0 <_mech_compact_numeric_41845_vector+0x1720>
    2908:      	add	x1, x11, #0x7
    290c:      	add	x6, x11, #0x6
    2910:      	cmp	x1, x6
    2914:      	b.lo	0x38ac <_mech_compact_numeric_41845_vector+0x172c>
    2918:      	add	x1, x11, #0x6
    291c:      	cmp	x1, x4
    2920:      	b.hs	0x38b8 <_mech_compact_numeric_41845_vector+0x1738>
    2924:      	add	x1, x11, #0x6
    2928:      	ldrb	w6, [x3, x1]
    292c:      	add	x1, x11, #0x7
    2930:      	cmp	x1, x11
    2934:      	b.lo	0x38cc <_mech_compact_numeric_41845_vector+0x174c>
    2938:      	add	x1, x11, #0x8
    293c:      	add	x28, x11, #0x7
    2940:      	cmp	x1, x28
    2944:      	b.lo	0x38d8 <_mech_compact_numeric_41845_vector+0x1758>
    2948:      	add	x1, x11, #0x7
    294c:      	cmp	x1, x4
    2950:      	b.hs	0x38e4 <_mech_compact_numeric_41845_vector+0x1764>
    2954:      	add	x1, x11, #0x7
    2958:      	ldrb	w1, [x3, x1]
    295c:      	orr	x15, x15, x19, lsl #8
    2960:      	orr	x19, x20, x27, lsl #8
    2964:      	orr	x15, x15, x19, lsl #16
    2968:      	orr	x5, x12, x5, lsl #8
    296c:      	orr	x1, x6, x1, lsl #8
    2970:      	orr	x1, x5, x1, lsl #16
    2974:      	orr	x15, x15, x1, lsl #32
    2978:      	b	0x2980 <_mech_compact_numeric_41845_vector+0x800>
    297c:      	ldr	x15, [x3, x11]
    2980:      	and	x1, x15, #0xffffff
    2984:      	mov	w5, #0xa7bd             ; =42941
    2988:      	movk	w5, #0x1e35, lsl #16
    298c:      	mul	x1, x1, x5
    2990:      	ubfx	x20, x1, #20, #12
    2994:      	cmp	x20, x8
    2998:      	b.hs	0x38f8 <_mech_compact_numeric_41845_vector+0x1778>
    299c:      	ubfx	x19, x1, #20, #12
    29a0:      	ldrh	w24, [x7, x19, lsl #1]
    29a4:      	cmp	x24, #0x0
    29a8:      	b.ne	0x29c0 <_mech_compact_numeric_41845_vector+0x840>
    29ac:      	mov	x23, #0x7ff             ; =2047
    29b0:      	ldur	x10, [sp, #0x70]
    29b4:      	mov	x22, x15
    29b8:      	ldur	x28, [sp, #0x68]
    29bc:      	b	0x3398 <_mech_compact_numeric_41845_vector+0x1218>
    29c0:      	and	x12, x15, #0xffffffffff
    29c4:      	mov	x1, #0x7c15             ; =31765
    29c8:      	movk	x1, #0x7f4a, lsl #16
    29cc:      	movk	x1, #0x79b9, lsl #32
    29d0:      	movk	x1, #0x9e37, lsl #48
    29d4:      	mul	x12, x12, x1
    29d8:      	lsr	x12, x12, #52
    29dc:      	add	x1, x12, #0x1, lsl #12  ; =0x1000
    29e0:      	cmp	x1, x8
    29e4:      	b.hs	0x390c <_mech_compact_numeric_41845_vector+0x178c>
    29e8:      	add	x1, x12, #0x1, lsl #12  ; =0x1000
    29ec:      	ldrh	w21, [x7, x1, lsl #1]
    29f0:      	sub	x1, x24, #0x1
    29f4:      	cmp	x1, x26
    29f8:      	cset	x1, ls
    29fc:      	and	w1, w25, w1
    2a00:      	uxtb	w1, w1
    2a04:      	cbnz	x1, 0x2b94 <_mech_compact_numeric_41845_vector+0xa14>
    2a08:      	sub	x1, x24, #0x1
    2a0c:      	cmp	x24, x1
    2a10:      	b.lo	0x3920 <_mech_compact_numeric_41845_vector+0x17a0>
    2a14:      	sub	x5, x24, #0x1
    2a18:      	cmp	x5, x4
    2a1c:      	b.hs	0x392c <_mech_compact_numeric_41845_vector+0x17ac>
    2a20:      	sub	x5, x24, #0x1
    2a24:      	ldrb	w22, [x3, x5]
    2a28:      	cmp	x24, x1
    2a2c:      	b.lo	0x3940 <_mech_compact_numeric_41845_vector+0x17c0>
    2a30:      	add	x1, x24, #0x1
    2a34:      	cmp	x1, x24
    2a38:      	b.lo	0x394c <_mech_compact_numeric_41845_vector+0x17cc>
    2a3c:      	cmp	x24, x4
    2a40:      	b.hs	0x3958 <_mech_compact_numeric_41845_vector+0x17d8>
    2a44:      	ldrb	w23, [x3, x24]
    2a48:      	add	x1, x24, #0x1
    2a4c:      	sub	x5, x24, #0x1
    2a50:      	cmp	x1, x5
    2a54:      	b.lo	0x396c <_mech_compact_numeric_41845_vector+0x17ec>
    2a58:      	add	x1, x24, #0x2
    2a5c:      	add	x5, x24, #0x1
    2a60:      	cmp	x1, x5
    2a64:      	b.lo	0x3978 <_mech_compact_numeric_41845_vector+0x17f8>
    2a68:      	add	x1, x24, #0x1
    2a6c:      	cmp	x1, x4
    2a70:      	b.hs	0x3984 <_mech_compact_numeric_41845_vector+0x1804>
    2a74:      	add	x6, x24, #0x1
    2a78:      	ldrb	w27, [x3, x6]
    2a7c:      	add	x12, x24, #0x2
    2a80:      	sub	x1, x24, #0x1
    2a84:      	cmp	x12, x1
    2a88:      	b.lo	0x3998 <_mech_compact_numeric_41845_vector+0x1818>
    2a8c:      	add	x5, x24, #0x3
    2a90:      	add	x1, x24, #0x2
    2a94:      	cmp	x5, x1
    2a98:      	b.lo	0x39a4 <_mech_compact_numeric_41845_vector+0x1824>
    2a9c:      	add	x1, x24, #0x2
    2aa0:      	cmp	x1, x4
    2aa4:      	b.hs	0x39b0 <_mech_compact_numeric_41845_vector+0x1830>
    2aa8:      	add	x1, x24, #0x2
    2aac:      	ldrb	w28, [x3, x1]
    2ab0:      	sub	x1, x24, #0x1
    2ab4:      	cmp	x5, x1
    2ab8:      	b.lo	0x39c4 <_mech_compact_numeric_41845_vector+0x1844>
    2abc:      	add	x1, x24, #0x4
    2ac0:      	cmp	x1, x5
    2ac4:      	b.lo	0x39d0 <_mech_compact_numeric_41845_vector+0x1850>
    2ac8:      	cmp	x5, x4
    2acc:      	b.hs	0x39dc <_mech_compact_numeric_41845_vector+0x185c>
    2ad0:      	ldrb	w12, [x3, x5]
    2ad4:      	add	x1, x24, #0x4
    2ad8:      	sub	x5, x24, #0x1
    2adc:      	cmp	x1, x5
    2ae0:      	b.lo	0x39f0 <_mech_compact_numeric_41845_vector+0x1870>
    2ae4:      	add	x1, x24, #0x5
    2ae8:      	add	x5, x24, #0x4
    2aec:      	cmp	x1, x5
    2af0:      	b.lo	0x39fc <_mech_compact_numeric_41845_vector+0x187c>
    2af4:      	add	x1, x24, #0x4
    2af8:      	cmp	x1, x4
    2afc:      	b.hs	0x3a08 <_mech_compact_numeric_41845_vector+0x1888>
    2b00:      	add	x1, x24, #0x4
    2b04:      	ldrb	w5, [x3, x1]
    2b08:      	add	x1, x24, #0x5
    2b0c:      	sub	x6, x24, #0x1
    2b10:      	cmp	x1, x6
    2b14:      	b.lo	0x3a1c <_mech_compact_numeric_41845_vector+0x189c>
    2b18:      	add	x6, x24, #0x6
    2b1c:      	add	x1, x24, #0x5
    2b20:      	cmp	x6, x1
    2b24:      	b.lo	0x3a28 <_mech_compact_numeric_41845_vector+0x18a8>
    2b28:      	add	x1, x24, #0x5
    2b2c:      	cmp	x1, x4
    2b30:      	b.hs	0x3a34 <_mech_compact_numeric_41845_vector+0x18b4>
    2b34:      	add	x1, x24, #0x5
    2b38:      	ldrb	w6, [x3, x1]
    2b3c:      	add	x1, x24, #0x6
    2b40:      	sub	x10, x24, #0x1
    2b44:      	cmp	x1, x10
    2b48:      	b.lo	0x3a48 <_mech_compact_numeric_41845_vector+0x18c8>
    2b4c:      	add	x1, x24, #0x7
    2b50:      	add	x10, x24, #0x6
    2b54:      	cmp	x1, x10
    2b58:      	b.lo	0x3a54 <_mech_compact_numeric_41845_vector+0x18d4>
    2b5c:      	add	x1, x24, #0x6
    2b60:      	cmp	x1, x4
    2b64:      	b.hs	0x3a60 <_mech_compact_numeric_41845_vector+0x18e0>
    2b68:      	add	x1, x24, #0x6
    2b6c:      	ldrb	w1, [x3, x1]
    2b70:      	orr	x22, x22, x23, lsl #8
    2b74:      	orr	x10, x27, x28, lsl #8
    2b78:      	orr	x22, x22, x10, lsl #16
    2b7c:      	orr	x5, x12, x5, lsl #8
    2b80:      	orr	x1, x6, x1, lsl #8
    2b84:      	orr	x1, x5, x1, lsl #16
    2b88:      	orr	x1, x22, x1, lsl #32
    2b8c:      	mov	x22, x15
    2b90:      	b	0x2ba0 <_mech_compact_numeric_41845_vector+0xa20>
    2b94:      	sub	x1, x24, #0x1
    2b98:      	ldr	x1, [x3, x1]
    2b9c:      	mov	x22, x15
    2ba0:      	eor	x1, x1, x22
    2ba4:      	and	x5, x1, #0xffffff
    2ba8:      	cmp	x5, #0x0
    2bac:      	b.eq	0x2bb8 <_mech_compact_numeric_41845_vector+0xa38>
    2bb0:      	mov	x23, x13
    2bb4:      	b	0x2e3c <_mech_compact_numeric_41845_vector+0xcbc>
    2bb8:      	rbit	x1, x1
    2bbc:      	clz	x1, x1
    2bc0:      	lsr	x23, x1, #3
    2bc4:      	cmp	x23, #0x8
    2bc8:      	b.ls	0x2bd0 <_mech_compact_numeric_41845_vector+0xa50>
    2bcc:      	mov	x23, #0x8               ; =8
    2bd0:      	cmp	x23, #0x8
    2bd4:      	ccmp	x23, x14, #0x2, eq
    2bd8:      	b.hs	0x2e3c <_mech_compact_numeric_41845_vector+0xcbc>
    2bdc:      	add	x12, x11, x14
    2be0:      	cmp	x12, x11
    2be4:      	b.lo	0x3a74 <_mech_compact_numeric_41845_vector+0x18f4>
    2be8:      	sub	x1, x24, #0x1
    2bec:      	cmp	x12, x4
    2bf0:      	ccmp	x1, x11, #0x2, ls
    2bf4:      	b.hs	0x3a80 <_mech_compact_numeric_41845_vector+0x1900>
    2bf8:      	mov	x1, #0x8                ; =8
    2bfc:      	mov	x5, #-0x9               ; =-9
    2c00:      	cmp	x23, x14
    2c04:      	ccmp	x14, x1, #0x0, ls
    2c08:      	ccmp	x14, x5, #0x2, hs
    2c0c:      	b.ls	0x2c98 <_mech_compact_numeric_41845_vector+0xb18>
    2c10:      	add	x1, x23, #0x8
    2c14:      	cmp	x1, x23
    2c18:      	b.lo	0x3a90 <_mech_compact_numeric_41845_vector+0x1910>
    2c1c:      	cmp	x1, x14
    2c20:      	b.ls	0x2c30 <_mech_compact_numeric_41845_vector+0xab0>
    2c24:      	mov	x6, x11
    2c28:      	mov	x9, x14
    2c2c:      	b	0x2da8 <_mech_compact_numeric_41845_vector+0xc28>
    2c30:      	add	x1, x11, x23
    2c34:      	sub	x5, x4, #0x7
    2c38:      	cmp	x4, #0x6
    2c3c:      	csel	x6, x5, x13, hi
    2c40:      	cmp	x1, x6
    2c44:      	b.lo	0x2c50 <_mech_compact_numeric_41845_vector+0xad0>
    2c48:      	mov	x5, x13
    2c4c:      	b	0x2c54 <_mech_compact_numeric_41845_vector+0xad4>
    2c50:      	ldr	x5, [x3, x1]
    2c54:      	sub	x1, x24, #0x1
    2c58:      	add	x1, x1, x23
    2c5c:      	cmp	x1, x6
    2c60:      	b.lo	0x2c6c <_mech_compact_numeric_41845_vector+0xaec>
    2c64:      	mov	x1, x13
    2c68:      	b	0x2c70 <_mech_compact_numeric_41845_vector+0xaf0>
    2c6c:      	ldr	x1, [x3, x1]
    2c70:      	eor	x1, x1, x5
    2c74:      	cmp	x1, #0x0
    2c78:      	b.eq	0x2c90 <_mech_compact_numeric_41845_vector+0xb10>
    2c7c:      	rbit	x1, x1
    2c80:      	clz	x1, x1
    2c84:      	lsr	x1, x1, #3
    2c88:      	add	x23, x23, x1
    2c8c:      	b	0x2e3c <_mech_compact_numeric_41845_vector+0xcbc>
    2c90:      	add	x23, x23, #0x8
    2c94:      	b	0x2c10 <_mech_compact_numeric_41845_vector+0xa90>
    2c98:      	sub	x1, x14, x23
    2c9c:      	cmp	x1, #0x8
    2ca0:      	b.lo	0x2d94 <_mech_compact_numeric_41845_vector+0xc14>
    2ca4:      	sub	x1, x24, #0x1
    2ca8:      	add	x12, x3, x1
    2cac:      	ldr	x1, [x12, x23]
    2cb0:      	add	x27, x3, x11
    2cb4:      	ldr	x5, [x27, x23]
    2cb8:      	eor	x5, x1, x5
    2cbc:      	cbnz	x5, 0x2e2c <_mech_compact_numeric_41845_vector+0xcac>
    2cc0:      	add	x23, x23, #0x8
    2cc4:      	sub	x1, x14, x23
    2cc8:      	cmp	x1, #0x40
    2ccc:      	b.lo	0x2d44 <_mech_compact_numeric_41845_vector+0xbc4>
    2cd0:      	ldr	q0, [x12, x23]
    2cd4:      	ldr	q1, [x27, x23]
    2cd8:      	add	x1, x12, #0x10
    2cdc:      	ldr	q2, [x1, x23]
    2ce0:      	add	x1, x27, #0x10
    2ce4:      	ldr	q3, [x1, x23]
    2ce8:      	add	x1, x12, #0x20
    2cec:      	ldr	q4, [x1, x23]
    2cf0:      	add	x1, x27, #0x20
    2cf4:      	ldr	q5, [x1, x23]
    2cf8:      	add	x1, x12, #0x30
    2cfc:      	ldr	q6, [x1, x23]
    2d00:      	add	x1, x27, #0x30
    2d04:      	ldr	q7, [x1, x23]
    2d08:      	eor.16b	v0, v0, v1
    2d0c:      	eor.16b	v1, v2, v3
    2d10:      	orr.16b	v0, v0, v1
    2d14:      	eor.16b	v1, v4, v5
    2d18:      	orr.16b	v0, v0, v1
    2d1c:      	eor.16b	v1, v6, v7
    2d20:      	orr.16b	v0, v0, v1
    2d24:      	mov.d	x1, v0[0]
    2d28:      	mov.d	x5, v0[1]
    2d2c:      	orr	x1, x1, x5
    2d30:      	cbnz	x1, 0x2d94 <_mech_compact_numeric_41845_vector+0xc14>
    2d34:      	add	x23, x23, #0x40
    2d38:      	sub	x1, x14, #0x40
    2d3c:      	cmp	x23, x1
    2d40:      	b.ls	0x2cd0 <_mech_compact_numeric_41845_vector+0xb50>
    2d44:      	sub	x1, x14, x23
    2d48:      	cmp	x1, #0x10
    2d4c:      	b.lo	0x2d94 <_mech_compact_numeric_41845_vector+0xc14>
    2d50:      	ldr	q0, [x12, x23]
    2d54:      	ldr	q1, [x27, x23]
    2d58:      	eor.16b	v0, v0, v1
    2d5c:      	mov.d	x1, v0[0]
    2d60:      	mov.d	x5, v0[1]
    2d64:      	orr	x6, x1, x5
    2d68:      	cbnz	x6, 0x2d80 <_mech_compact_numeric_41845_vector+0xc00>
    2d6c:      	add	x23, x23, #0x10
    2d70:      	sub	x1, x14, #0x10
    2d74:      	cmp	x23, x1
    2d78:      	b.ls	0x2d50 <_mech_compact_numeric_41845_vector+0xbd0>
    2d7c:      	b	0x2d94 <_mech_compact_numeric_41845_vector+0xc14>
    2d80:      	cmp	x1, xzr
    2d84:      	csel	x5, x1, x5, ne
    2d88:      	add	x6, x23, #0x8
    2d8c:      	csel	x23, x23, x6, ne
    2d90:      	b	0x2e2c <_mech_compact_numeric_41845_vector+0xcac>
    2d94:      	add	x1, x23, #0x8
    2d98:      	cmp	x1, x14
    2d9c:      	b.ls	0x2e00 <_mech_compact_numeric_41845_vector+0xc80>
    2da0:      	mov	x6, x11
    2da4:      	mov	x9, x14
    2da8:      	cmp	x23, x14
    2dac:      	b.hs	0x2dec <_mech_compact_numeric_41845_vector+0xc6c>
    2db0:      	add	x1, x11, x23
    2db4:      	cmp	x1, x4
    2db8:      	b.lo	0x2dc4 <_mech_compact_numeric_41845_vector+0xc44>
    2dbc:      	mov	x5, x13
    2dc0:      	b	0x2dc8 <_mech_compact_numeric_41845_vector+0xc48>
    2dc4:      	ldrb	w5, [x3, x1]
    2dc8:      	sub	x1, x24, #0x1
    2dcc:      	add	x1, x1, x23
    2dd0:      	cmp	x1, x4
    2dd4:      	b.lo	0x2de0 <_mech_compact_numeric_41845_vector+0xc60>
    2dd8:      	mov	x1, x13
    2ddc:      	b	0x2de4 <_mech_compact_numeric_41845_vector+0xc64>
    2de0:      	ldrb	w1, [x3, x1]
    2de4:      	cmp	x5, x1
    2de8:      	b.eq	0x2df8 <_mech_compact_numeric_41845_vector+0xc78>
    2dec:      	mov	x11, x6
    2df0:      	mov	x14, x9
    2df4:      	b	0x2e3c <_mech_compact_numeric_41845_vector+0xcbc>
    2df8:      	add	x23, x23, #0x1
    2dfc:      	b	0x2da8 <_mech_compact_numeric_41845_vector+0xc28>
    2e00:      	add	x1, x3, x11
    2e04:      	ldr	x5, [x1, x23]
    2e08:      	mov	x1, x23
    2e0c:      	sub	x6, x24, #0x1
    2e10:      	add	x6, x3, x6
    2e14:      	ldr	x1, [x6, x1]
    2e18:      	eor	x5, x1, x5
    2e1c:      	cmp	x5, #0x0
    2e20:      	b.ne	0x2e2c <_mech_compact_numeric_41845_vector+0xcac>
    2e24:      	add	x23, x23, #0x8
    2e28:      	b	0x2d94 <_mech_compact_numeric_41845_vector+0xc14>
    2e2c:      	rbit	x1, x5
    2e30:      	clz	x1, x1
    2e34:      	lsr	x1, x1, #3
    2e38:      	add	x23, x23, x1
    2e3c:      	cmp	x23, #0x0
    2e40:      	b.ne	0x2e50 <_mech_compact_numeric_41845_vector+0xcd0>
    2e44:      	mov	x23, #0x7ff             ; =2047
    2e48:      	ldp	x28, x10, [sp, #0x68]
    2e4c:      	b	0x2ec0 <_mech_compact_numeric_41845_vector+0xd40>
    2e50:      	add	x1, x11, #0x1
    2e54:      	cmp	x1, x11
    2e58:      	b.lo	0x3a9c <_mech_compact_numeric_41845_vector+0x191c>
    2e5c:      	ldur	x28, [sp, #0x68]
    2e60:      	cmp	x23, x28
    2e64:      	b.hs	0x3aa8 <_mech_compact_numeric_41845_vector+0x1928>
    2e68:      	ldur	x10, [sp, #0x70]
    2e6c:      	ldrh	w6, [x10, x23, lsl #1]
    2e70:      	mov	x1, #0x3e               ; =62
    2e74:      	add	x5, x11, #0x1
    2e78:      	sub	x5, x5, x24
    2e7c:      	sub	x12, x5, #0x1
    2e80:      	orr	x12, x12, #0x3
    2e84:      	clz	x12, x12
    2e88:      	sub	x27, x1, x12
    2e8c:      	cmp	x6, x27
    2e90:      	b.lo	0x2eac <_mech_compact_numeric_41845_vector+0xd2c>
    2e94:      	sub	x1, x1, x12
    2e98:      	cmp	x6, x1
    2e9c:      	b.lo	0x3abc <_mech_compact_numeric_41845_vector+0x193c>
    2ea0:      	sub	x1, x12, #0x3e
    2ea4:      	add	x1, x6, x1
    2ea8:      	b	0x2eb0 <_mech_compact_numeric_41845_vector+0xd30>
    2eac:      	mov	x1, x13
    2eb0:      	mov	x6, #0x7ff              ; =2047
    2eb4:      	sub	x5, x6, x5
    2eb8:      	orr	x5, x5, x23, lsl #11
    2ebc:      	orr	x23, x5, x1, lsl #32
    2ec0:      	cmp	x21, #0x0
    2ec4:      	ccmp	x21, x24, #0x4, ne
    2ec8:      	b.eq	0x3398 <_mech_compact_numeric_41845_vector+0x1218>
    2ecc:      	sub	x1, x21, #0x1
    2ed0:      	cmp	x1, x26
    2ed4:      	cset	x1, ls
    2ed8:      	and	w1, w25, w1
    2edc:      	uxtb	w1, w1
    2ee0:      	cbnz	x1, 0x306c <_mech_compact_numeric_41845_vector+0xeec>
    2ee4:      	sub	x1, x21, #0x1
    2ee8:      	cmp	x21, x1
    2eec:      	b.lo	0x3ac8 <_mech_compact_numeric_41845_vector+0x1948>
    2ef0:      	sub	x5, x21, #0x1
    2ef4:      	cmp	x5, x4
    2ef8:      	b.hs	0x3ad4 <_mech_compact_numeric_41845_vector+0x1954>
    2efc:      	sub	x5, x21, #0x1
    2f00:      	ldrb	w24, [x3, x5]
    2f04:      	cmp	x21, x1
    2f08:      	b.lo	0x3ae8 <_mech_compact_numeric_41845_vector+0x1968>
    2f0c:      	add	x1, x21, #0x1
    2f10:      	cmp	x1, x21
    2f14:      	b.lo	0x3af4 <_mech_compact_numeric_41845_vector+0x1974>
    2f18:      	cmp	x21, x4
    2f1c:      	b.hs	0x3b00 <_mech_compact_numeric_41845_vector+0x1980>
    2f20:      	ldrb	w25, [x3, x21]
    2f24:      	add	x1, x21, #0x1
    2f28:      	sub	x5, x21, #0x1
    2f2c:      	cmp	x1, x5
    2f30:      	b.lo	0x3b14 <_mech_compact_numeric_41845_vector+0x1994>
    2f34:      	add	x1, x21, #0x2
    2f38:      	add	x5, x21, #0x1
    2f3c:      	cmp	x1, x5
    2f40:      	b.lo	0x3b20 <_mech_compact_numeric_41845_vector+0x19a0>
    2f44:      	add	x1, x21, #0x1
    2f48:      	cmp	x1, x4
    2f4c:      	b.hs	0x3b2c <_mech_compact_numeric_41845_vector+0x19ac>
    2f50:      	add	x5, x21, #0x1
    2f54:      	ldrb	w26, [x3, x5]
    2f58:      	add	x6, x21, #0x2
    2f5c:      	sub	x12, x21, #0x1
    2f60:      	cmp	x6, x12
    2f64:      	b.lo	0x3b40 <_mech_compact_numeric_41845_vector+0x19c0>
    2f68:      	add	x12, x21, #0x3
    2f6c:      	add	x1, x21, #0x2
    2f70:      	cmp	x12, x1
    2f74:      	b.lo	0x3b4c <_mech_compact_numeric_41845_vector+0x19cc>
    2f78:      	add	x1, x21, #0x2
    2f7c:      	cmp	x1, x4
    2f80:      	b.hs	0x3b58 <_mech_compact_numeric_41845_vector+0x19d8>
    2f84:      	add	x1, x21, #0x2
    2f88:      	ldrb	w27, [x3, x1]
    2f8c:      	sub	x1, x21, #0x1
    2f90:      	cmp	x12, x1
    2f94:      	b.lo	0x3b6c <_mech_compact_numeric_41845_vector+0x19ec>
    2f98:      	add	x1, x21, #0x4
    2f9c:      	cmp	x1, x12
    2fa0:      	b.lo	0x3b78 <_mech_compact_numeric_41845_vector+0x19f8>
    2fa4:      	cmp	x12, x4
    2fa8:      	b.hs	0x3b84 <_mech_compact_numeric_41845_vector+0x1a04>
    2fac:      	ldrb	w12, [x3, x12]
    2fb0:      	add	x1, x21, #0x4
    2fb4:      	sub	x5, x21, #0x1
    2fb8:      	cmp	x1, x5
    2fbc:      	b.lo	0x3b98 <_mech_compact_numeric_41845_vector+0x1a18>
    2fc0:      	add	x1, x21, #0x5
    2fc4:      	add	x5, x21, #0x4
    2fc8:      	cmp	x1, x5
    2fcc:      	b.lo	0x3ba4 <_mech_compact_numeric_41845_vector+0x1a24>
    2fd0:      	add	x1, x21, #0x4
    2fd4:      	cmp	x1, x4
    2fd8:      	b.hs	0x3bb0 <_mech_compact_numeric_41845_vector+0x1a30>
    2fdc:      	add	x1, x21, #0x4
    2fe0:      	ldrb	w5, [x3, x1]
    2fe4:      	add	x1, x21, #0x5
    2fe8:      	sub	x6, x21, #0x1
    2fec:      	cmp	x1, x6
    2ff0:      	b.lo	0x3bc4 <_mech_compact_numeric_41845_vector+0x1a44>
    2ff4:      	add	x6, x21, #0x6
    2ff8:      	add	x1, x21, #0x5
    2ffc:      	cmp	x6, x1
    3000:      	b.lo	0x3bd0 <_mech_compact_numeric_41845_vector+0x1a50>
    3004:      	add	x1, x21, #0x5
    3008:      	cmp	x1, x4
    300c:      	b.hs	0x3bdc <_mech_compact_numeric_41845_vector+0x1a5c>
    3010:      	add	x1, x21, #0x5
    3014:      	ldrb	w6, [x3, x1]
    3018:      	add	x1, x21, #0x6
    301c:      	sub	x9, x21, #0x1
    3020:      	cmp	x1, x9
    3024:      	b.lo	0x3bf0 <_mech_compact_numeric_41845_vector+0x1a70>
    3028:      	add	x1, x21, #0x7
    302c:      	add	x9, x21, #0x6
    3030:      	cmp	x1, x9
    3034:      	b.lo	0x3bfc <_mech_compact_numeric_41845_vector+0x1a7c>
    3038:      	add	x1, x21, #0x6
    303c:      	cmp	x1, x4
    3040:      	b.hs	0x3c08 <_mech_compact_numeric_41845_vector+0x1a88>
    3044:      	add	x1, x21, #0x6
    3048:      	ldrb	w1, [x3, x1]
    304c:      	orr	x24, x24, x25, lsl #8
    3050:      	orr	x9, x26, x27, lsl #8
    3054:      	orr	x24, x24, x9, lsl #16
    3058:      	orr	x5, x12, x5, lsl #8
    305c:      	orr	x1, x6, x1, lsl #8
    3060:      	orr	x1, x5, x1, lsl #16
    3064:      	orr	x1, x24, x1, lsl #32
    3068:      	b	0x3074 <_mech_compact_numeric_41845_vector+0xef4>
    306c:      	sub	x1, x21, #0x1
    3070:      	ldr	x1, [x3, x1]
    3074:      	eor	x1, x1, x22
    3078:      	and	x5, x1, #0xffffff
    307c:      	cmp	x5, #0x0
    3080:      	b.eq	0x308c <_mech_compact_numeric_41845_vector+0xf0c>
    3084:      	mov	x24, x13
    3088:      	b	0x331c <_mech_compact_numeric_41845_vector+0x119c>
    308c:      	rbit	x1, x1
    3090:      	clz	x1, x1
    3094:      	lsr	x24, x1, #3
    3098:      	cmp	x24, #0x8
    309c:      	b.ls	0x30a4 <_mech_compact_numeric_41845_vector+0xf24>
    30a0:      	mov	x24, #0x8               ; =8
    30a4:      	cmp	x24, #0x8
    30a8:      	ccmp	x24, x14, #0x2, eq
    30ac:      	b.hs	0x331c <_mech_compact_numeric_41845_vector+0x119c>
    30b0:      	add	x12, x11, x14
    30b4:      	cmp	x12, x11
    30b8:      	b.lo	0x3c1c <_mech_compact_numeric_41845_vector+0x1a9c>
    30bc:      	sub	x1, x21, #0x1
    30c0:      	cmp	x12, x4
    30c4:      	ccmp	x1, x11, #0x2, ls
    30c8:      	b.hs	0x3c28 <_mech_compact_numeric_41845_vector+0x1aa8>
    30cc:      	mov	x1, #0x8                ; =8
    30d0:      	mov	x5, #-0x9               ; =-9
    30d4:      	cmp	x24, x14
    30d8:      	ccmp	x14, x1, #0x0, ls
    30dc:      	ccmp	x14, x5, #0x2, hs
    30e0:      	b.ls	0x3168 <_mech_compact_numeric_41845_vector+0xfe8>
    30e4:      	add	x1, x24, #0x8
    30e8:      	cmp	x1, x24
    30ec:      	b.lo	0x3c38 <_mech_compact_numeric_41845_vector+0x1ab8>
    30f0:      	cmp	x1, x14
    30f4:      	b.ls	0x3100 <_mech_compact_numeric_41845_vector+0xf80>
    30f8:      	mov	x9, x11
    30fc:      	b	0x3274 <_mech_compact_numeric_41845_vector+0x10f4>
    3100:      	add	x1, x11, x24
    3104:      	sub	x5, x4, #0x7
    3108:      	cmp	x4, #0x6
    310c:      	csel	x6, x5, x13, hi
    3110:      	cmp	x1, x6
    3114:      	b.lo	0x3120 <_mech_compact_numeric_41845_vector+0xfa0>
    3118:      	mov	x5, x13
    311c:      	b	0x3124 <_mech_compact_numeric_41845_vector+0xfa4>
    3120:      	ldr	x5, [x3, x1]
    3124:      	sub	x12, x21, #0x1
    3128:      	add	x12, x12, x24
    312c:      	cmp	x12, x6
    3130:      	b.lo	0x313c <_mech_compact_numeric_41845_vector+0xfbc>
    3134:      	mov	x1, x13
    3138:      	b	0x3140 <_mech_compact_numeric_41845_vector+0xfc0>
    313c:      	ldr	x1, [x3, x12]
    3140:      	eor	x1, x1, x5
    3144:      	cmp	x1, #0x0
    3148:      	b.eq	0x3160 <_mech_compact_numeric_41845_vector+0xfe0>
    314c:      	rbit	x1, x1
    3150:      	clz	x1, x1
    3154:      	lsr	x1, x1, #3
    3158:      	add	x24, x24, x1
    315c:      	b	0x331c <_mech_compact_numeric_41845_vector+0x119c>
    3160:      	add	x24, x24, #0x8
    3164:      	b	0x30e4 <_mech_compact_numeric_41845_vector+0xf64>
    3168:      	sub	x1, x14, x24
    316c:      	cmp	x1, #0x8
    3170:      	b.lo	0x3264 <_mech_compact_numeric_41845_vector+0x10e4>
    3174:      	sub	x1, x21, #0x1
    3178:      	add	x12, x3, x1
    317c:      	ldr	x1, [x12, x24]
    3180:      	add	x25, x3, x11
    3184:      	ldr	x5, [x25, x24]
    3188:      	eor	x5, x1, x5
    318c:      	cbnz	x5, 0x330c <_mech_compact_numeric_41845_vector+0x118c>
    3190:      	add	x24, x24, #0x8
    3194:      	sub	x1, x14, x24
    3198:      	cmp	x1, #0x40
    319c:      	b.lo	0x3214 <_mech_compact_numeric_41845_vector+0x1094>
    31a0:      	ldr	q0, [x12, x24]
    31a4:      	ldr	q1, [x25, x24]
    31a8:      	add	x1, x12, #0x10
    31ac:      	ldr	q2, [x1, x24]
    31b0:      	add	x1, x25, #0x10
    31b4:      	ldr	q3, [x1, x24]
    31b8:      	add	x1, x12, #0x20
    31bc:      	ldr	q4, [x1, x24]
    31c0:      	add	x1, x25, #0x20
    31c4:      	ldr	q5, [x1, x24]
    31c8:      	add	x1, x12, #0x30
    31cc:      	ldr	q6, [x1, x24]
    31d0:      	add	x1, x25, #0x30
    31d4:      	ldr	q7, [x1, x24]
    31d8:      	eor.16b	v0, v0, v1
    31dc:      	eor.16b	v1, v2, v3
    31e0:      	orr.16b	v0, v0, v1
    31e4:      	eor.16b	v1, v4, v5
    31e8:      	orr.16b	v0, v0, v1
    31ec:      	eor.16b	v1, v6, v7
    31f0:      	orr.16b	v0, v0, v1
    31f4:      	mov.d	x1, v0[0]
    31f8:      	mov.d	x5, v0[1]
    31fc:      	orr	x1, x1, x5
    3200:      	cbnz	x1, 0x3264 <_mech_compact_numeric_41845_vector+0x10e4>
    3204:      	add	x24, x24, #0x40
    3208:      	sub	x1, x14, #0x40
    320c:      	cmp	x24, x1
    3210:      	b.ls	0x31a0 <_mech_compact_numeric_41845_vector+0x1020>
    3214:      	sub	x1, x14, x24
    3218:      	cmp	x1, #0x10
    321c:      	b.lo	0x3264 <_mech_compact_numeric_41845_vector+0x10e4>
    3220:      	ldr	q0, [x12, x24]
    3224:      	ldr	q1, [x25, x24]
    3228:      	eor.16b	v0, v0, v1
    322c:      	mov.d	x1, v0[0]
    3230:      	mov.d	x5, v0[1]
    3234:      	orr	x6, x1, x5
    3238:      	cbnz	x6, 0x3250 <_mech_compact_numeric_41845_vector+0x10d0>
    323c:      	add	x24, x24, #0x10
    3240:      	sub	x1, x14, #0x10
    3244:      	cmp	x24, x1
    3248:      	b.ls	0x3220 <_mech_compact_numeric_41845_vector+0x10a0>
    324c:      	b	0x3264 <_mech_compact_numeric_41845_vector+0x10e4>
    3250:      	cmp	x1, xzr
    3254:      	csel	x5, x1, x5, ne
    3258:      	add	x6, x24, #0x8
    325c:      	csel	x24, x24, x6, ne
    3260:      	b	0x330c <_mech_compact_numeric_41845_vector+0x118c>
    3264:      	add	x1, x24, #0x8
    3268:      	cmp	x1, x14
    326c:      	b.ls	0x32e0 <_mech_compact_numeric_41845_vector+0x1160>
    3270:      	mov	x9, x11
    3274:      	cmp	x24, x14
    3278:      	b.hs	0x32d0 <_mech_compact_numeric_41845_vector+0x1150>
    327c:      	add	x1, x11, x24
    3280:      	cmp	x1, x4
    3284:      	b.lo	0x3290 <_mech_compact_numeric_41845_vector+0x1110>
    3288:      	mov	x5, x13
    328c:      	b	0x32a0 <_mech_compact_numeric_41845_vector+0x1120>
    3290:      	add	x5, x1, #0x1
    3294:      	cmp	x5, x1
    3298:      	b.lo	0x3c44 <_mech_compact_numeric_41845_vector+0x1ac4>
    329c:      	ldrb	w5, [x3, x1]
    32a0:      	sub	x1, x21, #0x1
    32a4:      	add	x1, x1, x24
    32a8:      	cmp	x1, x4
    32ac:      	b.lo	0x32b8 <_mech_compact_numeric_41845_vector+0x1138>
    32b0:      	mov	x6, x13
    32b4:      	b	0x32c8 <_mech_compact_numeric_41845_vector+0x1148>
    32b8:      	add	x6, x24, x21
    32bc:      	cmp	x6, x1
    32c0:      	b.lo	0x3c50 <_mech_compact_numeric_41845_vector+0x1ad0>
    32c4:      	ldrb	w6, [x3, x1]
    32c8:      	cmp	x5, x6
    32cc:      	b.eq	0x32d8 <_mech_compact_numeric_41845_vector+0x1158>
    32d0:      	mov	x11, x9
    32d4:      	b	0x331c <_mech_compact_numeric_41845_vector+0x119c>
    32d8:      	add	x24, x24, #0x1
    32dc:      	b	0x3274 <_mech_compact_numeric_41845_vector+0x10f4>
    32e0:      	add	x1, x3, x11
    32e4:      	ldr	x5, [x1, x24]
    32e8:      	mov	x1, x24
    32ec:      	sub	x6, x21, #0x1
    32f0:      	add	x6, x3, x6
    32f4:      	ldr	x1, [x6, x1]
    32f8:      	eor	x5, x1, x5
    32fc:      	cmp	x5, #0x0
    3300:      	b.ne	0x330c <_mech_compact_numeric_41845_vector+0x118c>
    3304:      	add	x24, x24, #0x8
    3308:      	b	0x3264 <_mech_compact_numeric_41845_vector+0x10e4>
    330c:      	rbit	x1, x5
    3310:      	clz	x1, x1
    3314:      	lsr	x1, x1, #3
    3318:      	add	x24, x24, x1
    331c:      	cmp	x24, #0x0
    3320:      	b.ne	0x332c <_mech_compact_numeric_41845_vector+0x11ac>
    3324:      	mov	x0, #0x7ff              ; =2047
    3328:      	b	0x338c <_mech_compact_numeric_41845_vector+0x120c>
    332c:      	add	x1, x11, #0x1
    3330:      	cmp	x1, x11
    3334:      	b.lo	0x3c5c <_mech_compact_numeric_41845_vector+0x1adc>
    3338:      	cmp	x24, x28
    333c:      	b.hs	0x3c68 <_mech_compact_numeric_41845_vector+0x1ae8>
    3340:      	ldrh	w6, [x10, x24, lsl #1]
    3344:      	mov	x1, #0x3e               ; =62
    3348:      	add	x5, x11, #0x1
    334c:      	sub	x5, x5, x21
    3350:      	sub	x9, x5, #0x1
    3354:      	orr	x9, x9, #0x3
    3358:      	clz	x12, x9
    335c:      	sub	x9, x1, x12
    3360:      	cmp	x6, x9
    3364:      	b.lo	0x337c <_mech_compact_numeric_41845_vector+0x11fc>
    3368:      	sub	x1, x1, x12
    336c:      	cmp	x6, x1
    3370:      	b.lo	0x3c7c <_mech_compact_numeric_41845_vector+0x1afc>
    3374:      	sub	x1, x12, #0x3e
    3378:      	add	x13, x6, x1
    337c:      	mov	x9, #0x7ff              ; =2047
    3380:      	sub	x9, x9, x5
    3384:      	orr	x9, x9, x24, lsl #11
    3388:      	orr	x0, x9, x13, lsl #32
    338c:      	cmp	x23, x0
    3390:      	b.hs	0x3398 <_mech_compact_numeric_41845_vector+0x1218>
    3394:      	mov	x23, x0
    3398:      	cmp	x20, x8
    339c:      	b.hs	0x3c88 <_mech_compact_numeric_41845_vector+0x1b08>
    33a0:      	add	w0, w11, #0x1
    33a4:      	strh	w0, [x7, x19, lsl #1]
    33a8:      	and	x0, x15, #0xffffffffff
    33ac:      	mov	x1, #0x7c15             ; =31765
    33b0:      	movk	x1, #0x7f4a, lsl #16
    33b4:      	movk	x1, #0x79b9, lsl #32
    33b8:      	movk	x1, #0x9e37, lsl #48
    33bc:      	mul	x0, x0, x1
    33c0:      	lsr	x0, x0, #52
    33c4:      	add	x0, x0, #0x1, lsl #12   ; =0x1000
    33c8:      	cmp	x0, x8
    33cc:      	b.hs	0x3c9c <_mech_compact_numeric_41845_vector+0x1b1c>
    33d0:      	add	w1, w11, #0x1
    33d4:      	strh	w1, [x7, x0, lsl #1]
    33d8:      	lsr	x0, x23, #32
    33dc:      	cmp	x0, #0x0
    33e0:      	b.ne	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    33e4:      	and	x0, x22, #0xff
    33e8:      	add	x0, x0, #0x2, lsl #12   ; =0x2000
    33ec:      	cmp	x0, x8
    33f0:      	b.hs	0x3cb0 <_mech_compact_numeric_41845_vector+0x1b30>
    33f4:      	and	x1, x22, #0xff
    33f8:      	add	x1, x1, x1
    33fc:      	add	x1, x1, #0x4, lsl #12   ; =0x4000
    3400:      	ldrh	w5, [x7, x1]
    3404:      	cmp	x0, x8
    3408:      	b.hs	0x3cc4 <_mech_compact_numeric_41845_vector+0x1b44>
    340c:      	add	w12, w5, #0x1
    3410:      	strh	w12, [x7, x1]
    3414:      	lsr	x0, x23, #32
    3418:      	mov	x1, #0x0                ; =0
    341c:      	cmp	x0, #0x0
    3420:      	cset	x0, eq
    3424:      	ldur	x5, [sp, #0x60]
    3428:      	and	w5, w5, w0
    342c:      	mov	x0, #0x1                ; =1
    3430:      	tbnz	w5, #0x0, 0x3464 <_mech_compact_numeric_41845_vector+0x12e4>
    3434:      	str	x23, [x2, #0x28]
    3438:      	str	x11, [x2, #0x30]
    343c:      	mov	x0, x1
    3440:      	add	sp, sp, #0x90
    3444:      	ldp	x19, x20, [sp], #0x10
    3448:      	ldp	x21, x22, [sp], #0x10
    344c:      	ldp	x23, x24, [sp], #0x10
    3450:      	ldp	x25, x26, [sp], #0x10
    3454:      	ldp	x27, x28, [sp], #0x10
    3458:      	ldp	x29, x30, [sp], #0x10
    345c:      	autibsp
    3460:      	ret
    3464:      	add	x1, x11, #0x1
    3468:      	cmp	x1, x11
    346c:      	b.lo	0x3cd8 <_mech_compact_numeric_41845_vector+0x1b58>
    3470:      	add	x11, x11, #0x1
    3474:      	stp	x28, x10, [sp, #0x68]
    3478:      	b	0x21f8 <_mech_compact_numeric_41845_vector+0x78>
    347c:      	mov	x5, #0xa37f             ; =41855
    3480:      	str	x5, [x2]
    3484:      	mov	x0, #0x1                ; =1
    3488:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    348c:      	mov	x0, #0xa38d             ; =41869
    3490:      	str	x0, [x2]
    3494:      	mov	x0, #0x1                ; =1
    3498:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    349c:      	mov	x1, #0xa744             ; =42820
    34a0:      	str	x1, [x2]
    34a4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34a8:      	mov	x0, #0xa745             ; =42821
    34ac:      	str	x0, [x2]
    34b0:      	mov	w0, #0x9301             ; =37633
    34b4:      	movk	w0, #0x1, lsl #16
    34b8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34bc:      	mov	x3, #0xa747             ; =42823
    34c0:      	str	x3, [x2]
    34c4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34c8:      	mov	x8, #0xa748             ; =42824
    34cc:      	str	x8, [x2]
    34d0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34d4:      	mov	x14, #0xa749            ; =42825
    34d8:      	str	x14, [x2]
    34dc:      	mov	w0, #0x9301             ; =37633
    34e0:      	movk	w0, #0x1, lsl #16
    34e4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34e8:      	mov	x1, #0xa74c             ; =42828
    34ec:      	str	x1, [x2]
    34f0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    34f4:      	mov	x1, #0xa74d             ; =42829
    34f8:      	str	x1, [x2]
    34fc:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3500:      	mov	x0, #0xa74e             ; =42830
    3504:      	str	x0, [x2]
    3508:      	mov	w0, #0x9301             ; =37633
    350c:      	movk	w0, #0x1, lsl #16
    3510:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3514:      	mov	x1, #0xa72a             ; =42794
    3518:      	str	x1, [x2]
    351c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3520:      	mov	x0, #0xa72b             ; =42795
    3524:      	str	x0, [x2]
    3528:      	mov	w0, #0x9301             ; =37633
    352c:      	movk	w0, #0x1, lsl #16
    3530:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3534:      	mov	x1, #0xa72d             ; =42797
    3538:      	str	x1, [x2]
    353c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3540:      	mov	x3, #0xa72e             ; =42798
    3544:      	str	x3, [x2]
    3548:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    354c:      	mov	x8, #0xa72f             ; =42799
    3550:      	str	x8, [x2]
    3554:      	mov	w0, #0x9301             ; =37633
    3558:      	movk	w0, #0x1, lsl #16
    355c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3560:      	mov	x1, #0xa733             ; =42803
    3564:      	str	x1, [x2]
    3568:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    356c:      	mov	x1, #0xa734             ; =42804
    3570:      	str	x1, [x2]
    3574:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3578:      	mov	x0, #0xa735             ; =42805
    357c:      	str	x0, [x2]
    3580:      	mov	w0, #0x9301             ; =37633
    3584:      	movk	w0, #0x1, lsl #16
    3588:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    358c:      	mov	x1, #0xa737             ; =42807
    3590:      	str	x1, [x2]
    3594:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3598:      	mov	x1, #0xa738             ; =42808
    359c:      	str	x1, [x2]
    35a0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35a4:      	mov	x0, #0xa739             ; =42809
    35a8:      	str	x0, [x2]
    35ac:      	mov	w0, #0x9301             ; =37633
    35b0:      	movk	w0, #0x1, lsl #16
    35b4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35b8:      	mov	x12, #0xa761            ; =42849
    35bc:      	str	x12, [x2]
    35c0:      	mov	w0, #0x9301             ; =37633
    35c4:      	movk	w0, #0x1, lsl #16
    35c8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35cc:      	mov	x1, #0xa7c4             ; =42948
    35d0:      	str	x1, [x2]
    35d4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35d8:      	mov	x0, #0xa7c5             ; =42949
    35dc:      	str	x0, [x2]
    35e0:      	mov	w0, #0x9301             ; =37633
    35e4:      	movk	w0, #0x1, lsl #16
    35e8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35ec:      	mov	x1, #0xa7c7             ; =42951
    35f0:      	str	x1, [x2]
    35f4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    35f8:      	mov	x3, #0xa7c8             ; =42952
    35fc:      	str	x3, [x2]
    3600:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3604:      	mov	x8, #0xa7c9             ; =42953
    3608:      	str	x8, [x2]
    360c:      	mov	w0, #0x9301             ; =37633
    3610:      	movk	w0, #0x1, lsl #16
    3614:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3618:      	mov	x1, #0xa7cd             ; =42957
    361c:      	str	x1, [x2]
    3620:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3624:      	mov	x1, #0xa7ce             ; =42958
    3628:      	str	x1, [x2]
    362c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3630:      	mov	x0, #0xa7cf             ; =42959
    3634:      	str	x0, [x2]
    3638:      	mov	w0, #0x9301             ; =37633
    363c:      	movk	w0, #0x1, lsl #16
    3640:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3644:      	mov	x1, #0xa7d1             ; =42961
    3648:      	str	x1, [x2]
    364c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3650:      	mov	x1, #0xa7d2             ; =42962
    3654:      	str	x1, [x2]
    3658:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    365c:      	mov	x0, #0xa7d3             ; =42963
    3660:      	str	x0, [x2]
    3664:      	mov	w0, #0x9301             ; =37633
    3668:      	movk	w0, #0x1, lsl #16
    366c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3670:      	mov	x1, #0xa7de             ; =42974
    3674:      	str	x1, [x2]
    3678:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    367c:      	mov	x3, #0xa7df             ; =42975
    3680:      	str	x3, [x2]
    3684:      	mov	w0, #0x9301             ; =37633
    3688:      	movk	w0, #0x1, lsl #16
    368c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3690:      	mov	x8, #0xa7e1             ; =42977
    3694:      	str	x8, [x2]
    3698:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    369c:      	mov	x13, #0xa7e2            ; =42978
    36a0:      	str	x13, [x2]
    36a4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36a8:      	mov	x0, #0xa7e3             ; =42979
    36ac:      	str	x0, [x2]
    36b0:      	mov	w0, #0x9301             ; =37633
    36b4:      	movk	w0, #0x1, lsl #16
    36b8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36bc:      	mov	x1, #0xa7e6             ; =42982
    36c0:      	str	x1, [x2]
    36c4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36c8:      	mov	x1, #0xa7e7             ; =42983
    36cc:      	str	x1, [x2]
    36d0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36d4:      	mov	x0, #0xa7e8             ; =42984
    36d8:      	str	x0, [x2]
    36dc:      	mov	w0, #0x9301             ; =37633
    36e0:      	movk	w0, #0x1, lsl #16
    36e4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36e8:      	mov	x1, #0xa808             ; =43016
    36ec:      	str	x1, [x2]
    36f0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    36f4:      	mov	x0, #0xa80f             ; =43023
    36f8:      	str	x0, [x2]
    36fc:      	mov	x0, #0x9                ; =9
    3700:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3704:      	mov	x1, #0xa81d             ; =43037
    3708:      	str	x1, [x2]
    370c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3710:      	mov	x1, #0xa83f             ; =43071
    3714:      	str	x1, [x2]
    3718:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    371c:      	mov	x1, #0xa84d             ; =43085
    3720:      	str	x1, [x2]
    3724:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3728:      	mov	x4, #0xa90b             ; =43275
    372c:      	str	x4, [x2]
    3730:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3734:      	mov	x0, #0xa915             ; =43285
    3738:      	str	x0, [x2]
    373c:      	mov	w0, #0x9301             ; =37633
    3740:      	movk	w0, #0x1, lsl #16
    3744:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3748:      	mov	x1, #0xa91f             ; =43295
    374c:      	str	x1, [x2]
    3750:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3754:      	mov	x15, #0xaaf3            ; =43763
    3758:      	str	x15, [x2]
    375c:      	mov	w0, #0x9301             ; =37633
    3760:      	movk	w0, #0x1, lsl #16
    3764:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3768:      	mov	x0, #0xaaf6             ; =43766
    376c:      	str	x0, [x2]
    3770:      	mov	w0, #0x9301             ; =37633
    3774:      	movk	w0, #0x1, lsl #16
    3778:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    377c:      	mov	x0, #0xab00             ; =43776
    3780:      	str	x0, [x2]
    3784:      	mov	w0, #0x9301             ; =37633
    3788:      	movk	w0, #0x1, lsl #16
    378c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3790:      	mov	x0, #0xab05             ; =43781
    3794:      	str	x0, [x2]
    3798:      	mov	w0, #0x9301             ; =37633
    379c:      	movk	w0, #0x1, lsl #16
    37a0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37a4:      	mov	x1, #0xa39d             ; =41885
    37a8:      	str	x1, [x2]
    37ac:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37b0:      	mov	x0, #0xa39e             ; =41886
    37b4:      	str	x0, [x2]
    37b8:      	mov	w0, #0x9301             ; =37633
    37bc:      	movk	w0, #0x1, lsl #16
    37c0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37c4:      	mov	x1, #0xa3a0             ; =41888
    37c8:      	str	x1, [x2]
    37cc:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37d0:      	mov	x1, #0xa3a1             ; =41889
    37d4:      	str	x1, [x2]
    37d8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37dc:      	mov	x0, #0xa3a2             ; =41890
    37e0:      	str	x0, [x2]
    37e4:      	mov	w0, #0x9301             ; =37633
    37e8:      	movk	w0, #0x1, lsl #16
    37ec:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37f0:      	mov	x1, #0xa3a6             ; =41894
    37f4:      	str	x1, [x2]
    37f8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    37fc:      	mov	x3, #0xa3a7             ; =41895
    3800:      	str	x3, [x2]
    3804:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3808:      	mov	x8, #0xa3a8             ; =41896
    380c:      	str	x8, [x2]
    3810:      	mov	w0, #0x9301             ; =37633
    3814:      	movk	w0, #0x1, lsl #16
    3818:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    381c:      	mov	x14, #0xa3aa            ; =41898
    3820:      	str	x14, [x2]
    3824:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3828:      	mov	x1, #0xa3ab             ; =41899
    382c:      	str	x1, [x2]
    3830:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3834:      	mov	x0, #0xa3ac             ; =41900
    3838:      	str	x0, [x2]
    383c:      	mov	w0, #0x9301             ; =37633
    3840:      	movk	w0, #0x1, lsl #16
    3844:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3848:      	mov	x1, #0xa3b0             ; =41904
    384c:      	str	x1, [x2]
    3850:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3854:      	mov	x1, #0xa3b1             ; =41905
    3858:      	str	x1, [x2]
    385c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3860:      	mov	x0, #0xa3b2             ; =41906
    3864:      	str	x0, [x2]
    3868:      	mov	w0, #0x9301             ; =37633
    386c:      	movk	w0, #0x1, lsl #16
    3870:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3874:      	mov	x1, #0xa3b4             ; =41908
    3878:      	str	x1, [x2]
    387c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3880:      	mov	x1, #0xa3b5             ; =41909
    3884:      	str	x1, [x2]
    3888:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    388c:      	mov	x0, #0xa3b6             ; =41910
    3890:      	str	x0, [x2]
    3894:      	mov	w0, #0x9301             ; =37633
    3898:      	movk	w0, #0x1, lsl #16
    389c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38a0:      	mov	x6, #0xa3ba             ; =41914
    38a4:      	str	x6, [x2]
    38a8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38ac:      	mov	x11, #0xa3bb            ; =41915
    38b0:      	str	x11, [x2]
    38b4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38b8:      	mov	x0, #0xa3bc             ; =41916
    38bc:      	str	x0, [x2]
    38c0:      	mov	w0, #0x9301             ; =37633
    38c4:      	movk	w0, #0x1, lsl #16
    38c8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38cc:      	mov	x1, #0xa3be             ; =41918
    38d0:      	str	x1, [x2]
    38d4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38d8:      	mov	x1, #0xa3bf             ; =41919
    38dc:      	str	x1, [x2]
    38e0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38e4:      	mov	x0, #0xa3c0             ; =41920
    38e8:      	str	x0, [x2]
    38ec:      	mov	w0, #0x9301             ; =37633
    38f0:      	movk	w0, #0x1, lsl #16
    38f4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    38f8:      	mov	x0, #0xa3d6             ; =41942
    38fc:      	str	x0, [x2]
    3900:      	mov	w0, #0x9301             ; =37633
    3904:      	movk	w0, #0x1, lsl #16
    3908:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    390c:      	mov	x13, #0xa3dd            ; =41949
    3910:      	str	x13, [x2]
    3914:      	mov	w0, #0x9301             ; =37633
    3918:      	movk	w0, #0x1, lsl #16
    391c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3920:      	mov	x1, #0xa3e5             ; =41957
    3924:      	str	x1, [x2]
    3928:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    392c:      	mov	x0, #0xa3e6             ; =41958
    3930:      	str	x0, [x2]
    3934:      	mov	w0, #0x9301             ; =37633
    3938:      	movk	w0, #0x1, lsl #16
    393c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3940:      	mov	x1, #0xa3e8             ; =41960
    3944:      	str	x1, [x2]
    3948:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    394c:      	mov	x1, #0xa3e9             ; =41961
    3950:      	str	x1, [x2]
    3954:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3958:      	mov	x0, #0xa3ea             ; =41962
    395c:      	str	x0, [x2]
    3960:      	mov	w0, #0x9301             ; =37633
    3964:      	movk	w0, #0x1, lsl #16
    3968:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    396c:      	mov	x1, #0xa3ee             ; =41966
    3970:      	str	x1, [x2]
    3974:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3978:      	mov	x1, #0xa3ef             ; =41967
    397c:      	str	x1, [x2]
    3980:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3984:      	mov	x4, #0xa3f0             ; =41968
    3988:      	str	x4, [x2]
    398c:      	mov	w0, #0x9301             ; =37633
    3990:      	movk	w0, #0x1, lsl #16
    3994:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3998:      	mov	x10, #0xa3f2            ; =41970
    399c:      	str	x10, [x2]
    39a0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39a4:      	mov	x15, #0xa3f3            ; =41971
    39a8:      	str	x15, [x2]
    39ac:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39b0:      	mov	x0, #0xa3f4             ; =41972
    39b4:      	str	x0, [x2]
    39b8:      	mov	w0, #0x9301             ; =37633
    39bc:      	movk	w0, #0x1, lsl #16
    39c0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39c4:      	mov	x1, #0xa3f8             ; =41976
    39c8:      	str	x1, [x2]
    39cc:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39d0:      	mov	x1, #0xa3f9             ; =41977
    39d4:      	str	x1, [x2]
    39d8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39dc:      	mov	x0, #0xa3fa             ; =41978
    39e0:      	str	x0, [x2]
    39e4:      	mov	w0, #0x9301             ; =37633
    39e8:      	movk	w0, #0x1, lsl #16
    39ec:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39f0:      	mov	x1, #0xa3fc             ; =41980
    39f4:      	str	x1, [x2]
    39f8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    39fc:      	mov	x1, #0xa3fd             ; =41981
    3a00:      	str	x1, [x2]
    3a04:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a08:      	mov	x0, #0xa3fe             ; =41982
    3a0c:      	str	x0, [x2]
    3a10:      	mov	w0, #0x9301             ; =37633
    3a14:      	movk	w0, #0x1, lsl #16
    3a18:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a1c:      	mov	x3, #0xa402             ; =41986
    3a20:      	str	x3, [x2]
    3a24:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a28:      	mov	x7, #0xa403             ; =41987
    3a2c:      	str	x7, [x2]
    3a30:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a34:      	mov	x13, #0xa404            ; =41988
    3a38:      	str	x13, [x2]
    3a3c:      	mov	w0, #0x9301             ; =37633
    3a40:      	movk	w0, #0x1, lsl #16
    3a44:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a48:      	mov	x1, #0xa406             ; =41990
    3a4c:      	str	x1, [x2]
    3a50:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a54:      	mov	x1, #0xa407             ; =41991
    3a58:      	str	x1, [x2]
    3a5c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a60:      	mov	x0, #0xa408             ; =41992
    3a64:      	str	x0, [x2]
    3a68:      	mov	w0, #0x9301             ; =37633
    3a6c:      	movk	w0, #0x1, lsl #16
    3a70:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a74:      	mov	x12, #0xa42b            ; =42027
    3a78:      	str	x12, [x2]
    3a7c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a80:      	mov	x0, #0xa432             ; =42034
    3a84:      	str	x0, [x2]
    3a88:      	mov	x0, #0x9                ; =9
    3a8c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a90:      	mov	x1, #0xa440             ; =42048
    3a94:      	str	x1, [x2]
    3a98:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3a9c:      	mov	x1, #0xa52e             ; =42286
    3aa0:      	str	x1, [x2]
    3aa4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3aa8:      	mov	x0, #0xa538             ; =42296
    3aac:      	str	x0, [x2]
    3ab0:      	mov	w0, #0x9301             ; =37633
    3ab4:      	movk	w0, #0x1, lsl #16
    3ab8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3abc:      	mov	x1, #0xa542             ; =42306
    3ac0:      	str	x1, [x2]
    3ac4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3ac8:      	mov	x1, #0xa557             ; =42327
    3acc:      	str	x1, [x2]
    3ad0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3ad4:      	mov	x0, #0xa558             ; =42328
    3ad8:      	str	x0, [x2]
    3adc:      	mov	w0, #0x9301             ; =37633
    3ae0:      	movk	w0, #0x1, lsl #16
    3ae4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3ae8:      	mov	x1, #0xa55a             ; =42330
    3aec:      	str	x1, [x2]
    3af0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3af4:      	mov	x1, #0xa55b             ; =42331
    3af8:      	str	x1, [x2]
    3afc:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b00:      	mov	x0, #0xa55c             ; =42332
    3b04:      	str	x0, [x2]
    3b08:      	mov	w0, #0x9301             ; =37633
    3b0c:      	movk	w0, #0x1, lsl #16
    3b10:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b14:      	mov	x1, #0xa560             ; =42336
    3b18:      	str	x1, [x2]
    3b1c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b20:      	mov	x1, #0xa561             ; =42337
    3b24:      	str	x1, [x2]
    3b28:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b2c:      	mov	x3, #0xa562             ; =42338
    3b30:      	str	x3, [x2]
    3b34:      	mov	w0, #0x9301             ; =37633
    3b38:      	movk	w0, #0x1, lsl #16
    3b3c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b40:      	mov	x8, #0xa564             ; =42340
    3b44:      	str	x8, [x2]
    3b48:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b4c:      	mov	x13, #0xa565            ; =42341
    3b50:      	str	x13, [x2]
    3b54:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b58:      	mov	x0, #0xa566             ; =42342
    3b5c:      	str	x0, [x2]
    3b60:      	mov	w0, #0x9301             ; =37633
    3b64:      	movk	w0, #0x1, lsl #16
    3b68:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b6c:      	mov	x1, #0xa56a             ; =42346
    3b70:      	str	x1, [x2]
    3b74:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b78:      	mov	x1, #0xa56b             ; =42347
    3b7c:      	str	x1, [x2]
    3b80:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b84:      	mov	x0, #0xa56c             ; =42348
    3b88:      	str	x0, [x2]
    3b8c:      	mov	w0, #0x9301             ; =37633
    3b90:      	movk	w0, #0x1, lsl #16
    3b94:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3b98:      	mov	x1, #0xa56e             ; =42350
    3b9c:      	str	x1, [x2]
    3ba0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3ba4:      	mov	x1, #0xa56f             ; =42351
    3ba8:      	str	x1, [x2]
    3bac:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bb0:      	mov	x0, #0xa570             ; =42352
    3bb4:      	str	x0, [x2]
    3bb8:      	mov	w0, #0x9301             ; =37633
    3bbc:      	movk	w0, #0x1, lsl #16
    3bc0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bc4:      	mov	x1, #0xa574             ; =42356
    3bc8:      	str	x1, [x2]
    3bcc:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bd0:      	mov	x5, #0xa575             ; =42357
    3bd4:      	str	x5, [x2]
    3bd8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bdc:      	mov	x11, #0xa576            ; =42358
    3be0:      	str	x11, [x2]
    3be4:      	mov	w0, #0x9301             ; =37633
    3be8:      	movk	w0, #0x1, lsl #16
    3bec:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bf0:      	mov	x1, #0xa578             ; =42360
    3bf4:      	str	x1, [x2]
    3bf8:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3bfc:      	mov	x1, #0xa579             ; =42361
    3c00:      	str	x1, [x2]
    3c04:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c08:      	mov	x0, #0xa57a             ; =42362
    3c0c:      	str	x0, [x2]
    3c10:      	mov	w0, #0x9301             ; =37633
    3c14:      	movk	w0, #0x1, lsl #16
    3c18:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c1c:      	mov	x10, #0xa59d            ; =42397
    3c20:      	str	x10, [x2]
    3c24:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c28:      	mov	x0, #0xa5a4             ; =42404
    3c2c:      	str	x0, [x2]
    3c30:      	mov	x0, #0x9                ; =9
    3c34:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c38:      	mov	x1, #0xa5b2             ; =42418
    3c3c:      	str	x1, [x2]
    3c40:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c44:      	mov	x1, #0xa5d4             ; =42452
    3c48:      	str	x1, [x2]
    3c4c:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c50:      	mov	x3, #0xa5e2             ; =42466
    3c54:      	str	x3, [x2]
    3c58:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c5c:      	mov	x1, #0xa6a0             ; =42656
    3c60:      	str	x1, [x2]
    3c64:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c68:      	mov	x0, #0xa6aa             ; =42666
    3c6c:      	str	x0, [x2]
    3c70:      	mov	w0, #0x9301             ; =37633
    3c74:      	movk	w0, #0x1, lsl #16
    3c78:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c7c:      	mov	x1, #0xa6b4             ; =42676
    3c80:      	str	x1, [x2]
    3c84:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c88:      	mov	x0, #0xa6d0             ; =42704
    3c8c:      	str	x0, [x2]
    3c90:      	mov	w0, #0x9301             ; =37633
    3c94:      	movk	w0, #0x1, lsl #16
    3c98:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3c9c:      	mov	x0, #0xa6d3             ; =42707
    3ca0:      	str	x0, [x2]
    3ca4:      	mov	w0, #0x9301             ; =37633
    3ca8:      	movk	w0, #0x1, lsl #16
    3cac:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3cb0:      	mov	x0, #0xa6dd             ; =42717
    3cb4:      	str	x0, [x2]
    3cb8:      	mov	w0, #0x9301             ; =37633
    3cbc:      	movk	w0, #0x1, lsl #16
    3cc0:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3cc4:      	mov	x9, #0xa6e2             ; =42722
    3cc8:      	str	x9, [x2]
    3ccc:      	mov	w0, #0x9301             ; =37633
    3cd0:      	movk	w0, #0x1, lsl #16
    3cd4:      	b	0x3ce0 <_mech_compact_numeric_41845_vector+0x1b60>
    3cd8:      	mov	x1, #0xab1f             ; =43807
    3cdc:      	str	x1, [x2]
    3ce0:      	ldr	x1, [x2]
    3ce4:      	add	sp, sp, #0x90
    3ce8:      	ldp	x19, x20, [sp], #0x10
    3cec:      	ldp	x21, x22, [sp], #0x10
    3cf0:      	ldp	x23, x24, [sp], #0x10
    3cf4:      	ldp	x25, x26, [sp], #0x10
    3cf8:      	ldp	x27, x28, [sp], #0x10
    3cfc:      	ldp	x29, x30, [sp], #0x10
    3d00:      	autibsp
    3d04:      	ret
		...
