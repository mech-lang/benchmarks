0000000000002180 <_mech_compact_numeric_41845_vector>:
    2180:      	pacibsp
    2184:      	stp	x29, x30, [sp, #-0x10]!
    2188:      	mov	x29, sp
    218c:      	stp	x27, x28, [sp, #-0x10]!
    2190:      	stp	x25, x26, [sp, #-0x10]!
    2194:      	stp	x23, x24, [sp, #-0x10]!
    2198:      	stp	x21, x22, [sp, #-0x10]!
    219c:      	stp	x19, x20, [sp, #-0x10]!
    21a0:      	sub	sp, sp, #0x80
    21a4:      	ldr	x0, [x1, #0x70]
    21a8:      	ldr	x0, [x1, #0x78]
    21ac:      	ldr	x10, [x1]
    21b0:      	ldr	x5, [x1, #0x8]
    21b4:      	ldr	x3, [x1, #0x10]
    21b8:      	ldr	x4, [x1, #0x18]
    21bc:      	ldr	x6, [x1, #0x20]
    21c0:      	stur	x6, [sp, #0x70]
    21c4:      	ldr	x8, [x1, #0x28]
    21c8:      	stur	x8, [sp, #0x68]
    21cc:      	ldr	x7, [x1, #0x30]
    21d0:      	ldr	x0, [x1, #0x38]
    21d4:      	ldr	x0, [x1, #0x40]
    21d8:      	ldr	x0, [x1, #0x48]
    21dc:      	ldr	x8, [x1, #0x50]
    21e0:      	ldr	x9, [x1, #0x58]
    21e4:      	ldr	x0, [x1, #0x60]
    21e8:      	ldr	x0, [x1, #0x68]
    21ec:      	cmp	x5, x10
    21f0:      	b.lo	0x33bc <_mech_compact_numeric_41845_vector+0x123c>
    21f4:      	sub	x13, x5, x10
    21f8:      	cmp	x13, #0x2
    21fc:      	cset	x0, hi
    2200:      	stur	x0, [sp, #0x60]
    2204:      	cmp	x13, #0x2
    2208:      	b.hi	0x2214 <_mech_compact_numeric_41845_vector+0x94>
    220c:      	mov	x21, #0x0               ; =0
    2210:      	b	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    2214:      	mov	x12, #0x0               ; =0
    2218:      	cmp	x5, x10
    221c:      	b.hs	0x2228 <_mech_compact_numeric_41845_vector+0xa8>
    2220:      	mov	x21, x12
    2224:      	b	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    2228:      	cmp	x5, x10
    222c:      	b.lo	0x33cc <_mech_compact_numeric_41845_vector+0x124c>
    2230:      	cmp	x13, #0x8
    2234:      	b.hs	0x2774 <_mech_compact_numeric_41845_vector+0x5f4>
    2238:      	cmp	x13, #0x2
    223c:      	b.hi	0x2248 <_mech_compact_numeric_41845_vector+0xc8>
    2240:      	mov	x21, x12
    2244:      	b	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    2248:      	cmp	x13, #0x4
    224c:      	b.hs	0x22d8 <_mech_compact_numeric_41845_vector+0x158>
    2250:      	mov	x0, #0x1                ; =1
    2254:      	add	x11, x10, #0x1
    2258:      	cmp	x11, x10
    225c:      	b.lo	0x33dc <_mech_compact_numeric_41845_vector+0x125c>
    2260:      	cmp	x10, x4
    2264:      	b.hs	0x33e8 <_mech_compact_numeric_41845_vector+0x1268>
    2268:      	ldrb	w14, [x3, x10]
    226c:      	cmp	x11, x10
    2270:      	b.lo	0x33fc <_mech_compact_numeric_41845_vector+0x127c>
    2274:      	add	x1, x10, #0x2
    2278:      	add	x11, x10, #0x1
    227c:      	cmp	x1, x11
    2280:      	b.lo	0x3408 <_mech_compact_numeric_41845_vector+0x1288>
    2284:      	add	x1, x10, #0x1
    2288:      	cmp	x1, x4
    228c:      	b.hs	0x3414 <_mech_compact_numeric_41845_vector+0x1294>
    2290:      	add	x1, x10, #0x1
    2294:      	ldrb	w11, [x3, x1]
    2298:      	add	x1, x10, #0x2
    229c:      	cmp	x1, x10
    22a0:      	b.lo	0x3428 <_mech_compact_numeric_41845_vector+0x12a8>
    22a4:      	add	x1, x10, #0x3
    22a8:      	add	x15, x10, #0x2
    22ac:      	cmp	x1, x15
    22b0:      	b.lo	0x3434 <_mech_compact_numeric_41845_vector+0x12b4>
    22b4:      	add	x0, x10, #0x2
    22b8:      	cmp	x0, x4
    22bc:      	b.hs	0x3440 <_mech_compact_numeric_41845_vector+0x12c0>
    22c0:      	add	x0, x10, #0x2
    22c4:      	ldrb	w0, [x3, x0]
    22c8:      	lsl	x0, x0, #16
    22cc:      	orr	x0, x0, x11, lsl #8
    22d0:      	orr	x14, x14, x0
    22d4:      	b	0x23a0 <_mech_compact_numeric_41845_vector+0x220>
    22d8:      	mov	x0, #0x1                ; =1
    22dc:      	ldur	x1, [sp, #0x70]
    22e0:      	cmp	x1, #0x1
    22e4:      	ldur	x6, [sp, #0x68]
    22e8:      	ccmp	x6, x0, #0x4, ne
    22ec:      	cset	x11, eq
    22f0:      	cmp	x4, #0x4
    22f4:      	cset	x14, hs
    22f8:      	and	w11, w11, w14
    22fc:      	sub	x14, x4, #0x4
    2300:      	cmp	x10, x14
    2304:      	cset	x14, ls
    2308:      	and	w11, w11, w14
    230c:      	uxtb	w11, w11
    2310:      	cbnz	x11, 0x239c <_mech_compact_numeric_41845_vector+0x21c>
    2314:      	add	x14, x10, #0x1
    2318:      	cmp	x14, x10
    231c:      	b.lo	0x3454 <_mech_compact_numeric_41845_vector+0x12d4>
    2320:      	cmp	x10, x4
    2324:      	b.hs	0x3460 <_mech_compact_numeric_41845_vector+0x12e0>
    2328:      	ldrb	w15, [x3, x10]
    232c:      	cmp	x14, x10
    2330:      	b.lo	0x3474 <_mech_compact_numeric_41845_vector+0x12f4>
    2334:      	add	x11, x10, #0x2
    2338:      	cmp	x11, x14
    233c:      	b.lo	0x3480 <_mech_compact_numeric_41845_vector+0x1300>
    2340:      	cmp	x14, x4
    2344:      	b.hs	0x348c <_mech_compact_numeric_41845_vector+0x130c>
    2348:      	ldrb	w14, [x3, x14]
    234c:      	cmp	x11, x10
    2350:      	b.lo	0x34a0 <_mech_compact_numeric_41845_vector+0x1320>
    2354:      	add	x19, x10, #0x3
    2358:      	cmp	x19, x11
    235c:      	b.lo	0x34ac <_mech_compact_numeric_41845_vector+0x132c>
    2360:      	cmp	x11, x4
    2364:      	b.hs	0x34b8 <_mech_compact_numeric_41845_vector+0x1338>
    2368:      	ldrb	w11, [x3, x11]
    236c:      	cmp	x19, x10
    2370:      	b.lo	0x34cc <_mech_compact_numeric_41845_vector+0x134c>
    2374:      	add	x1, x10, #0x4
    2378:      	cmp	x1, x19
    237c:      	b.lo	0x34d8 <_mech_compact_numeric_41845_vector+0x1358>
    2380:      	cmp	x19, x4
    2384:      	b.hs	0x34e4 <_mech_compact_numeric_41845_vector+0x1364>
    2388:      	ldrb	w0, [x3, x19]
    238c:      	orr	x14, x15, x14, lsl #8
    2390:      	orr	x11, x11, x0, lsl #8
    2394:      	orr	x14, x14, x11, lsl #16
    2398:      	b	0x23a0 <_mech_compact_numeric_41845_vector+0x220>
    239c:      	ldr	w14, [x3, x10]
    23a0:      	and	x0, x14, #0xffffff
    23a4:      	mov	w1, #0xa7bd             ; =42941
    23a8:      	movk	w1, #0x1e35, lsl #16
    23ac:      	mul	x0, x0, x1
    23b0:      	ubfx	x15, x0, #20, #12
    23b4:      	mov	x0, #0x1                ; =1
    23b8:      	ldrh	w19, [x7, x15, lsl #1]
    23bc:      	cmp	x19, #0x0
    23c0:      	cset	x11, ne
    23c4:      	ldur	x1, [sp, #0x60]
    23c8:      	and	w11, w11, w1
    23cc:      	tbnz	w11, #0x0, 0x23dc <_mech_compact_numeric_41845_vector+0x25c>
    23d0:      	mov	x20, x14
    23d4:      	mov	x21, x12
    23d8:      	b	0x268c <_mech_compact_numeric_41845_vector+0x50c>
    23dc:      	cmp	x13, #0x4
    23e0:      	b.lo	0x24ec <_mech_compact_numeric_41845_vector+0x36c>
    23e4:      	ldur	x6, [sp, #0x70]
    23e8:      	cmp	x6, #0x1
    23ec:      	ldur	x1, [sp, #0x68]
    23f0:      	ccmp	x1, x0, #0x4, ne
    23f4:      	cset	x1, eq
    23f8:      	cmp	x4, #0x4
    23fc:      	cset	x11, hs
    2400:      	and	w1, w1, w11
    2404:      	sub	x11, x19, #0x1
    2408:      	sub	x20, x4, #0x4
    240c:      	cmp	x11, x20
    2410:      	cset	x11, ls
    2414:      	and	w1, w1, w11
    2418:      	uxtb	w1, w1
    241c:      	cbnz	x1, 0x24d8 <_mech_compact_numeric_41845_vector+0x358>
    2420:      	sub	x1, x19, #0x1
    2424:      	cmp	x19, x1
    2428:      	b.lo	0x34f8 <_mech_compact_numeric_41845_vector+0x1378>
    242c:      	sub	x11, x19, #0x1
    2430:      	cmp	x11, x4
    2434:      	b.hs	0x3504 <_mech_compact_numeric_41845_vector+0x1384>
    2438:      	sub	x11, x19, #0x1
    243c:      	ldrb	w20, [x3, x11]
    2440:      	cmp	x19, x1
    2444:      	b.lo	0x3518 <_mech_compact_numeric_41845_vector+0x1398>
    2448:      	add	x1, x19, #0x1
    244c:      	cmp	x1, x19
    2450:      	b.lo	0x3524 <_mech_compact_numeric_41845_vector+0x13a4>
    2454:      	cmp	x19, x4
    2458:      	b.hs	0x3530 <_mech_compact_numeric_41845_vector+0x13b0>
    245c:      	ldrb	w28, [x3, x19]
    2460:      	add	x1, x19, #0x1
    2464:      	sub	x11, x19, #0x1
    2468:      	cmp	x1, x11
    246c:      	b.lo	0x3544 <_mech_compact_numeric_41845_vector+0x13c4>
    2470:      	add	x1, x19, #0x2
    2474:      	add	x11, x19, #0x1
    2478:      	cmp	x1, x11
    247c:      	b.lo	0x3550 <_mech_compact_numeric_41845_vector+0x13d0>
    2480:      	add	x1, x19, #0x1
    2484:      	cmp	x1, x4
    2488:      	b.hs	0x355c <_mech_compact_numeric_41845_vector+0x13dc>
    248c:      	add	x1, x19, #0x1
    2490:      	ldrb	w11, [x3, x1]
    2494:      	add	x1, x19, #0x2
    2498:      	sub	x21, x19, #0x1
    249c:      	cmp	x1, x21
    24a0:      	b.lo	0x3570 <_mech_compact_numeric_41845_vector+0x13f0>
    24a4:      	add	x1, x19, #0x3
    24a8:      	add	x21, x19, #0x2
    24ac:      	cmp	x1, x21
    24b0:      	b.lo	0x357c <_mech_compact_numeric_41845_vector+0x13fc>
    24b4:      	add	x1, x19, #0x2
    24b8:      	cmp	x1, x4
    24bc:      	b.hs	0x3588 <_mech_compact_numeric_41845_vector+0x1408>
    24c0:      	add	x1, x19, #0x2
    24c4:      	ldrb	w1, [x3, x1]
    24c8:      	orr	x20, x20, x28, lsl #8
    24cc:      	orr	x11, x11, x1, lsl #8
    24d0:      	orr	x1, x20, x11, lsl #16
    24d4:      	b	0x24e0 <_mech_compact_numeric_41845_vector+0x360>
    24d8:      	sub	x11, x19, #0x1
    24dc:      	ldr	w1, [x3, x11]
    24e0:      	mov	x11, #0x4               ; =4
    24e4:      	mov	x20, x14
    24e8:      	b	0x255c <_mech_compact_numeric_41845_vector+0x3dc>
    24ec:      	sub	x11, x19, #0x1
    24f0:      	cmp	x19, x11
    24f4:      	b.lo	0x359c <_mech_compact_numeric_41845_vector+0x141c>
    24f8:      	sub	x1, x19, #0x1
    24fc:      	cmp	x1, x4
    2500:      	b.hs	0x35a8 <_mech_compact_numeric_41845_vector+0x1428>
    2504:      	ldrb	w22, [x3, x1]
    2508:      	cmp	x19, x11
    250c:      	b.lo	0x35bc <_mech_compact_numeric_41845_vector+0x143c>
    2510:      	add	x21, x19, #0x1
    2514:      	cmp	x21, x19
    2518:      	b.lo	0x35c8 <_mech_compact_numeric_41845_vector+0x1448>
    251c:      	cmp	x19, x4
    2520:      	b.hs	0x35d4 <_mech_compact_numeric_41845_vector+0x1454>
    2524:      	ldrb	w20, [x3, x19]
    2528:      	cmp	x21, x11
    252c:      	b.lo	0x35e8 <_mech_compact_numeric_41845_vector+0x1468>
    2530:      	add	x1, x19, #0x2
    2534:      	cmp	x1, x21
    2538:      	b.lo	0x35f4 <_mech_compact_numeric_41845_vector+0x1474>
    253c:      	cmp	x21, x4
    2540:      	b.hs	0x3600 <_mech_compact_numeric_41845_vector+0x1480>
    2544:      	ldrb	w1, [x3, x21]
    2548:      	lsl	x1, x1, #16
    254c:      	orr	x1, x1, x20, lsl #8
    2550:      	orr	x1, x22, x1
    2554:      	mov	x11, x13
    2558:      	mov	x20, x14
    255c:      	eor	x1, x1, x20
    2560:      	and	x21, x1, #0xffffff
    2564:      	cmp	x21, #0x0
    2568:      	b.eq	0x2574 <_mech_compact_numeric_41845_vector+0x3f4>
    256c:      	mov	x21, x12
    2570:      	b	0x268c <_mech_compact_numeric_41845_vector+0x50c>
    2574:      	rbit	x1, x1
    2578:      	clz	x1, x1
    257c:      	lsr	x21, x1, #3
    2580:      	cmp	x11, x21
    2584:      	b.hs	0x258c <_mech_compact_numeric_41845_vector+0x40c>
    2588:      	mov	x21, x11
    258c:      	cmp	x21, x11
    2590:      	ccmp	x21, x13, #0x2, eq
    2594:      	b.hs	0x268c <_mech_compact_numeric_41845_vector+0x50c>
    2598:      	add	x1, x10, x13
    259c:      	cmp	x1, x10
    25a0:      	b.lo	0x3614 <_mech_compact_numeric_41845_vector+0x1494>
    25a4:      	sub	x22, x19, #0x1
    25a8:      	cmp	x1, x4
    25ac:      	ccmp	x22, x10, #0x2, ls
    25b0:      	b.hs	0x3620 <_mech_compact_numeric_41845_vector+0x14a0>
    25b4:      	add	x1, x21, #0x8
    25b8:      	cmp	x1, x21
    25bc:      	b.lo	0x3630 <_mech_compact_numeric_41845_vector+0x14b0>
    25c0:      	cmp	x1, x13
    25c4:      	b.ls	0x2634 <_mech_compact_numeric_41845_vector+0x4b4>
    25c8:      	mov	x6, x10
    25cc:      	cmp	x21, x13
    25d0:      	b.hs	0x2624 <_mech_compact_numeric_41845_vector+0x4a4>
    25d4:      	add	x1, x10, x21
    25d8:      	cmp	x1, x4
    25dc:      	b.lo	0x25e8 <_mech_compact_numeric_41845_vector+0x468>
    25e0:      	mov	x11, x12
    25e4:      	b	0x25f8 <_mech_compact_numeric_41845_vector+0x478>
    25e8:      	add	x11, x1, #0x1
    25ec:      	cmp	x11, x1
    25f0:      	b.lo	0x363c <_mech_compact_numeric_41845_vector+0x14bc>
    25f4:      	ldrb	w11, [x3, x1]
    25f8:      	add	x1, x22, x21
    25fc:      	cmp	x1, x4
    2600:      	b.lo	0x260c <_mech_compact_numeric_41845_vector+0x48c>
    2604:      	mov	x1, x12
    2608:      	b	0x261c <_mech_compact_numeric_41845_vector+0x49c>
    260c:      	add	x23, x21, x19
    2610:      	cmp	x23, x1
    2614:      	b.lo	0x3648 <_mech_compact_numeric_41845_vector+0x14c8>
    2618:      	ldrb	w1, [x3, x1]
    261c:      	cmp	x11, x1
    2620:      	b.eq	0x262c <_mech_compact_numeric_41845_vector+0x4ac>
    2624:      	mov	x10, x6
    2628:      	b	0x268c <_mech_compact_numeric_41845_vector+0x50c>
    262c:      	add	x21, x21, #0x1
    2630:      	b	0x25cc <_mech_compact_numeric_41845_vector+0x44c>
    2634:      	add	x1, x10, x21
    2638:      	sub	x11, x4, #0x7
    263c:      	cmp	x4, #0x6
    2640:      	csel	x23, x11, x12, hi
    2644:      	cmp	x1, x23
    2648:      	b.lo	0x2654 <_mech_compact_numeric_41845_vector+0x4d4>
    264c:      	mov	x11, x12
    2650:      	b	0x2658 <_mech_compact_numeric_41845_vector+0x4d8>
    2654:      	ldr	x11, [x3, x1]
    2658:      	add	x1, x22, x21
    265c:      	cmp	x1, x23
    2660:      	b.lo	0x266c <_mech_compact_numeric_41845_vector+0x4ec>
    2664:      	mov	x1, x12
    2668:      	b	0x2670 <_mech_compact_numeric_41845_vector+0x4f0>
    266c:      	ldr	x1, [x3, x1]
    2670:      	eor	x1, x1, x11
    2674:      	cmp	x1, #0x0
    2678:      	b.eq	0x276c <_mech_compact_numeric_41845_vector+0x5ec>
    267c:      	rbit	x1, x1
    2680:      	clz	x11, x1
    2684:      	lsr	x11, x11, #3
    2688:      	add	x21, x21, x11
    268c:      	cmp	x21, #0x0
    2690:      	b.ne	0x269c <_mech_compact_numeric_41845_vector+0x51c>
    2694:      	mov	x21, #0x7ff             ; =2047
    2698:      	b	0x26fc <_mech_compact_numeric_41845_vector+0x57c>
    269c:      	add	x1, x10, #0x1
    26a0:      	cmp	x1, x10
    26a4:      	b.lo	0x3654 <_mech_compact_numeric_41845_vector+0x14d4>
    26a8:      	cmp	x21, x9
    26ac:      	b.hs	0x3660 <_mech_compact_numeric_41845_vector+0x14e0>
    26b0:      	ldrh	w13, [x8, x21, lsl #1]
    26b4:      	mov	x1, #0x3e               ; =62
    26b8:      	add	x11, x10, #0x1
    26bc:      	sub	x11, x11, x19
    26c0:      	sub	x22, x11, #0x1
    26c4:      	orr	x22, x22, #0x3
    26c8:      	clz	x22, x22
    26cc:      	sub	x23, x1, x22
    26d0:      	cmp	x13, x23
    26d4:      	b.lo	0x26ec <_mech_compact_numeric_41845_vector+0x56c>
    26d8:      	sub	x1, x1, x22
    26dc:      	cmp	x13, x1
    26e0:      	b.lo	0x3674 <_mech_compact_numeric_41845_vector+0x14f4>
    26e4:      	sub	x0, x22, #0x3e
    26e8:      	add	x12, x13, x0
    26ec:      	mov	x0, #0x7ff              ; =2047
    26f0:      	sub	x0, x0, x11
    26f4:      	orr	x0, x0, x21, lsl #11
    26f8:      	orr	x21, x0, x12, lsl #32
    26fc:      	cmp	x19, #0x0
    2700:      	b.eq	0x2714 <_mech_compact_numeric_41845_vector+0x594>
    2704:      	mov	x0, #0x7ff              ; =2047
    2708:      	cmp	x21, #0x7fe
    270c:      	b.hi	0x2714 <_mech_compact_numeric_41845_vector+0x594>
    2710:      	mov	x21, x0
    2714:      	add	w0, w10, #0x1
    2718:      	strh	w0, [x7, x15, lsl #1]
    271c:      	add	w0, w10, #0x1
    2720:      	and	x1, x14, #0xffffffffff
    2724:      	mov	x11, #0x7c15            ; =31765
    2728:      	movk	x11, #0x7f4a, lsl #16
    272c:      	movk	x11, #0x79b9, lsl #32
    2730:      	movk	x11, #0x9e37, lsl #48
    2734:      	mul	x1, x1, x11
    2738:      	lsr	x1, x1, #52
    273c:      	add	x1, x1, #0x1, lsl #12   ; =0x1000
    2740:      	strh	w0, [x7, x1, lsl #1]
    2744:      	lsr	x0, x21, #32
    2748:      	cmp	x0, #0x0
    274c:      	b.ne	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    2750:      	and	x0, x20, #0xff
    2754:      	add	x0, x0, x0
    2758:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    275c:      	ldrh	w1, [x7, x0]
    2760:      	add	w1, w1, #0x1
    2764:      	strh	w1, [x7, x0]
    2768:      	b	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    276c:      	add	x21, x21, #0x8
    2770:      	b	0x25b4 <_mech_compact_numeric_41845_vector+0x434>
    2774:      	cmp	x13, #0x102
    2778:      	b.ls	0x2780 <_mech_compact_numeric_41845_vector+0x600>
    277c:      	mov	x13, #0x102             ; =258
    2780:      	mov	x0, #0x1                ; =1
    2784:      	ldur	x6, [sp, #0x70]
    2788:      	cmp	x6, #0x1
    278c:      	ldur	x1, [sp, #0x68]
    2790:      	ccmp	x1, x0, #0x4, ne
    2794:      	cset	x1, eq
    2798:      	cmp	x4, #0x8
    279c:      	cset	x11, hs
    27a0:      	and	w27, w1, w11
    27a4:      	sub	x28, x4, #0x8
    27a8:      	cmp	x10, x28
    27ac:      	cset	x1, ls
    27b0:      	and	w1, w27, w1
    27b4:      	uxtb	w1, w1
    27b8:      	cbnz	x1, 0x2914 <_mech_compact_numeric_41845_vector+0x794>
    27bc:      	add	x15, x10, #0x1
    27c0:      	cmp	x15, x10
    27c4:      	b.lo	0x3680 <_mech_compact_numeric_41845_vector+0x1500>
    27c8:      	cmp	x10, x4
    27cc:      	b.hs	0x368c <_mech_compact_numeric_41845_vector+0x150c>
    27d0:      	ldrb	w14, [x3, x10]
    27d4:      	cmp	x15, x10
    27d8:      	b.lo	0x36a0 <_mech_compact_numeric_41845_vector+0x1520>
    27dc:      	add	x11, x10, #0x2
    27e0:      	cmp	x11, x15
    27e4:      	b.lo	0x36ac <_mech_compact_numeric_41845_vector+0x152c>
    27e8:      	cmp	x15, x4
    27ec:      	b.hs	0x36b8 <_mech_compact_numeric_41845_vector+0x1538>
    27f0:      	ldrb	w15, [x3, x15]
    27f4:      	cmp	x11, x10
    27f8:      	b.lo	0x36cc <_mech_compact_numeric_41845_vector+0x154c>
    27fc:      	add	x20, x10, #0x3
    2800:      	cmp	x20, x11
    2804:      	b.lo	0x36d8 <_mech_compact_numeric_41845_vector+0x1558>
    2808:      	cmp	x11, x4
    280c:      	b.hs	0x36e4 <_mech_compact_numeric_41845_vector+0x1564>
    2810:      	ldrb	w19, [x3, x11]
    2814:      	cmp	x20, x10
    2818:      	b.lo	0x36f8 <_mech_compact_numeric_41845_vector+0x1578>
    281c:      	add	x1, x10, #0x4
    2820:      	cmp	x1, x20
    2824:      	b.lo	0x3704 <_mech_compact_numeric_41845_vector+0x1584>
    2828:      	cmp	x20, x4
    282c:      	b.hs	0x3710 <_mech_compact_numeric_41845_vector+0x1590>
    2830:      	ldrb	w20, [x3, x20]
    2834:      	add	x1, x10, #0x4
    2838:      	cmp	x1, x10
    283c:      	b.lo	0x3724 <_mech_compact_numeric_41845_vector+0x15a4>
    2840:      	add	x1, x10, #0x5
    2844:      	add	x11, x10, #0x4
    2848:      	cmp	x1, x11
    284c:      	b.lo	0x3730 <_mech_compact_numeric_41845_vector+0x15b0>
    2850:      	add	x1, x10, #0x4
    2854:      	cmp	x1, x4
    2858:      	b.hs	0x373c <_mech_compact_numeric_41845_vector+0x15bc>
    285c:      	add	x1, x10, #0x4
    2860:      	ldrb	w21, [x3, x1]
    2864:      	add	x1, x10, #0x5
    2868:      	cmp	x1, x10
    286c:      	b.lo	0x3750 <_mech_compact_numeric_41845_vector+0x15d0>
    2870:      	add	x1, x10, #0x6
    2874:      	add	x11, x10, #0x5
    2878:      	cmp	x1, x11
    287c:      	b.lo	0x375c <_mech_compact_numeric_41845_vector+0x15dc>
    2880:      	add	x1, x10, #0x5
    2884:      	cmp	x1, x4
    2888:      	b.hs	0x3768 <_mech_compact_numeric_41845_vector+0x15e8>
    288c:      	add	x11, x10, #0x5
    2890:      	ldrb	w22, [x3, x11]
    2894:      	add	x11, x10, #0x6
    2898:      	cmp	x11, x10
    289c:      	b.lo	0x377c <_mech_compact_numeric_41845_vector+0x15fc>
    28a0:      	add	x11, x10, #0x7
    28a4:      	add	x1, x10, #0x6
    28a8:      	cmp	x11, x1
    28ac:      	b.lo	0x3788 <_mech_compact_numeric_41845_vector+0x1608>
    28b0:      	add	x1, x10, #0x6
    28b4:      	cmp	x1, x4
    28b8:      	b.hs	0x3794 <_mech_compact_numeric_41845_vector+0x1614>
    28bc:      	add	x1, x10, #0x6
    28c0:      	ldrb	w11, [x3, x1]
    28c4:      	add	x1, x10, #0x7
    28c8:      	cmp	x1, x10
    28cc:      	b.lo	0x37a8 <_mech_compact_numeric_41845_vector+0x1628>
    28d0:      	add	x1, x10, #0x8
    28d4:      	add	x23, x10, #0x7
    28d8:      	cmp	x1, x23
    28dc:      	b.lo	0x37b4 <_mech_compact_numeric_41845_vector+0x1634>
    28e0:      	add	x1, x10, #0x7
    28e4:      	cmp	x1, x4
    28e8:      	b.hs	0x37c0 <_mech_compact_numeric_41845_vector+0x1640>
    28ec:      	add	x1, x10, #0x7
    28f0:      	ldrb	w1, [x3, x1]
    28f4:      	orr	x14, x14, x15, lsl #8
    28f8:      	orr	x15, x19, x20, lsl #8
    28fc:      	orr	x14, x14, x15, lsl #16
    2900:      	orr	x15, x21, x22, lsl #8
    2904:      	orr	x1, x11, x1, lsl #8
    2908:      	orr	x1, x15, x1, lsl #16
    290c:      	orr	x14, x14, x1, lsl #32
    2910:      	b	0x2918 <_mech_compact_numeric_41845_vector+0x798>
    2914:      	ldr	x14, [x3, x10]
    2918:      	and	x1, x14, #0xffffff
    291c:      	mov	w11, #0xa7bd            ; =42941
    2920:      	movk	w11, #0x1e35, lsl #16
    2924:      	mul	x1, x1, x11
    2928:      	ubfx	x15, x1, #20, #12
    292c:      	ldrh	w22, [x7, x15, lsl #1]
    2930:      	cmp	x22, #0x0
    2934:      	b.ne	0x2944 <_mech_compact_numeric_41845_vector+0x7c4>
    2938:      	mov	x21, #0x7ff             ; =2047
    293c:      	mov	x20, x14
    2940:      	b	0x3304 <_mech_compact_numeric_41845_vector+0x1184>
    2944:      	and	x11, x14, #0xffffffffff
    2948:      	mov	x1, #0x7c15             ; =31765
    294c:      	movk	x1, #0x7f4a, lsl #16
    2950:      	movk	x1, #0x79b9, lsl #32
    2954:      	movk	x1, #0x9e37, lsl #48
    2958:      	mul	x11, x11, x1
    295c:      	lsr	x11, x11, #52
    2960:      	add	x11, x11, #0x1, lsl #12 ; =0x1000
    2964:      	ldrh	w19, [x7, x11, lsl #1]
    2968:      	sub	x1, x22, #0x1
    296c:      	cmp	x1, x28
    2970:      	cset	x1, ls
    2974:      	and	w1, w27, w1
    2978:      	uxtb	w1, w1
    297c:      	cbnz	x1, 0x2b0c <_mech_compact_numeric_41845_vector+0x98c>
    2980:      	sub	x1, x22, #0x1
    2984:      	cmp	x22, x1
    2988:      	b.lo	0x37d4 <_mech_compact_numeric_41845_vector+0x1654>
    298c:      	sub	x11, x22, #0x1
    2990:      	cmp	x11, x4
    2994:      	b.hs	0x37e0 <_mech_compact_numeric_41845_vector+0x1660>
    2998:      	sub	x11, x22, #0x1
    299c:      	ldrb	w20, [x3, x11]
    29a0:      	cmp	x22, x1
    29a4:      	b.lo	0x37f4 <_mech_compact_numeric_41845_vector+0x1674>
    29a8:      	add	x1, x22, #0x1
    29ac:      	cmp	x1, x22
    29b0:      	b.lo	0x3800 <_mech_compact_numeric_41845_vector+0x1680>
    29b4:      	cmp	x22, x4
    29b8:      	b.hs	0x380c <_mech_compact_numeric_41845_vector+0x168c>
    29bc:      	ldrb	w21, [x3, x22]
    29c0:      	add	x1, x22, #0x1
    29c4:      	sub	x11, x22, #0x1
    29c8:      	cmp	x1, x11
    29cc:      	b.lo	0x3820 <_mech_compact_numeric_41845_vector+0x16a0>
    29d0:      	add	x1, x22, #0x2
    29d4:      	add	x11, x22, #0x1
    29d8:      	cmp	x1, x11
    29dc:      	b.lo	0x382c <_mech_compact_numeric_41845_vector+0x16ac>
    29e0:      	add	x1, x22, #0x1
    29e4:      	cmp	x1, x4
    29e8:      	b.hs	0x3838 <_mech_compact_numeric_41845_vector+0x16b8>
    29ec:      	add	x1, x22, #0x1
    29f0:      	ldrb	w23, [x3, x1]
    29f4:      	add	x11, x22, #0x2
    29f8:      	sub	x1, x22, #0x1
    29fc:      	cmp	x11, x1
    2a00:      	b.lo	0x384c <_mech_compact_numeric_41845_vector+0x16cc>
    2a04:      	add	x11, x22, #0x3
    2a08:      	add	x1, x22, #0x2
    2a0c:      	cmp	x11, x1
    2a10:      	b.lo	0x3858 <_mech_compact_numeric_41845_vector+0x16d8>
    2a14:      	add	x1, x22, #0x2
    2a18:      	cmp	x1, x4
    2a1c:      	b.hs	0x3864 <_mech_compact_numeric_41845_vector+0x16e4>
    2a20:      	add	x1, x22, #0x2
    2a24:      	ldrb	w24, [x3, x1]
    2a28:      	sub	x1, x22, #0x1
    2a2c:      	cmp	x11, x1
    2a30:      	b.lo	0x3878 <_mech_compact_numeric_41845_vector+0x16f8>
    2a34:      	add	x1, x22, #0x4
    2a38:      	cmp	x1, x11
    2a3c:      	b.lo	0x3884 <_mech_compact_numeric_41845_vector+0x1704>
    2a40:      	cmp	x11, x4
    2a44:      	b.hs	0x3890 <_mech_compact_numeric_41845_vector+0x1710>
    2a48:      	ldrb	w25, [x3, x11]
    2a4c:      	add	x1, x22, #0x4
    2a50:      	sub	x11, x22, #0x1
    2a54:      	cmp	x1, x11
    2a58:      	b.lo	0x38a4 <_mech_compact_numeric_41845_vector+0x1724>
    2a5c:      	add	x1, x22, #0x5
    2a60:      	add	x11, x22, #0x4
    2a64:      	cmp	x1, x11
    2a68:      	b.lo	0x38b0 <_mech_compact_numeric_41845_vector+0x1730>
    2a6c:      	add	x1, x22, #0x4
    2a70:      	cmp	x1, x4
    2a74:      	b.hs	0x38bc <_mech_compact_numeric_41845_vector+0x173c>
    2a78:      	add	x1, x22, #0x4
    2a7c:      	ldrb	w26, [x3, x1]
    2a80:      	add	x1, x22, #0x5
    2a84:      	sub	x11, x22, #0x1
    2a88:      	cmp	x1, x11
    2a8c:      	b.lo	0x38d0 <_mech_compact_numeric_41845_vector+0x1750>
    2a90:      	add	x1, x22, #0x6
    2a94:      	add	x11, x22, #0x5
    2a98:      	cmp	x1, x11
    2a9c:      	b.lo	0x38dc <_mech_compact_numeric_41845_vector+0x175c>
    2aa0:      	add	x11, x22, #0x5
    2aa4:      	cmp	x11, x4
    2aa8:      	b.hs	0x38e8 <_mech_compact_numeric_41845_vector+0x1768>
    2aac:      	add	x11, x22, #0x5
    2ab0:      	ldrb	w11, [x3, x11]
    2ab4:      	add	x1, x22, #0x6
    2ab8:      	sub	x6, x22, #0x1
    2abc:      	cmp	x1, x6
    2ac0:      	b.lo	0x38fc <_mech_compact_numeric_41845_vector+0x177c>
    2ac4:      	add	x1, x22, #0x7
    2ac8:      	add	x6, x22, #0x6
    2acc:      	cmp	x1, x6
    2ad0:      	b.lo	0x3908 <_mech_compact_numeric_41845_vector+0x1788>
    2ad4:      	add	x1, x22, #0x6
    2ad8:      	cmp	x1, x4
    2adc:      	b.hs	0x3914 <_mech_compact_numeric_41845_vector+0x1794>
    2ae0:      	add	x1, x22, #0x6
    2ae4:      	ldrb	w1, [x3, x1]
    2ae8:      	orr	x20, x20, x21, lsl #8
    2aec:      	orr	x6, x23, x24, lsl #8
    2af0:      	orr	x20, x20, x6, lsl #16
    2af4:      	orr	x21, x25, x26, lsl #8
    2af8:      	orr	x1, x11, x1, lsl #8
    2afc:      	orr	x1, x21, x1, lsl #16
    2b00:      	orr	x1, x20, x1, lsl #32
    2b04:      	mov	x20, x14
    2b08:      	b	0x2b18 <_mech_compact_numeric_41845_vector+0x998>
    2b0c:      	sub	x1, x22, #0x1
    2b10:      	ldr	x1, [x3, x1]
    2b14:      	mov	x20, x14
    2b18:      	eor	x1, x1, x20
    2b1c:      	and	x6, x1, #0xffffff
    2b20:      	cmp	x6, #0x0
    2b24:      	b.eq	0x2b30 <_mech_compact_numeric_41845_vector+0x9b0>
    2b28:      	mov	x21, x12
    2b2c:      	b	0x2db4 <_mech_compact_numeric_41845_vector+0xc34>
    2b30:      	rbit	x1, x1
    2b34:      	clz	x1, x1
    2b38:      	lsr	x21, x1, #3
    2b3c:      	cmp	x21, #0x8
    2b40:      	b.ls	0x2b48 <_mech_compact_numeric_41845_vector+0x9c8>
    2b44:      	mov	x21, #0x8               ; =8
    2b48:      	cmp	x21, #0x8
    2b4c:      	ccmp	x21, x13, #0x2, eq
    2b50:      	b.hs	0x2db4 <_mech_compact_numeric_41845_vector+0xc34>
    2b54:      	add	x11, x10, x13
    2b58:      	cmp	x11, x10
    2b5c:      	b.lo	0x3928 <_mech_compact_numeric_41845_vector+0x17a8>
    2b60:      	sub	x1, x22, #0x1
    2b64:      	cmp	x11, x4
    2b68:      	ccmp	x1, x10, #0x2, ls
    2b6c:      	b.hs	0x3934 <_mech_compact_numeric_41845_vector+0x17b4>
    2b70:      	mov	x1, #0x8                ; =8
    2b74:      	mov	x11, #-0x9              ; =-9
    2b78:      	cmp	x21, x13
    2b7c:      	ccmp	x13, x1, #0x0, ls
    2b80:      	ccmp	x13, x11, #0x2, hs
    2b84:      	b.ls	0x2c10 <_mech_compact_numeric_41845_vector+0xa90>
    2b88:      	add	x1, x21, #0x8
    2b8c:      	cmp	x1, x21
    2b90:      	b.lo	0x3944 <_mech_compact_numeric_41845_vector+0x17c4>
    2b94:      	cmp	x1, x13
    2b98:      	b.ls	0x2ba8 <_mech_compact_numeric_41845_vector+0xa28>
    2b9c:      	mov	x6, x10
    2ba0:      	mov	x23, x13
    2ba4:      	b	0x2d20 <_mech_compact_numeric_41845_vector+0xba0>
    2ba8:      	add	x1, x10, x21
    2bac:      	sub	x11, x4, #0x7
    2bb0:      	cmp	x4, #0x6
    2bb4:      	csel	x23, x11, x12, hi
    2bb8:      	cmp	x1, x23
    2bbc:      	b.lo	0x2bc8 <_mech_compact_numeric_41845_vector+0xa48>
    2bc0:      	mov	x11, x12
    2bc4:      	b	0x2bcc <_mech_compact_numeric_41845_vector+0xa4c>
    2bc8:      	ldr	x11, [x3, x1]
    2bcc:      	sub	x1, x22, #0x1
    2bd0:      	add	x1, x1, x21
    2bd4:      	cmp	x1, x23
    2bd8:      	b.lo	0x2be4 <_mech_compact_numeric_41845_vector+0xa64>
    2bdc:      	mov	x1, x12
    2be0:      	b	0x2be8 <_mech_compact_numeric_41845_vector+0xa68>
    2be4:      	ldr	x1, [x3, x1]
    2be8:      	eor	x1, x1, x11
    2bec:      	cmp	x1, #0x0
    2bf0:      	b.eq	0x2c08 <_mech_compact_numeric_41845_vector+0xa88>
    2bf4:      	rbit	x1, x1
    2bf8:      	clz	x1, x1
    2bfc:      	lsr	x1, x1, #3
    2c00:      	add	x21, x21, x1
    2c04:      	b	0x2db4 <_mech_compact_numeric_41845_vector+0xc34>
    2c08:      	add	x21, x21, #0x8
    2c0c:      	b	0x2b88 <_mech_compact_numeric_41845_vector+0xa08>
    2c10:      	sub	x1, x13, x21
    2c14:      	cmp	x1, #0x8
    2c18:      	b.lo	0x2d0c <_mech_compact_numeric_41845_vector+0xb8c>
    2c1c:      	sub	x1, x22, #0x1
    2c20:      	add	x23, x3, x1
    2c24:      	ldr	x1, [x23, x21]
    2c28:      	add	x24, x3, x10
    2c2c:      	ldr	x6, [x24, x21]
    2c30:      	eor	x11, x1, x6
    2c34:      	cbnz	x11, 0x2da4 <_mech_compact_numeric_41845_vector+0xc24>
    2c38:      	add	x21, x21, #0x8
    2c3c:      	sub	x1, x13, x21
    2c40:      	cmp	x1, #0x40
    2c44:      	b.lo	0x2cbc <_mech_compact_numeric_41845_vector+0xb3c>
    2c48:      	ldr	q0, [x23, x21]
    2c4c:      	ldr	q1, [x24, x21]
    2c50:      	add	x1, x23, #0x10
    2c54:      	ldr	q2, [x1, x21]
    2c58:      	add	x1, x24, #0x10
    2c5c:      	ldr	q3, [x1, x21]
    2c60:      	add	x1, x23, #0x20
    2c64:      	ldr	q4, [x1, x21]
    2c68:      	add	x1, x24, #0x20
    2c6c:      	ldr	q5, [x1, x21]
    2c70:      	add	x1, x23, #0x30
    2c74:      	ldr	q6, [x1, x21]
    2c78:      	add	x1, x24, #0x30
    2c7c:      	ldr	q7, [x1, x21]
    2c80:      	eor.16b	v0, v0, v1
    2c84:      	eor.16b	v1, v2, v3
    2c88:      	orr.16b	v0, v0, v1
    2c8c:      	eor.16b	v1, v4, v5
    2c90:      	orr.16b	v0, v0, v1
    2c94:      	eor.16b	v1, v6, v7
    2c98:      	orr.16b	v0, v0, v1
    2c9c:      	mov.d	x1, v0[0]
    2ca0:      	mov.d	x6, v0[1]
    2ca4:      	orr	x1, x1, x6
    2ca8:      	cbnz	x1, 0x2d0c <_mech_compact_numeric_41845_vector+0xb8c>
    2cac:      	add	x21, x21, #0x40
    2cb0:      	sub	x1, x13, #0x40
    2cb4:      	cmp	x21, x1
    2cb8:      	b.ls	0x2c48 <_mech_compact_numeric_41845_vector+0xac8>
    2cbc:      	sub	x1, x13, x21
    2cc0:      	cmp	x1, #0x10
    2cc4:      	b.lo	0x2d0c <_mech_compact_numeric_41845_vector+0xb8c>
    2cc8:      	ldr	q0, [x23, x21]
    2ccc:      	ldr	q1, [x24, x21]
    2cd0:      	eor.16b	v0, v0, v1
    2cd4:      	mov.d	x1, v0[0]
    2cd8:      	mov.d	x11, v0[1]
    2cdc:      	orr	x6, x1, x11
    2ce0:      	cbnz	x6, 0x2cf8 <_mech_compact_numeric_41845_vector+0xb78>
    2ce4:      	add	x21, x21, #0x10
    2ce8:      	sub	x1, x13, #0x10
    2cec:      	cmp	x21, x1
    2cf0:      	b.ls	0x2cc8 <_mech_compact_numeric_41845_vector+0xb48>
    2cf4:      	b	0x2d0c <_mech_compact_numeric_41845_vector+0xb8c>
    2cf8:      	cmp	x1, xzr
    2cfc:      	csel	x11, x1, x11, ne
    2d00:      	add	x23, x21, #0x8
    2d04:      	csel	x21, x21, x23, ne
    2d08:      	b	0x2da4 <_mech_compact_numeric_41845_vector+0xc24>
    2d0c:      	add	x1, x21, #0x8
    2d10:      	cmp	x1, x13
    2d14:      	b.ls	0x2d78 <_mech_compact_numeric_41845_vector+0xbf8>
    2d18:      	mov	x6, x10
    2d1c:      	mov	x23, x13
    2d20:      	cmp	x21, x13
    2d24:      	b.hs	0x2d64 <_mech_compact_numeric_41845_vector+0xbe4>
    2d28:      	add	x1, x10, x21
    2d2c:      	cmp	x1, x4
    2d30:      	b.lo	0x2d3c <_mech_compact_numeric_41845_vector+0xbbc>
    2d34:      	mov	x11, x12
    2d38:      	b	0x2d40 <_mech_compact_numeric_41845_vector+0xbc0>
    2d3c:      	ldrb	w11, [x3, x1]
    2d40:      	sub	x1, x22, #0x1
    2d44:      	add	x1, x1, x21
    2d48:      	cmp	x1, x4
    2d4c:      	b.lo	0x2d58 <_mech_compact_numeric_41845_vector+0xbd8>
    2d50:      	mov	x1, x12
    2d54:      	b	0x2d5c <_mech_compact_numeric_41845_vector+0xbdc>
    2d58:      	ldrb	w1, [x3, x1]
    2d5c:      	cmp	x11, x1
    2d60:      	b.eq	0x2d70 <_mech_compact_numeric_41845_vector+0xbf0>
    2d64:      	mov	x10, x6
    2d68:      	mov	x13, x23
    2d6c:      	b	0x2db4 <_mech_compact_numeric_41845_vector+0xc34>
    2d70:      	add	x21, x21, #0x1
    2d74:      	b	0x2d20 <_mech_compact_numeric_41845_vector+0xba0>
    2d78:      	add	x1, x3, x10
    2d7c:      	ldr	x11, [x1, x21]
    2d80:      	mov	x1, x21
    2d84:      	sub	x6, x22, #0x1
    2d88:      	add	x6, x3, x6
    2d8c:      	ldr	x1, [x6, x1]
    2d90:      	eor	x11, x1, x11
    2d94:      	cmp	x11, #0x0
    2d98:      	b.ne	0x2da4 <_mech_compact_numeric_41845_vector+0xc24>
    2d9c:      	add	x21, x21, #0x8
    2da0:      	b	0x2d0c <_mech_compact_numeric_41845_vector+0xb8c>
    2da4:      	rbit	x11, x11
    2da8:      	clz	x11, x11
    2dac:      	lsr	x11, x11, #3
    2db0:      	add	x21, x21, x11
    2db4:      	cmp	x21, #0x0
    2db8:      	b.ne	0x2dc4 <_mech_compact_numeric_41845_vector+0xc44>
    2dbc:      	mov	x21, #0x7ff             ; =2047
    2dc0:      	b	0x2e2c <_mech_compact_numeric_41845_vector+0xcac>
    2dc4:      	add	x1, x10, #0x1
    2dc8:      	cmp	x1, x10
    2dcc:      	b.lo	0x3950 <_mech_compact_numeric_41845_vector+0x17d0>
    2dd0:      	cmp	x21, x9
    2dd4:      	b.hs	0x395c <_mech_compact_numeric_41845_vector+0x17dc>
    2dd8:      	ldrh	w23, [x8, x21, lsl #1]
    2ddc:      	mov	x1, #0x3e               ; =62
    2de0:      	add	x6, x10, #0x1
    2de4:      	sub	x11, x6, x22
    2de8:      	sub	x6, x11, #0x1
    2dec:      	orr	x6, x6, #0x3
    2df0:      	clz	x24, x6
    2df4:      	sub	x6, x1, x24
    2df8:      	cmp	x23, x6
    2dfc:      	b.lo	0x2e18 <_mech_compact_numeric_41845_vector+0xc98>
    2e00:      	sub	x1, x1, x24
    2e04:      	cmp	x23, x1
    2e08:      	b.lo	0x3970 <_mech_compact_numeric_41845_vector+0x17f0>
    2e0c:      	sub	x1, x24, #0x3e
    2e10:      	add	x1, x23, x1
    2e14:      	b	0x2e1c <_mech_compact_numeric_41845_vector+0xc9c>
    2e18:      	mov	x1, x12
    2e1c:      	mov	x6, #0x7ff              ; =2047
    2e20:      	sub	x6, x6, x11
    2e24:      	orr	x6, x6, x21, lsl #11
    2e28:      	orr	x21, x6, x1, lsl #32
    2e2c:      	cmp	x19, #0x0
    2e30:      	ccmp	x19, x22, #0x4, ne
    2e34:      	b.eq	0x3304 <_mech_compact_numeric_41845_vector+0x1184>
    2e38:      	sub	x1, x19, #0x1
    2e3c:      	cmp	x1, x28
    2e40:      	cset	x1, ls
    2e44:      	and	w1, w27, w1
    2e48:      	uxtb	w1, w1
    2e4c:      	cbnz	x1, 0x2fd8 <_mech_compact_numeric_41845_vector+0xe58>
    2e50:      	sub	x1, x19, #0x1
    2e54:      	cmp	x19, x1
    2e58:      	b.lo	0x397c <_mech_compact_numeric_41845_vector+0x17fc>
    2e5c:      	sub	x6, x19, #0x1
    2e60:      	cmp	x6, x4
    2e64:      	b.hs	0x3988 <_mech_compact_numeric_41845_vector+0x1808>
    2e68:      	sub	x6, x19, #0x1
    2e6c:      	ldrb	w25, [x3, x6]
    2e70:      	cmp	x19, x1
    2e74:      	b.lo	0x399c <_mech_compact_numeric_41845_vector+0x181c>
    2e78:      	add	x1, x19, #0x1
    2e7c:      	cmp	x1, x19
    2e80:      	b.lo	0x39a8 <_mech_compact_numeric_41845_vector+0x1828>
    2e84:      	cmp	x19, x4
    2e88:      	b.hs	0x39b4 <_mech_compact_numeric_41845_vector+0x1834>
    2e8c:      	ldrb	w22, [x3, x19]
    2e90:      	add	x1, x19, #0x1
    2e94:      	sub	x6, x19, #0x1
    2e98:      	cmp	x1, x6
    2e9c:      	b.lo	0x39c8 <_mech_compact_numeric_41845_vector+0x1848>
    2ea0:      	add	x1, x19, #0x2
    2ea4:      	add	x6, x19, #0x1
    2ea8:      	cmp	x1, x6
    2eac:      	b.lo	0x39d4 <_mech_compact_numeric_41845_vector+0x1854>
    2eb0:      	add	x1, x19, #0x1
    2eb4:      	cmp	x1, x4
    2eb8:      	b.hs	0x39e0 <_mech_compact_numeric_41845_vector+0x1860>
    2ebc:      	add	x1, x19, #0x1
    2ec0:      	ldrb	w23, [x3, x1]
    2ec4:      	add	x1, x19, #0x2
    2ec8:      	sub	x6, x19, #0x1
    2ecc:      	cmp	x1, x6
    2ed0:      	b.lo	0x39f4 <_mech_compact_numeric_41845_vector+0x1874>
    2ed4:      	add	x11, x19, #0x3
    2ed8:      	add	x6, x19, #0x2
    2edc:      	cmp	x11, x6
    2ee0:      	b.lo	0x3a00 <_mech_compact_numeric_41845_vector+0x1880>
    2ee4:      	add	x1, x19, #0x2
    2ee8:      	cmp	x1, x4
    2eec:      	b.hs	0x3a0c <_mech_compact_numeric_41845_vector+0x188c>
    2ef0:      	add	x1, x19, #0x2
    2ef4:      	ldrb	w24, [x3, x1]
    2ef8:      	sub	x1, x19, #0x1
    2efc:      	cmp	x11, x1
    2f00:      	b.lo	0x3a20 <_mech_compact_numeric_41845_vector+0x18a0>
    2f04:      	add	x1, x19, #0x4
    2f08:      	cmp	x1, x11
    2f0c:      	b.lo	0x3a2c <_mech_compact_numeric_41845_vector+0x18ac>
    2f10:      	cmp	x11, x4
    2f14:      	b.hs	0x3a38 <_mech_compact_numeric_41845_vector+0x18b8>
    2f18:      	ldrb	w26, [x3, x11]
    2f1c:      	add	x1, x19, #0x4
    2f20:      	sub	x6, x19, #0x1
    2f24:      	cmp	x1, x6
    2f28:      	b.lo	0x3a4c <_mech_compact_numeric_41845_vector+0x18cc>
    2f2c:      	add	x1, x19, #0x5
    2f30:      	add	x6, x19, #0x4
    2f34:      	cmp	x1, x6
    2f38:      	b.lo	0x3a58 <_mech_compact_numeric_41845_vector+0x18d8>
    2f3c:      	add	x1, x19, #0x4
    2f40:      	cmp	x1, x4
    2f44:      	b.hs	0x3a64 <_mech_compact_numeric_41845_vector+0x18e4>
    2f48:      	add	x1, x19, #0x4
    2f4c:      	ldrb	w27, [x3, x1]
    2f50:      	add	x1, x19, #0x5
    2f54:      	sub	x6, x19, #0x1
    2f58:      	cmp	x1, x6
    2f5c:      	b.lo	0x3a78 <_mech_compact_numeric_41845_vector+0x18f8>
    2f60:      	add	x1, x19, #0x6
    2f64:      	add	x6, x19, #0x5
    2f68:      	cmp	x1, x6
    2f6c:      	b.lo	0x3a84 <_mech_compact_numeric_41845_vector+0x1904>
    2f70:      	add	x6, x19, #0x5
    2f74:      	cmp	x6, x4
    2f78:      	b.hs	0x3a90 <_mech_compact_numeric_41845_vector+0x1910>
    2f7c:      	add	x11, x19, #0x5
    2f80:      	ldrb	w11, [x3, x11]
    2f84:      	add	x1, x19, #0x6
    2f88:      	sub	x6, x19, #0x1
    2f8c:      	cmp	x1, x6
    2f90:      	b.lo	0x3aa4 <_mech_compact_numeric_41845_vector+0x1924>
    2f94:      	add	x1, x19, #0x7
    2f98:      	add	x6, x19, #0x6
    2f9c:      	cmp	x1, x6
    2fa0:      	b.lo	0x3ab0 <_mech_compact_numeric_41845_vector+0x1930>
    2fa4:      	add	x1, x19, #0x6
    2fa8:      	cmp	x1, x4
    2fac:      	b.hs	0x3abc <_mech_compact_numeric_41845_vector+0x193c>
    2fb0:      	add	x1, x19, #0x6
    2fb4:      	ldrb	w1, [x3, x1]
    2fb8:      	orr	x22, x25, x22, lsl #8
    2fbc:      	orr	x6, x23, x24, lsl #8
    2fc0:      	orr	x22, x22, x6, lsl #16
    2fc4:      	orr	x23, x26, x27, lsl #8
    2fc8:      	orr	x1, x11, x1, lsl #8
    2fcc:      	orr	x1, x23, x1, lsl #16
    2fd0:      	orr	x1, x22, x1, lsl #32
    2fd4:      	b	0x2fe0 <_mech_compact_numeric_41845_vector+0xe60>
    2fd8:      	sub	x1, x19, #0x1
    2fdc:      	ldr	x1, [x3, x1]
    2fe0:      	eor	x1, x1, x20
    2fe4:      	and	x6, x1, #0xffffff
    2fe8:      	cmp	x6, #0x0
    2fec:      	b.eq	0x2ff8 <_mech_compact_numeric_41845_vector+0xe78>
    2ff0:      	mov	x23, x12
    2ff4:      	b	0x3288 <_mech_compact_numeric_41845_vector+0x1108>
    2ff8:      	rbit	x1, x1
    2ffc:      	clz	x1, x1
    3000:      	lsr	x23, x1, #3
    3004:      	cmp	x23, #0x8
    3008:      	b.ls	0x3010 <_mech_compact_numeric_41845_vector+0xe90>
    300c:      	mov	x23, #0x8               ; =8
    3010:      	cmp	x23, #0x8
    3014:      	ccmp	x23, x13, #0x2, eq
    3018:      	b.hs	0x3288 <_mech_compact_numeric_41845_vector+0x1108>
    301c:      	add	x11, x10, x13
    3020:      	cmp	x11, x10
    3024:      	b.lo	0x3ad0 <_mech_compact_numeric_41845_vector+0x1950>
    3028:      	sub	x1, x19, #0x1
    302c:      	cmp	x11, x4
    3030:      	ccmp	x1, x10, #0x2, ls
    3034:      	b.hs	0x3adc <_mech_compact_numeric_41845_vector+0x195c>
    3038:      	mov	x1, #0x8                ; =8
    303c:      	mov	x11, #-0x9              ; =-9
    3040:      	cmp	x23, x13
    3044:      	ccmp	x13, x1, #0x0, ls
    3048:      	ccmp	x13, x11, #0x2, hs
    304c:      	b.ls	0x30d4 <_mech_compact_numeric_41845_vector+0xf54>
    3050:      	add	x1, x23, #0x8
    3054:      	cmp	x1, x23
    3058:      	b.lo	0x3aec <_mech_compact_numeric_41845_vector+0x196c>
    305c:      	cmp	x1, x13
    3060:      	b.ls	0x306c <_mech_compact_numeric_41845_vector+0xeec>
    3064:      	mov	x22, x10
    3068:      	b	0x31e0 <_mech_compact_numeric_41845_vector+0x1060>
    306c:      	add	x1, x10, x23
    3070:      	sub	x11, x4, #0x7
    3074:      	cmp	x4, #0x6
    3078:      	csel	x22, x11, x12, hi
    307c:      	cmp	x1, x22
    3080:      	b.lo	0x308c <_mech_compact_numeric_41845_vector+0xf0c>
    3084:      	mov	x11, x12
    3088:      	b	0x3090 <_mech_compact_numeric_41845_vector+0xf10>
    308c:      	ldr	x11, [x3, x1]
    3090:      	sub	x6, x19, #0x1
    3094:      	add	x1, x6, x23
    3098:      	cmp	x1, x22
    309c:      	b.lo	0x30a8 <_mech_compact_numeric_41845_vector+0xf28>
    30a0:      	mov	x1, x12
    30a4:      	b	0x30ac <_mech_compact_numeric_41845_vector+0xf2c>
    30a8:      	ldr	x1, [x3, x1]
    30ac:      	eor	x1, x1, x11
    30b0:      	cmp	x1, #0x0
    30b4:      	b.eq	0x30cc <_mech_compact_numeric_41845_vector+0xf4c>
    30b8:      	rbit	x1, x1
    30bc:      	clz	x1, x1
    30c0:      	lsr	x1, x1, #3
    30c4:      	add	x23, x23, x1
    30c8:      	b	0x3288 <_mech_compact_numeric_41845_vector+0x1108>
    30cc:      	add	x23, x23, #0x8
    30d0:      	b	0x3050 <_mech_compact_numeric_41845_vector+0xed0>
    30d4:      	sub	x1, x13, x23
    30d8:      	cmp	x1, #0x8
    30dc:      	b.lo	0x31d0 <_mech_compact_numeric_41845_vector+0x1050>
    30e0:      	sub	x1, x19, #0x1
    30e4:      	add	x22, x3, x1
    30e8:      	ldr	x1, [x22, x23]
    30ec:      	add	x24, x3, x10
    30f0:      	ldr	x6, [x24, x23]
    30f4:      	eor	x11, x1, x6
    30f8:      	cbnz	x11, 0x3278 <_mech_compact_numeric_41845_vector+0x10f8>
    30fc:      	add	x23, x23, #0x8
    3100:      	sub	x1, x13, x23
    3104:      	cmp	x1, #0x40
    3108:      	b.lo	0x3180 <_mech_compact_numeric_41845_vector+0x1000>
    310c:      	ldr	q0, [x22, x23]
    3110:      	ldr	q1, [x24, x23]
    3114:      	add	x1, x22, #0x10
    3118:      	ldr	q2, [x1, x23]
    311c:      	add	x1, x24, #0x10
    3120:      	ldr	q3, [x1, x23]
    3124:      	add	x1, x22, #0x20
    3128:      	ldr	q4, [x1, x23]
    312c:      	add	x1, x24, #0x20
    3130:      	ldr	q5, [x1, x23]
    3134:      	add	x1, x22, #0x30
    3138:      	ldr	q6, [x1, x23]
    313c:      	add	x1, x24, #0x30
    3140:      	ldr	q7, [x1, x23]
    3144:      	eor.16b	v0, v0, v1
    3148:      	eor.16b	v1, v2, v3
    314c:      	orr.16b	v0, v0, v1
    3150:      	eor.16b	v1, v4, v5
    3154:      	orr.16b	v0, v0, v1
    3158:      	eor.16b	v1, v6, v7
    315c:      	orr.16b	v0, v0, v1
    3160:      	mov.d	x1, v0[0]
    3164:      	mov.d	x6, v0[1]
    3168:      	orr	x1, x1, x6
    316c:      	cbnz	x1, 0x31d0 <_mech_compact_numeric_41845_vector+0x1050>
    3170:      	add	x23, x23, #0x40
    3174:      	sub	x1, x13, #0x40
    3178:      	cmp	x23, x1
    317c:      	b.ls	0x310c <_mech_compact_numeric_41845_vector+0xf8c>
    3180:      	sub	x1, x13, x23
    3184:      	cmp	x1, #0x10
    3188:      	b.lo	0x31d0 <_mech_compact_numeric_41845_vector+0x1050>
    318c:      	ldr	q0, [x22, x23]
    3190:      	ldr	q1, [x24, x23]
    3194:      	eor.16b	v0, v0, v1
    3198:      	mov.d	x1, v0[0]
    319c:      	mov.d	x11, v0[1]
    31a0:      	orr	x6, x1, x11
    31a4:      	cbnz	x6, 0x31bc <_mech_compact_numeric_41845_vector+0x103c>
    31a8:      	add	x23, x23, #0x10
    31ac:      	sub	x1, x13, #0x10
    31b0:      	cmp	x23, x1
    31b4:      	b.ls	0x318c <_mech_compact_numeric_41845_vector+0x100c>
    31b8:      	b	0x31d0 <_mech_compact_numeric_41845_vector+0x1050>
    31bc:      	cmp	x1, xzr
    31c0:      	csel	x11, x1, x11, ne
    31c4:      	add	x13, x23, #0x8
    31c8:      	csel	x23, x23, x13, ne
    31cc:      	b	0x3278 <_mech_compact_numeric_41845_vector+0x10f8>
    31d0:      	add	x11, x23, #0x8
    31d4:      	cmp	x11, x13
    31d8:      	b.ls	0x324c <_mech_compact_numeric_41845_vector+0x10cc>
    31dc:      	mov	x22, x10
    31e0:      	cmp	x23, x13
    31e4:      	b.hs	0x323c <_mech_compact_numeric_41845_vector+0x10bc>
    31e8:      	add	x1, x10, x23
    31ec:      	cmp	x1, x4
    31f0:      	b.lo	0x31fc <_mech_compact_numeric_41845_vector+0x107c>
    31f4:      	mov	x11, x12
    31f8:      	b	0x320c <_mech_compact_numeric_41845_vector+0x108c>
    31fc:      	add	x6, x1, #0x1
    3200:      	cmp	x6, x1
    3204:      	b.lo	0x3af8 <_mech_compact_numeric_41845_vector+0x1978>
    3208:      	ldrb	w11, [x3, x1]
    320c:      	sub	x1, x19, #0x1
    3210:      	add	x1, x1, x23
    3214:      	cmp	x1, x4
    3218:      	b.lo	0x3224 <_mech_compact_numeric_41845_vector+0x10a4>
    321c:      	mov	x1, x12
    3220:      	b	0x3234 <_mech_compact_numeric_41845_vector+0x10b4>
    3224:      	add	x6, x23, x19
    3228:      	cmp	x6, x1
    322c:      	b.lo	0x3b04 <_mech_compact_numeric_41845_vector+0x1984>
    3230:      	ldrb	w1, [x3, x1]
    3234:      	cmp	x11, x1
    3238:      	b.eq	0x3244 <_mech_compact_numeric_41845_vector+0x10c4>
    323c:      	mov	x10, x22
    3240:      	b	0x3288 <_mech_compact_numeric_41845_vector+0x1108>
    3244:      	add	x23, x23, #0x1
    3248:      	b	0x31e0 <_mech_compact_numeric_41845_vector+0x1060>
    324c:      	add	x1, x3, x10
    3250:      	ldr	x11, [x1, x23]
    3254:      	mov	x1, x23
    3258:      	sub	x6, x19, #0x1
    325c:      	add	x6, x3, x6
    3260:      	ldr	x1, [x6, x1]
    3264:      	eor	x11, x1, x11
    3268:      	cmp	x11, #0x0
    326c:      	b.ne	0x3278 <_mech_compact_numeric_41845_vector+0x10f8>
    3270:      	add	x23, x23, #0x8
    3274:      	b	0x31d0 <_mech_compact_numeric_41845_vector+0x1050>
    3278:      	rbit	x11, x11
    327c:      	clz	x13, x11
    3280:      	lsr	x13, x13, #3
    3284:      	add	x23, x23, x13
    3288:      	cmp	x23, #0x0
    328c:      	b.ne	0x3298 <_mech_compact_numeric_41845_vector+0x1118>
    3290:      	mov	x0, #0x7ff              ; =2047
    3294:      	b	0x32f8 <_mech_compact_numeric_41845_vector+0x1178>
    3298:      	add	x1, x10, #0x1
    329c:      	cmp	x1, x10
    32a0:      	b.lo	0x3b10 <_mech_compact_numeric_41845_vector+0x1990>
    32a4:      	cmp	x23, x9
    32a8:      	b.hs	0x3b1c <_mech_compact_numeric_41845_vector+0x199c>
    32ac:      	ldrh	w13, [x8, x23, lsl #1]
    32b0:      	mov	x1, #0x3e               ; =62
    32b4:      	add	x6, x10, #0x1
    32b8:      	sub	x11, x6, x19
    32bc:      	sub	x6, x11, #0x1
    32c0:      	orr	x6, x6, #0x3
    32c4:      	clz	x19, x6
    32c8:      	sub	x6, x1, x19
    32cc:      	cmp	x13, x6
    32d0:      	b.lo	0x32e8 <_mech_compact_numeric_41845_vector+0x1168>
    32d4:      	sub	x1, x1, x19
    32d8:      	cmp	x13, x1
    32dc:      	b.lo	0x3b30 <_mech_compact_numeric_41845_vector+0x19b0>
    32e0:      	sub	x0, x19, #0x3e
    32e4:      	add	x12, x13, x0
    32e8:      	mov	x1, #0x7ff              ; =2047
    32ec:      	sub	x1, x1, x11
    32f0:      	orr	x1, x1, x23, lsl #11
    32f4:      	orr	x0, x1, x12, lsl #32
    32f8:      	cmp	x21, x0
    32fc:      	b.hs	0x3304 <_mech_compact_numeric_41845_vector+0x1184>
    3300:      	mov	x21, x0
    3304:      	add	w0, w10, #0x1
    3308:      	strh	w0, [x7, x15, lsl #1]
    330c:      	add	w0, w10, #0x1
    3310:      	and	x1, x14, #0xffffffffff
    3314:      	mov	x11, #0x7c15            ; =31765
    3318:      	movk	x11, #0x7f4a, lsl #16
    331c:      	movk	x11, #0x79b9, lsl #32
    3320:      	movk	x11, #0x9e37, lsl #48
    3324:      	mul	x1, x1, x11
    3328:      	lsr	x1, x1, #52
    332c:      	add	x1, x1, #0x1, lsl #12   ; =0x1000
    3330:      	strh	w0, [x7, x1, lsl #1]
    3334:      	lsr	x0, x21, #32
    3338:      	cmp	x0, #0x0
    333c:      	b.ne	0x3358 <_mech_compact_numeric_41845_vector+0x11d8>
    3340:      	and	x0, x20, #0xff
    3344:      	add	x0, x0, x0
    3348:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    334c:      	ldrh	w1, [x7, x0]
    3350:      	add	w1, w1, #0x1
    3354:      	strh	w1, [x7, x0]
    3358:      	lsr	x11, x21, #32
    335c:      	mov	x1, #0x0                ; =0
    3360:      	cmp	x11, #0x0
    3364:      	cset	x6, eq
    3368:      	ldur	x0, [sp, #0x60]
    336c:      	and	w11, w0, w6
    3370:      	mov	x0, #0x1                ; =1
    3374:      	tbnz	w11, #0x0, 0x33a8 <_mech_compact_numeric_41845_vector+0x1228>
    3378:      	str	x21, [x2, #0x28]
    337c:      	str	x10, [x2, #0x30]
    3380:      	mov	x0, x1
    3384:      	add	sp, sp, #0x80
    3388:      	ldp	x19, x20, [sp], #0x10
    338c:      	ldp	x21, x22, [sp], #0x10
    3390:      	ldp	x23, x24, [sp], #0x10
    3394:      	ldp	x25, x26, [sp], #0x10
    3398:      	ldp	x27, x28, [sp], #0x10
    339c:      	ldp	x29, x30, [sp], #0x10
    33a0:      	autibsp
    33a4:      	ret
    33a8:      	add	x1, x10, #0x1
    33ac:      	cmp	x1, x10
    33b0:      	b.lo	0x3b3c <_mech_compact_numeric_41845_vector+0x19bc>
    33b4:      	add	x10, x10, #0x1
    33b8:      	b	0x21ec <_mech_compact_numeric_41845_vector+0x6c>
    33bc:      	mov	x0, #0xa37f             ; =41855
    33c0:      	str	x0, [x2]
    33c4:      	mov	x0, #0x1                ; =1
    33c8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    33cc:      	mov	x0, #0xa38d             ; =41869
    33d0:      	str	x0, [x2]
    33d4:      	mov	x0, #0x1                ; =1
    33d8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    33dc:      	mov	x13, #0xa744            ; =42820
    33e0:      	str	x13, [x2]
    33e4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    33e8:      	mov	x0, #0xa745             ; =42821
    33ec:      	str	x0, [x2]
    33f0:      	mov	w0, #0x9301             ; =37633
    33f4:      	movk	w0, #0x1, lsl #16
    33f8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    33fc:      	mov	x1, #0xa747             ; =42823
    3400:      	str	x1, [x2]
    3404:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3408:      	mov	x1, #0xa748             ; =42824
    340c:      	str	x1, [x2]
    3410:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3414:      	mov	x0, #0xa749             ; =42825
    3418:      	str	x0, [x2]
    341c:      	mov	w0, #0x9301             ; =37633
    3420:      	movk	w0, #0x1, lsl #16
    3424:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3428:      	mov	x1, #0xa74c             ; =42828
    342c:      	str	x1, [x2]
    3430:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3434:      	mov	x1, #0xa74d             ; =42829
    3438:      	str	x1, [x2]
    343c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3440:      	mov	x0, #0xa74e             ; =42830
    3444:      	str	x0, [x2]
    3448:      	mov	w0, #0x9301             ; =37633
    344c:      	movk	w0, #0x1, lsl #16
    3450:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3454:      	mov	x7, #0xa72a             ; =42794
    3458:      	str	x7, [x2]
    345c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3460:      	mov	x13, #0xa72b            ; =42795
    3464:      	str	x13, [x2]
    3468:      	mov	w0, #0x9301             ; =37633
    346c:      	movk	w0, #0x1, lsl #16
    3470:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3474:      	mov	x1, #0xa72d             ; =42797
    3478:      	str	x1, [x2]
    347c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3480:      	mov	x1, #0xa72e             ; =42798
    3484:      	str	x1, [x2]
    3488:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    348c:      	mov	x0, #0xa72f             ; =42799
    3490:      	str	x0, [x2]
    3494:      	mov	w0, #0x9301             ; =37633
    3498:      	movk	w0, #0x1, lsl #16
    349c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34a0:      	mov	x1, #0xa733             ; =42803
    34a4:      	str	x1, [x2]
    34a8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34ac:      	mov	x1, #0xa734             ; =42804
    34b0:      	str	x1, [x2]
    34b4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34b8:      	mov	x0, #0xa735             ; =42805
    34bc:      	str	x0, [x2]
    34c0:      	mov	w0, #0x9301             ; =37633
    34c4:      	movk	w0, #0x1, lsl #16
    34c8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34cc:      	mov	x1, #0xa737             ; =42807
    34d0:      	str	x1, [x2]
    34d4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34d8:      	mov	x1, #0xa738             ; =42808
    34dc:      	str	x1, [x2]
    34e0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34e4:      	mov	x3, #0xa739             ; =42809
    34e8:      	str	x3, [x2]
    34ec:      	mov	w0, #0x9301             ; =37633
    34f0:      	movk	w0, #0x1, lsl #16
    34f4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    34f8:      	mov	x3, #0xa7c4             ; =42948
    34fc:      	str	x3, [x2]
    3500:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3504:      	mov	x9, #0xa7c5             ; =42949
    3508:      	str	x9, [x2]
    350c:      	mov	w0, #0x9301             ; =37633
    3510:      	movk	w0, #0x1, lsl #16
    3514:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3518:      	mov	x15, #0xa7c7            ; =42951
    351c:      	str	x15, [x2]
    3520:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3524:      	mov	x1, #0xa7c8             ; =42952
    3528:      	str	x1, [x2]
    352c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3530:      	mov	x0, #0xa7c9             ; =42953
    3534:      	str	x0, [x2]
    3538:      	mov	w0, #0x9301             ; =37633
    353c:      	movk	w0, #0x1, lsl #16
    3540:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3544:      	mov	x1, #0xa7cd             ; =42957
    3548:      	str	x1, [x2]
    354c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3550:      	mov	x1, #0xa7ce             ; =42958
    3554:      	str	x1, [x2]
    3558:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    355c:      	mov	x0, #0xa7cf             ; =42959
    3560:      	str	x0, [x2]
    3564:      	mov	w0, #0x9301             ; =37633
    3568:      	movk	w0, #0x1, lsl #16
    356c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3570:      	mov	x1, #0xa7d1             ; =42961
    3574:      	str	x1, [x2]
    3578:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    357c:      	mov	x1, #0xa7d2             ; =42962
    3580:      	str	x1, [x2]
    3584:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3588:      	mov	x0, #0xa7d3             ; =42963
    358c:      	str	x0, [x2]
    3590:      	mov	w0, #0x9301             ; =37633
    3594:      	movk	w0, #0x1, lsl #16
    3598:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    359c:      	mov	x14, #0xa7de            ; =42974
    35a0:      	str	x14, [x2]
    35a4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35a8:      	mov	x0, #0xa7df             ; =42975
    35ac:      	str	x0, [x2]
    35b0:      	mov	w0, #0x9301             ; =37633
    35b4:      	movk	w0, #0x1, lsl #16
    35b8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35bc:      	mov	x1, #0xa7e1             ; =42977
    35c0:      	str	x1, [x2]
    35c4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35c8:      	mov	x1, #0xa7e2             ; =42978
    35cc:      	str	x1, [x2]
    35d0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35d4:      	mov	x0, #0xa7e3             ; =42979
    35d8:      	str	x0, [x2]
    35dc:      	mov	w0, #0x9301             ; =37633
    35e0:      	movk	w0, #0x1, lsl #16
    35e4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35e8:      	mov	x1, #0xa7e6             ; =42982
    35ec:      	str	x1, [x2]
    35f0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    35f4:      	mov	x1, #0xa7e7             ; =42983
    35f8:      	str	x1, [x2]
    35fc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3600:      	mov	x0, #0xa7e8             ; =42984
    3604:      	str	x0, [x2]
    3608:      	mov	w0, #0x9301             ; =37633
    360c:      	movk	w0, #0x1, lsl #16
    3610:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3614:      	mov	x1, #0xa808             ; =43016
    3618:      	str	x1, [x2]
    361c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3620:      	mov	x0, #0xa80f             ; =43023
    3624:      	str	x0, [x2]
    3628:      	mov	x0, #0x9                ; =9
    362c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3630:      	mov	x1, #0xa81d             ; =43037
    3634:      	str	x1, [x2]
    3638:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    363c:      	mov	x1, #0xa83f             ; =43071
    3640:      	str	x1, [x2]
    3644:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3648:      	mov	x1, #0xa84d             ; =43085
    364c:      	str	x1, [x2]
    3650:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3654:      	mov	x1, #0xa90b             ; =43275
    3658:      	str	x1, [x2]
    365c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3660:      	mov	x0, #0xa915             ; =43285
    3664:      	str	x0, [x2]
    3668:      	mov	w0, #0x9301             ; =37633
    366c:      	movk	w0, #0x1, lsl #16
    3670:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3674:      	mov	x1, #0xa91f             ; =43295
    3678:      	str	x1, [x2]
    367c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3680:      	mov	x1, #0xa39d             ; =41885
    3684:      	str	x1, [x2]
    3688:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    368c:      	mov	x0, #0xa39e             ; =41886
    3690:      	str	x0, [x2]
    3694:      	mov	w0, #0x9301             ; =37633
    3698:      	movk	w0, #0x1, lsl #16
    369c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36a0:      	mov	x1, #0xa3a0             ; =41888
    36a4:      	str	x1, [x2]
    36a8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36ac:      	mov	x1, #0xa3a1             ; =41889
    36b0:      	str	x1, [x2]
    36b4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36b8:      	mov	x0, #0xa3a2             ; =41890
    36bc:      	str	x0, [x2]
    36c0:      	mov	w0, #0x9301             ; =37633
    36c4:      	movk	w0, #0x1, lsl #16
    36c8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36cc:      	mov	x1, #0xa3a6             ; =41894
    36d0:      	str	x1, [x2]
    36d4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36d8:      	mov	x4, #0xa3a7             ; =41895
    36dc:      	str	x4, [x2]
    36e0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36e4:      	mov	x10, #0xa3a8            ; =41896
    36e8:      	str	x10, [x2]
    36ec:      	mov	w0, #0x9301             ; =37633
    36f0:      	movk	w0, #0x1, lsl #16
    36f4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    36f8:      	mov	x1, #0xa3aa             ; =41898
    36fc:      	str	x1, [x2]
    3700:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3704:      	mov	x1, #0xa3ab             ; =41899
    3708:      	str	x1, [x2]
    370c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3710:      	mov	x0, #0xa3ac             ; =41900
    3714:      	str	x0, [x2]
    3718:      	mov	w0, #0x9301             ; =37633
    371c:      	movk	w0, #0x1, lsl #16
    3720:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3724:      	mov	x1, #0xa3b0             ; =41904
    3728:      	str	x1, [x2]
    372c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3730:      	mov	x1, #0xa3b1             ; =41905
    3734:      	str	x1, [x2]
    3738:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    373c:      	mov	x0, #0xa3b2             ; =41906
    3740:      	str	x0, [x2]
    3744:      	mov	w0, #0x9301             ; =37633
    3748:      	movk	w0, #0x1, lsl #16
    374c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3750:      	mov	x1, #0xa3b4             ; =41908
    3754:      	str	x1, [x2]
    3758:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    375c:      	mov	x1, #0xa3b5             ; =41909
    3760:      	str	x1, [x2]
    3764:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3768:      	mov	x0, #0xa3b6             ; =41910
    376c:      	str	x0, [x2]
    3770:      	mov	w0, #0x9301             ; =37633
    3774:      	movk	w0, #0x1, lsl #16
    3778:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    377c:      	mov	x8, #0xa3ba             ; =41914
    3780:      	str	x8, [x2]
    3784:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3788:      	mov	x13, #0xa3bb            ; =41915
    378c:      	str	x13, [x2]
    3790:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3794:      	mov	x0, #0xa3bc             ; =41916
    3798:      	str	x0, [x2]
    379c:      	mov	w0, #0x9301             ; =37633
    37a0:      	movk	w0, #0x1, lsl #16
    37a4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37a8:      	mov	x1, #0xa3be             ; =41918
    37ac:      	str	x1, [x2]
    37b0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37b4:      	mov	x1, #0xa3bf             ; =41919
    37b8:      	str	x1, [x2]
    37bc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37c0:      	mov	x0, #0xa3c0             ; =41920
    37c4:      	str	x0, [x2]
    37c8:      	mov	w0, #0x9301             ; =37633
    37cc:      	movk	w0, #0x1, lsl #16
    37d0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37d4:      	mov	x1, #0xa3e5             ; =41957
    37d8:      	str	x1, [x2]
    37dc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37e0:      	mov	x0, #0xa3e6             ; =41958
    37e4:      	str	x0, [x2]
    37e8:      	mov	w0, #0x9301             ; =37633
    37ec:      	movk	w0, #0x1, lsl #16
    37f0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    37f4:      	mov	x1, #0xa3e8             ; =41960
    37f8:      	str	x1, [x2]
    37fc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3800:      	mov	x1, #0xa3e9             ; =41961
    3804:      	str	x1, [x2]
    3808:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    380c:      	mov	x0, #0xa3ea             ; =41962
    3810:      	str	x0, [x2]
    3814:      	mov	w0, #0x9301             ; =37633
    3818:      	movk	w0, #0x1, lsl #16
    381c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3820:      	mov	x1, #0xa3ee             ; =41966
    3824:      	str	x1, [x2]
    3828:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    382c:      	mov	x1, #0xa3ef             ; =41967
    3830:      	str	x1, [x2]
    3834:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3838:      	mov	x0, #0xa3f0             ; =41968
    383c:      	str	x0, [x2]
    3840:      	mov	w0, #0x9301             ; =37633
    3844:      	movk	w0, #0x1, lsl #16
    3848:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    384c:      	mov	x4, #0xa3f2             ; =41970
    3850:      	str	x4, [x2]
    3854:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3858:      	mov	x9, #0xa3f3             ; =41971
    385c:      	str	x9, [x2]
    3860:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3864:      	mov	x15, #0xa3f4            ; =41972
    3868:      	str	x15, [x2]
    386c:      	mov	w0, #0x9301             ; =37633
    3870:      	movk	w0, #0x1, lsl #16
    3874:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3878:      	mov	x1, #0xa3f8             ; =41976
    387c:      	str	x1, [x2]
    3880:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3884:      	mov	x1, #0xa3f9             ; =41977
    3888:      	str	x1, [x2]
    388c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3890:      	mov	x0, #0xa3fa             ; =41978
    3894:      	str	x0, [x2]
    3898:      	mov	w0, #0x9301             ; =37633
    389c:      	movk	w0, #0x1, lsl #16
    38a0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38a4:      	mov	x1, #0xa3fc             ; =41980
    38a8:      	str	x1, [x2]
    38ac:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38b0:      	mov	x1, #0xa3fd             ; =41981
    38b4:      	str	x1, [x2]
    38b8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38bc:      	mov	x0, #0xa3fe             ; =41982
    38c0:      	str	x0, [x2]
    38c4:      	mov	w0, #0x9301             ; =37633
    38c8:      	movk	w0, #0x1, lsl #16
    38cc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38d0:      	mov	x1, #0xa402             ; =41986
    38d4:      	str	x1, [x2]
    38d8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38dc:      	mov	x1, #0xa403             ; =41987
    38e0:      	str	x1, [x2]
    38e4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38e8:      	mov	x7, #0xa404             ; =41988
    38ec:      	str	x7, [x2]
    38f0:      	mov	w0, #0x9301             ; =37633
    38f4:      	movk	w0, #0x1, lsl #16
    38f8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    38fc:      	mov	x13, #0xa406            ; =41990
    3900:      	str	x13, [x2]
    3904:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3908:      	mov	x1, #0xa407             ; =41991
    390c:      	str	x1, [x2]
    3910:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3914:      	mov	x0, #0xa408             ; =41992
    3918:      	str	x0, [x2]
    391c:      	mov	w0, #0x9301             ; =37633
    3920:      	movk	w0, #0x1, lsl #16
    3924:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3928:      	mov	x6, #0xa42b             ; =42027
    392c:      	str	x6, [x2]
    3930:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3934:      	mov	x0, #0xa432             ; =42034
    3938:      	str	x0, [x2]
    393c:      	mov	x0, #0x9                ; =9
    3940:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3944:      	mov	x1, #0xa440             ; =42048
    3948:      	str	x1, [x2]
    394c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3950:      	mov	x1, #0xa52e             ; =42286
    3954:      	str	x1, [x2]
    3958:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    395c:      	mov	x0, #0xa538             ; =42296
    3960:      	str	x0, [x2]
    3964:      	mov	w0, #0x9301             ; =37633
    3968:      	movk	w0, #0x1, lsl #16
    396c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3970:      	mov	x1, #0xa542             ; =42306
    3974:      	str	x1, [x2]
    3978:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    397c:      	mov	x1, #0xa557             ; =42327
    3980:      	str	x1, [x2]
    3984:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3988:      	mov	x0, #0xa558             ; =42328
    398c:      	str	x0, [x2]
    3990:      	mov	w0, #0x9301             ; =37633
    3994:      	movk	w0, #0x1, lsl #16
    3998:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    399c:      	mov	x1, #0xa55a             ; =42330
    39a0:      	str	x1, [x2]
    39a4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39a8:      	mov	x1, #0xa55b             ; =42331
    39ac:      	str	x1, [x2]
    39b0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39b4:      	mov	x0, #0xa55c             ; =42332
    39b8:      	str	x0, [x2]
    39bc:      	mov	w0, #0x9301             ; =37633
    39c0:      	movk	w0, #0x1, lsl #16
    39c4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39c8:      	mov	x1, #0xa560             ; =42336
    39cc:      	str	x1, [x2]
    39d0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39d4:      	mov	x1, #0xa561             ; =42337
    39d8:      	str	x1, [x2]
    39dc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39e0:      	mov	x0, #0xa562             ; =42338
    39e4:      	str	x0, [x2]
    39e8:      	mov	w0, #0x9301             ; =37633
    39ec:      	movk	w0, #0x1, lsl #16
    39f0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    39f4:      	mov	x3, #0xa564             ; =42340
    39f8:      	str	x3, [x2]
    39fc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a00:      	mov	x7, #0xa565             ; =42341
    3a04:      	str	x7, [x2]
    3a08:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a0c:      	mov	x13, #0xa566            ; =42342
    3a10:      	str	x13, [x2]
    3a14:      	mov	w0, #0x9301             ; =37633
    3a18:      	movk	w0, #0x1, lsl #16
    3a1c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a20:      	mov	x1, #0xa56a             ; =42346
    3a24:      	str	x1, [x2]
    3a28:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a2c:      	mov	x1, #0xa56b             ; =42347
    3a30:      	str	x1, [x2]
    3a34:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a38:      	mov	x0, #0xa56c             ; =42348
    3a3c:      	str	x0, [x2]
    3a40:      	mov	w0, #0x9301             ; =37633
    3a44:      	movk	w0, #0x1, lsl #16
    3a48:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a4c:      	mov	x1, #0xa56e             ; =42350
    3a50:      	str	x1, [x2]
    3a54:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a58:      	mov	x1, #0xa56f             ; =42351
    3a5c:      	str	x1, [x2]
    3a60:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a64:      	mov	x0, #0xa570             ; =42352
    3a68:      	str	x0, [x2]
    3a6c:      	mov	w0, #0x9301             ; =37633
    3a70:      	movk	w0, #0x1, lsl #16
    3a74:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a78:      	mov	x1, #0xa574             ; =42356
    3a7c:      	str	x1, [x2]
    3a80:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a84:      	mov	x1, #0xa575             ; =42357
    3a88:      	str	x1, [x2]
    3a8c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3a90:      	mov	x5, #0xa576             ; =42358
    3a94:      	str	x5, [x2]
    3a98:      	mov	w0, #0x9301             ; =37633
    3a9c:      	movk	w0, #0x1, lsl #16
    3aa0:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3aa4:      	mov	x11, #0xa578            ; =42360
    3aa8:      	str	x11, [x2]
    3aac:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3ab0:      	mov	x1, #0xa579             ; =42361
    3ab4:      	str	x1, [x2]
    3ab8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3abc:      	mov	x0, #0xa57a             ; =42362
    3ac0:      	str	x0, [x2]
    3ac4:      	mov	w0, #0x9301             ; =37633
    3ac8:      	movk	w0, #0x1, lsl #16
    3acc:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3ad0:      	mov	x4, #0xa59d             ; =42397
    3ad4:      	str	x4, [x2]
    3ad8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3adc:      	mov	x15, #0xa5a4            ; =42404
    3ae0:      	str	x15, [x2]
    3ae4:      	mov	x0, #0x9                ; =9
    3ae8:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3aec:      	mov	x1, #0xa5b2             ; =42418
    3af0:      	str	x1, [x2]
    3af4:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3af8:      	mov	x1, #0xa5d4             ; =42452
    3afc:      	str	x1, [x2]
    3b00:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3b04:      	mov	x1, #0xa5e2             ; =42466
    3b08:      	str	x1, [x2]
    3b0c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3b10:      	mov	x1, #0xa6a0             ; =42656
    3b14:      	str	x1, [x2]
    3b18:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3b1c:      	mov	x0, #0xa6aa             ; =42666
    3b20:      	str	x0, [x2]
    3b24:      	mov	w0, #0x9301             ; =37633
    3b28:      	movk	w0, #0x1, lsl #16
    3b2c:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3b30:      	mov	x1, #0xa6b4             ; =42676
    3b34:      	str	x1, [x2]
    3b38:      	b	0x3b44 <_mech_compact_numeric_41845_vector+0x19c4>
    3b3c:      	mov	x1, #0xab1f             ; =43807
    3b40:      	str	x1, [x2]
    3b44:      	ldr	x1, [x2]
    3b48:      	add	sp, sp, #0x80
    3b4c:      	ldp	x19, x20, [sp], #0x10
    3b50:      	ldp	x21, x22, [sp], #0x10
    3b54:      	ldp	x23, x24, [sp], #0x10
    3b58:      	ldp	x25, x26, [sp], #0x10
    3b5c:      	ldp	x27, x28, [sp], #0x10
    3b60:      	ldp	x29, x30, [sp], #0x10
    3b64:      	autibsp
    3b68:      	ret
		...
