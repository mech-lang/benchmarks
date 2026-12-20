0000000000002100 <_mech_compact_numeric_41845_vector>:
    2100:      	pacibsp
    2104:      	stp	x29, x30, [sp, #-0x10]!
    2108:      	mov	x29, sp
    210c:      	stp	x27, x28, [sp, #-0x10]!
    2110:      	stp	x25, x26, [sp, #-0x10]!
    2114:      	stp	x23, x24, [sp, #-0x10]!
    2118:      	stp	x21, x22, [sp, #-0x10]!
    211c:      	stp	x19, x20, [sp, #-0x10]!
    2120:      	sub	sp, sp, #0x80
    2124:      	ldr	x3, [x1, #0x70]
    2128:      	ldr	x3, [x1, #0x78]
    212c:      	ldr	x3, [x1]
    2130:      	ldr	x6, [x1, #0x8]
    2134:      	stur	x6, [sp, #0x70]
    2138:      	ldr	x4, [x1, #0x10]
    213c:      	ldr	x5, [x1, #0x18]
    2140:      	ldr	x7, [x1, #0x20]
    2144:      	stur	x7, [sp, #0x68]
    2148:      	ldr	x7, [x1, #0x28]
    214c:      	ldr	x8, [x1, #0x30]
    2150:      	ldr	x9, [x1, #0x38]
    2154:      	ldr	x9, [x1, #0x40]
    2158:      	ldr	x9, [x1, #0x48]
    215c:      	ldr	x9, [x1, #0x50]
    2160:      	ldr	x10, [x1, #0x58]
    2164:      	ldr	x11, [x1, #0x60]
    2168:      	ldr	x11, [x1, #0x68]
    216c:      	ldur	x0, [sp, #0x70]
    2170:      	cmp	x0, x3
    2174:      	b.lo	0x32bc <_mech_compact_numeric_41845_vector+0x11bc>
    2178:      	ldur	x6, [sp, #0x70]
    217c:      	sub	x12, x6, x3
    2180:      	cmp	x12, #0x2
    2184:      	cset	x0, hi
    2188:      	stur	x0, [sp, #0x60]
    218c:      	cmp	x12, #0x2
    2190:      	b.hi	0x219c <_mech_compact_numeric_41845_vector+0x9c>
    2194:      	mov	x21, #0x0               ; =0
    2198:      	b	0x3258 <_mech_compact_numeric_41845_vector+0x1158>
    219c:      	cmp	x12, #0x8
    21a0:      	b.hs	0x26a4 <_mech_compact_numeric_41845_vector+0x5a4>
    21a4:      	cmp	x12, #0x2
    21a8:      	b.hi	0x21b4 <_mech_compact_numeric_41845_vector+0xb4>
    21ac:      	mov	x21, #0x0               ; =0
    21b0:      	b	0x3258 <_mech_compact_numeric_41845_vector+0x1158>
    21b4:      	cmp	x12, #0x4
    21b8:      	b.hs	0x223c <_mech_compact_numeric_41845_vector+0x13c>
    21bc:      	mov	x0, #0x1                ; =1
    21c0:      	add	x1, x3, #0x1
    21c4:      	cmp	x1, x3
    21c8:      	b.lo	0x32cc <_mech_compact_numeric_41845_vector+0x11cc>
    21cc:      	cmp	x3, x5
    21d0:      	b.hs	0x32d8 <_mech_compact_numeric_41845_vector+0x11d8>
    21d4:      	ldrb	w13, [x4, x3]
    21d8:      	add	x11, x3, #0x2
    21dc:      	add	x14, x3, #0x1
    21e0:      	cmp	x11, x14
    21e4:      	b.lo	0x32ec <_mech_compact_numeric_41845_vector+0x11ec>
    21e8:      	add	x11, x3, #0x1
    21ec:      	cmp	x11, x5
    21f0:      	b.hs	0x32f8 <_mech_compact_numeric_41845_vector+0x11f8>
    21f4:      	add	x15, x3, #0x1
    21f8:      	ldrb	w15, [x4, x15]
    21fc:      	add	x1, x3, #0x2
    2200:      	cmp	x1, x3
    2204:      	b.lo	0x330c <_mech_compact_numeric_41845_vector+0x120c>
    2208:      	add	x1, x3, #0x3
    220c:      	add	x11, x3, #0x2
    2210:      	cmp	x1, x11
    2214:      	b.lo	0x3318 <_mech_compact_numeric_41845_vector+0x1218>
    2218:      	add	x0, x3, #0x2
    221c:      	cmp	x0, x5
    2220:      	b.hs	0x3324 <_mech_compact_numeric_41845_vector+0x1224>
    2224:      	add	x0, x3, #0x2
    2228:      	ldrb	w0, [x4, x0]
    222c:      	lsl	x0, x0, #16
    2230:      	orr	x0, x0, x15, lsl #8
    2234:      	orr	x13, x13, x0
    2238:      	b	0x22f8 <_mech_compact_numeric_41845_vector+0x1f8>
    223c:      	mov	x0, #0x1                ; =1
    2240:      	ldur	x1, [sp, #0x68]
    2244:      	cmp	x1, #0x1
    2248:      	ccmp	x7, x0, #0x4, ne
    224c:      	cset	x1, eq
    2250:      	cmp	x5, #0x4
    2254:      	cset	x11, hs
    2258:      	and	w1, w1, w11
    225c:      	sub	x11, x5, #0x4
    2260:      	cmp	x3, x11
    2264:      	cset	x11, ls
    2268:      	and	w1, w1, w11
    226c:      	uxtb	w1, w1
    2270:      	cbnz	x1, 0x22f4 <_mech_compact_numeric_41845_vector+0x1f4>
    2274:      	add	x1, x3, #0x1
    2278:      	cmp	x1, x3
    227c:      	b.lo	0x3338 <_mech_compact_numeric_41845_vector+0x1238>
    2280:      	cmp	x3, x5
    2284:      	b.hs	0x3344 <_mech_compact_numeric_41845_vector+0x1244>
    2288:      	ldrb	w13, [x4, x3]
    228c:      	add	x11, x3, #0x2
    2290:      	cmp	x11, x1
    2294:      	b.lo	0x3358 <_mech_compact_numeric_41845_vector+0x1258>
    2298:      	cmp	x1, x5
    229c:      	b.hs	0x3364 <_mech_compact_numeric_41845_vector+0x1264>
    22a0:      	ldrb	w14, [x4, x1]
    22a4:      	cmp	x11, x3
    22a8:      	b.lo	0x3378 <_mech_compact_numeric_41845_vector+0x1278>
    22ac:      	add	x15, x3, #0x3
    22b0:      	cmp	x15, x11
    22b4:      	b.lo	0x3384 <_mech_compact_numeric_41845_vector+0x1284>
    22b8:      	cmp	x11, x5
    22bc:      	b.hs	0x3390 <_mech_compact_numeric_41845_vector+0x1290>
    22c0:      	ldrb	w11, [x4, x11]
    22c4:      	cmp	x15, x3
    22c8:      	b.lo	0x33a4 <_mech_compact_numeric_41845_vector+0x12a4>
    22cc:      	add	x1, x3, #0x4
    22d0:      	cmp	x1, x15
    22d4:      	b.lo	0x33b0 <_mech_compact_numeric_41845_vector+0x12b0>
    22d8:      	cmp	x15, x5
    22dc:      	b.hs	0x33bc <_mech_compact_numeric_41845_vector+0x12bc>
    22e0:      	ldrb	w0, [x4, x15]
    22e4:      	orr	x1, x13, x14, lsl #8
    22e8:      	orr	x0, x11, x0, lsl #8
    22ec:      	orr	x13, x1, x0, lsl #16
    22f0:      	b	0x22f8 <_mech_compact_numeric_41845_vector+0x1f8>
    22f4:      	ldr	w13, [x4, x3]
    22f8:      	and	x11, x13, #0xffffff
    22fc:      	mov	w14, #0xa7bd            ; =42941
    2300:      	movk	w14, #0x1e35, lsl #16
    2304:      	mul	x11, x11, x14
    2308:      	ubfx	x14, x11, #20, #12
    230c:      	mov	x0, #0x1                ; =1
    2310:      	ldrh	w15, [x8, x14, lsl #1]
    2314:      	mov	x19, #0x0               ; =0
    2318:      	cmp	x15, #0x0
    231c:      	b.ne	0x232c <_mech_compact_numeric_41845_vector+0x22c>
    2320:      	mov	x20, x13
    2324:      	mov	x21, x19
    2328:      	b	0x25c8 <_mech_compact_numeric_41845_vector+0x4c8>
    232c:      	cmp	x12, #0x4
    2330:      	b.lo	0x2430 <_mech_compact_numeric_41845_vector+0x330>
    2334:      	ldur	x1, [sp, #0x68]
    2338:      	cmp	x1, #0x1
    233c:      	ccmp	x7, x0, #0x4, ne
    2340:      	cset	x1, eq
    2344:      	cmp	x5, #0x4
    2348:      	cset	x11, hs
    234c:      	and	w1, w1, w11
    2350:      	sub	x11, x15, #0x1
    2354:      	sub	x20, x5, #0x4
    2358:      	cmp	x11, x20
    235c:      	cset	x11, ls
    2360:      	and	w1, w1, w11
    2364:      	uxtb	w1, w1
    2368:      	cbnz	x1, 0x241c <_mech_compact_numeric_41845_vector+0x31c>
    236c:      	sub	x1, x15, #0x1
    2370:      	cmp	x15, x1
    2374:      	b.lo	0x33d0 <_mech_compact_numeric_41845_vector+0x12d0>
    2378:      	sub	x1, x15, #0x1
    237c:      	cmp	x1, x5
    2380:      	b.hs	0x33dc <_mech_compact_numeric_41845_vector+0x12dc>
    2384:      	sub	x1, x15, #0x1
    2388:      	ldrb	w20, [x4, x1]
    238c:      	add	x1, x15, #0x1
    2390:      	cmp	x1, x15
    2394:      	b.lo	0x33f0 <_mech_compact_numeric_41845_vector+0x12f0>
    2398:      	cmp	x15, x5
    239c:      	b.hs	0x33fc <_mech_compact_numeric_41845_vector+0x12fc>
    23a0:      	ldrb	w21, [x4, x15]
    23a4:      	add	x11, x15, #0x1
    23a8:      	sub	x1, x15, #0x1
    23ac:      	cmp	x11, x1
    23b0:      	b.lo	0x3410 <_mech_compact_numeric_41845_vector+0x1310>
    23b4:      	add	x11, x15, #0x2
    23b8:      	add	x1, x15, #0x1
    23bc:      	cmp	x11, x1
    23c0:      	b.lo	0x341c <_mech_compact_numeric_41845_vector+0x131c>
    23c4:      	add	x1, x15, #0x1
    23c8:      	cmp	x1, x5
    23cc:      	b.hs	0x3428 <_mech_compact_numeric_41845_vector+0x1328>
    23d0:      	add	x1, x15, #0x1
    23d4:      	ldrb	w11, [x4, x1]
    23d8:      	add	x1, x15, #0x2
    23dc:      	sub	x22, x15, #0x1
    23e0:      	cmp	x1, x22
    23e4:      	b.lo	0x343c <_mech_compact_numeric_41845_vector+0x133c>
    23e8:      	add	x1, x15, #0x3
    23ec:      	add	x25, x15, #0x2
    23f0:      	cmp	x1, x25
    23f4:      	b.lo	0x3448 <_mech_compact_numeric_41845_vector+0x1348>
    23f8:      	add	x1, x15, #0x2
    23fc:      	cmp	x1, x5
    2400:      	b.hs	0x3454 <_mech_compact_numeric_41845_vector+0x1354>
    2404:      	add	x1, x15, #0x2
    2408:      	ldrb	w1, [x4, x1]
    240c:      	orr	x20, x20, x21, lsl #8
    2410:      	orr	x1, x11, x1, lsl #8
    2414:      	orr	x1, x20, x1, lsl #16
    2418:      	b	0x2424 <_mech_compact_numeric_41845_vector+0x324>
    241c:      	sub	x1, x15, #0x1
    2420:      	ldr	w1, [x4, x1]
    2424:      	mov	x11, #0x4               ; =4
    2428:      	mov	x20, x13
    242c:      	b	0x2498 <_mech_compact_numeric_41845_vector+0x398>
    2430:      	sub	x11, x15, #0x1
    2434:      	cmp	x15, x11
    2438:      	b.lo	0x3468 <_mech_compact_numeric_41845_vector+0x1368>
    243c:      	sub	x1, x15, #0x1
    2440:      	cmp	x1, x5
    2444:      	b.hs	0x3474 <_mech_compact_numeric_41845_vector+0x1374>
    2448:      	ldrb	w20, [x4, x1]
    244c:      	add	x22, x15, #0x1
    2450:      	cmp	x22, x15
    2454:      	b.lo	0x3488 <_mech_compact_numeric_41845_vector+0x1388>
    2458:      	cmp	x15, x5
    245c:      	b.hs	0x3494 <_mech_compact_numeric_41845_vector+0x1394>
    2460:      	ldrb	w21, [x4, x15]
    2464:      	cmp	x22, x11
    2468:      	b.lo	0x34a8 <_mech_compact_numeric_41845_vector+0x13a8>
    246c:      	add	x1, x15, #0x2
    2470:      	cmp	x1, x22
    2474:      	b.lo	0x34b4 <_mech_compact_numeric_41845_vector+0x13b4>
    2478:      	cmp	x22, x5
    247c:      	b.hs	0x34c0 <_mech_compact_numeric_41845_vector+0x13c0>
    2480:      	ldrb	w1, [x4, x22]
    2484:      	lsl	x1, x1, #16
    2488:      	orr	x1, x1, x21, lsl #8
    248c:      	orr	x1, x20, x1
    2490:      	mov	x11, x12
    2494:      	mov	x20, x13
    2498:      	eor	x1, x1, x20
    249c:      	and	x21, x1, #0xffffff
    24a0:      	cmp	x21, #0x0
    24a4:      	b.eq	0x24b0 <_mech_compact_numeric_41845_vector+0x3b0>
    24a8:      	mov	x21, x19
    24ac:      	b	0x25c8 <_mech_compact_numeric_41845_vector+0x4c8>
    24b0:      	rbit	x1, x1
    24b4:      	clz	x1, x1
    24b8:      	lsr	x21, x1, #3
    24bc:      	cmp	x11, x21
    24c0:      	b.hs	0x24c8 <_mech_compact_numeric_41845_vector+0x3c8>
    24c4:      	mov	x21, x11
    24c8:      	cmp	x21, x11
    24cc:      	ccmp	x21, x12, #0x2, eq
    24d0:      	b.hs	0x25c8 <_mech_compact_numeric_41845_vector+0x4c8>
    24d4:      	add	x1, x3, x12
    24d8:      	cmp	x1, x3
    24dc:      	b.lo	0x34d4 <_mech_compact_numeric_41845_vector+0x13d4>
    24e0:      	sub	x22, x15, #0x1
    24e4:      	cmp	x1, x5
    24e8:      	ccmp	x22, x3, #0x2, ls
    24ec:      	b.hs	0x34e0 <_mech_compact_numeric_41845_vector+0x13e0>
    24f0:      	add	x1, x21, #0x8
    24f4:      	cmp	x1, x21
    24f8:      	b.lo	0x34f0 <_mech_compact_numeric_41845_vector+0x13f0>
    24fc:      	cmp	x1, x12
    2500:      	b.ls	0x2570 <_mech_compact_numeric_41845_vector+0x470>
    2504:      	mov	x6, x3
    2508:      	cmp	x21, x12
    250c:      	b.hs	0x2560 <_mech_compact_numeric_41845_vector+0x460>
    2510:      	add	x1, x3, x21
    2514:      	cmp	x1, x5
    2518:      	b.lo	0x2524 <_mech_compact_numeric_41845_vector+0x424>
    251c:      	mov	x11, x19
    2520:      	b	0x2534 <_mech_compact_numeric_41845_vector+0x434>
    2524:      	add	x11, x1, #0x1
    2528:      	cmp	x11, x1
    252c:      	b.lo	0x34fc <_mech_compact_numeric_41845_vector+0x13fc>
    2530:      	ldrb	w11, [x4, x1]
    2534:      	add	x1, x22, x21
    2538:      	cmp	x1, x5
    253c:      	b.lo	0x2548 <_mech_compact_numeric_41845_vector+0x448>
    2540:      	mov	x1, x19
    2544:      	b	0x2558 <_mech_compact_numeric_41845_vector+0x458>
    2548:      	add	x23, x21, x15
    254c:      	cmp	x23, x1
    2550:      	b.lo	0x3508 <_mech_compact_numeric_41845_vector+0x1408>
    2554:      	ldrb	w1, [x4, x1]
    2558:      	cmp	x11, x1
    255c:      	b.eq	0x2568 <_mech_compact_numeric_41845_vector+0x468>
    2560:      	mov	x3, x6
    2564:      	b	0x25c8 <_mech_compact_numeric_41845_vector+0x4c8>
    2568:      	add	x21, x21, #0x1
    256c:      	b	0x2508 <_mech_compact_numeric_41845_vector+0x408>
    2570:      	add	x1, x3, x21
    2574:      	sub	x11, x5, #0x7
    2578:      	cmp	x5, #0x6
    257c:      	csel	x23, x11, x19, hi
    2580:      	cmp	x1, x23
    2584:      	b.lo	0x2590 <_mech_compact_numeric_41845_vector+0x490>
    2588:      	mov	x11, x19
    258c:      	b	0x2594 <_mech_compact_numeric_41845_vector+0x494>
    2590:      	ldr	x11, [x4, x1]
    2594:      	add	x1, x22, x21
    2598:      	cmp	x1, x23
    259c:      	b.lo	0x25a8 <_mech_compact_numeric_41845_vector+0x4a8>
    25a0:      	mov	x1, x19
    25a4:      	b	0x25ac <_mech_compact_numeric_41845_vector+0x4ac>
    25a8:      	ldr	x1, [x4, x1]
    25ac:      	eor	x1, x1, x11
    25b0:      	cmp	x1, #0x0
    25b4:      	b.eq	0x269c <_mech_compact_numeric_41845_vector+0x59c>
    25b8:      	rbit	x1, x1
    25bc:      	clz	x1, x1
    25c0:      	lsr	x1, x1, #3
    25c4:      	add	x21, x21, x1
    25c8:      	cmp	x21, #0x0
    25cc:      	b.ne	0x25d8 <_mech_compact_numeric_41845_vector+0x4d8>
    25d0:      	mov	x21, #0x7ff             ; =2047
    25d4:      	b	0x262c <_mech_compact_numeric_41845_vector+0x52c>
    25d8:      	add	x1, x3, #0x1
    25dc:      	cmp	x1, x3
    25e0:      	b.lo	0x3514 <_mech_compact_numeric_41845_vector+0x1414>
    25e4:      	cmp	x21, x10
    25e8:      	b.hs	0x3520 <_mech_compact_numeric_41845_vector+0x1420>
    25ec:      	ldrh	w12, [x9, x21, lsl #1]
    25f0:      	mov	x1, #0x3e               ; =62
    25f4:      	add	x11, x3, #0x1
    25f8:      	sub	x11, x11, x15
    25fc:      	sub	x0, x11, #0x1
    2600:      	orr	x0, x0, #0x3
    2604:      	clz	x0, x0
    2608:      	sub	x1, x1, x0
    260c:      	cmp	x12, x1
    2610:      	b.lo	0x261c <_mech_compact_numeric_41845_vector+0x51c>
    2614:      	sub	x0, x0, #0x3e
    2618:      	add	x19, x12, x0
    261c:      	mov	x0, #0x7ff              ; =2047
    2620:      	sub	x0, x0, x11
    2624:      	orr	x0, x0, x21, lsl #11
    2628:      	orr	x21, x0, x19, lsl #32
    262c:      	cmp	x15, #0x0
    2630:      	b.eq	0x2644 <_mech_compact_numeric_41845_vector+0x544>
    2634:      	mov	x0, #0x7ff              ; =2047
    2638:      	cmp	x21, #0x7fe
    263c:      	b.hi	0x2644 <_mech_compact_numeric_41845_vector+0x544>
    2640:      	mov	x21, x0
    2644:      	add	w0, w3, #0x1
    2648:      	strh	w0, [x8, x14, lsl #1]
    264c:      	add	w11, w3, #0x1
    2650:      	and	x12, x13, #0xffffffffff
    2654:      	mov	x13, #0x7c15            ; =31765
    2658:      	movk	x13, #0x7f4a, lsl #16
    265c:      	movk	x13, #0x79b9, lsl #32
    2660:      	movk	x13, #0x9e37, lsl #48
    2664:      	mul	x12, x12, x13
    2668:      	lsr	x12, x12, #52
    266c:      	add	x12, x12, #0x1, lsl #12 ; =0x1000
    2670:      	strh	w11, [x8, x12, lsl #1]
    2674:      	lsr	x11, x21, #32
    2678:      	cmp	x11, #0x0
    267c:      	b.ne	0x3258 <_mech_compact_numeric_41845_vector+0x1158>
    2680:      	and	x0, x20, #0xff
    2684:      	add	x0, x0, x0
    2688:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    268c:      	ldrh	w1, [x8, x0]
    2690:      	add	w1, w1, #0x1
    2694:      	strh	w1, [x8, x0]
    2698:      	b	0x3258 <_mech_compact_numeric_41845_vector+0x1158>
    269c:      	add	x21, x21, #0x8
    26a0:      	b	0x24f0 <_mech_compact_numeric_41845_vector+0x3f0>
    26a4:      	cmp	x12, #0x102
    26a8:      	b.ls	0x26b0 <_mech_compact_numeric_41845_vector+0x5b0>
    26ac:      	mov	x12, #0x102             ; =258
    26b0:      	mov	x0, #0x1                ; =1
    26b4:      	ldur	x1, [sp, #0x68]
    26b8:      	cmp	x1, #0x1
    26bc:      	ccmp	x7, x0, #0x4, ne
    26c0:      	cset	x1, eq
    26c4:      	cmp	x5, #0x8
    26c8:      	cset	x11, hs
    26cc:      	and	w22, w1, w11
    26d0:      	sub	x23, x5, #0x8
    26d4:      	cmp	x3, x23
    26d8:      	cset	x1, ls
    26dc:      	and	w1, w22, w1
    26e0:      	uxtb	w1, w1
    26e4:      	cbnz	x1, 0x2838 <_mech_compact_numeric_41845_vector+0x738>
    26e8:      	add	x1, x3, #0x1
    26ec:      	cmp	x1, x3
    26f0:      	b.lo	0x3534 <_mech_compact_numeric_41845_vector+0x1434>
    26f4:      	cmp	x3, x5
    26f8:      	b.hs	0x3540 <_mech_compact_numeric_41845_vector+0x1440>
    26fc:      	ldrb	w13, [x4, x3]
    2700:      	add	x11, x3, #0x2
    2704:      	cmp	x11, x1
    2708:      	b.lo	0x3554 <_mech_compact_numeric_41845_vector+0x1454>
    270c:      	cmp	x1, x5
    2710:      	b.hs	0x3560 <_mech_compact_numeric_41845_vector+0x1460>
    2714:      	ldrb	w14, [x4, x1]
    2718:      	cmp	x11, x3
    271c:      	b.lo	0x3574 <_mech_compact_numeric_41845_vector+0x1474>
    2720:      	add	x27, x3, #0x3
    2724:      	cmp	x27, x11
    2728:      	b.lo	0x3580 <_mech_compact_numeric_41845_vector+0x1480>
    272c:      	cmp	x11, x5
    2730:      	b.hs	0x358c <_mech_compact_numeric_41845_vector+0x148c>
    2734:      	ldrb	w15, [x4, x11]
    2738:      	cmp	x27, x3
    273c:      	b.lo	0x35a0 <_mech_compact_numeric_41845_vector+0x14a0>
    2740:      	add	x1, x3, #0x4
    2744:      	cmp	x1, x27
    2748:      	b.lo	0x35ac <_mech_compact_numeric_41845_vector+0x14ac>
    274c:      	cmp	x27, x5
    2750:      	b.hs	0x35b8 <_mech_compact_numeric_41845_vector+0x14b8>
    2754:      	ldrb	w19, [x4, x27]
    2758:      	add	x1, x3, #0x4
    275c:      	cmp	x1, x3
    2760:      	b.lo	0x35cc <_mech_compact_numeric_41845_vector+0x14cc>
    2764:      	add	x1, x3, #0x5
    2768:      	add	x11, x3, #0x4
    276c:      	cmp	x1, x11
    2770:      	b.lo	0x35d8 <_mech_compact_numeric_41845_vector+0x14d8>
    2774:      	add	x11, x3, #0x4
    2778:      	cmp	x11, x5
    277c:      	b.hs	0x35e4 <_mech_compact_numeric_41845_vector+0x14e4>
    2780:      	add	x11, x3, #0x4
    2784:      	ldrb	w20, [x4, x11]
    2788:      	add	x1, x3, #0x5
    278c:      	cmp	x1, x3
    2790:      	b.lo	0x35f8 <_mech_compact_numeric_41845_vector+0x14f8>
    2794:      	add	x1, x3, #0x6
    2798:      	add	x11, x3, #0x5
    279c:      	cmp	x1, x11
    27a0:      	b.lo	0x3604 <_mech_compact_numeric_41845_vector+0x1504>
    27a4:      	add	x1, x3, #0x5
    27a8:      	cmp	x1, x5
    27ac:      	b.hs	0x3610 <_mech_compact_numeric_41845_vector+0x1510>
    27b0:      	add	x1, x3, #0x5
    27b4:      	ldrb	w27, [x4, x1]
    27b8:      	add	x1, x3, #0x6
    27bc:      	cmp	x1, x3
    27c0:      	b.lo	0x3624 <_mech_compact_numeric_41845_vector+0x1524>
    27c4:      	add	x1, x3, #0x7
    27c8:      	add	x11, x3, #0x6
    27cc:      	cmp	x1, x11
    27d0:      	b.lo	0x3630 <_mech_compact_numeric_41845_vector+0x1530>
    27d4:      	add	x1, x3, #0x6
    27d8:      	cmp	x1, x5
    27dc:      	b.hs	0x363c <_mech_compact_numeric_41845_vector+0x153c>
    27e0:      	add	x1, x3, #0x6
    27e4:      	ldrb	w11, [x4, x1]
    27e8:      	add	x1, x3, #0x7
    27ec:      	cmp	x1, x3
    27f0:      	b.lo	0x3650 <_mech_compact_numeric_41845_vector+0x1550>
    27f4:      	add	x1, x3, #0x8
    27f8:      	add	x21, x3, #0x7
    27fc:      	cmp	x1, x21
    2800:      	b.lo	0x365c <_mech_compact_numeric_41845_vector+0x155c>
    2804:      	add	x1, x3, #0x7
    2808:      	cmp	x1, x5
    280c:      	b.hs	0x3668 <_mech_compact_numeric_41845_vector+0x1568>
    2810:      	add	x1, x3, #0x7
    2814:      	ldrb	w1, [x4, x1]
    2818:      	orr	x13, x13, x14, lsl #8
    281c:      	orr	x14, x15, x19, lsl #8
    2820:      	orr	x13, x13, x14, lsl #16
    2824:      	orr	x14, x20, x27, lsl #8
    2828:      	orr	x11, x11, x1, lsl #8
    282c:      	orr	x11, x14, x11, lsl #16
    2830:      	orr	x13, x13, x11, lsl #32
    2834:      	b	0x283c <_mech_compact_numeric_41845_vector+0x73c>
    2838:      	ldr	x13, [x4, x3]
    283c:      	and	x1, x13, #0xffffff
    2840:      	mov	w11, #0xa7bd            ; =42941
    2844:      	movk	w11, #0x1e35, lsl #16
    2848:      	mul	x1, x1, x11
    284c:      	ubfx	x14, x1, #20, #12
    2850:      	ldrh	w24, [x8, x14, lsl #1]
    2854:      	mov	x15, #0x0               ; =0
    2858:      	cmp	x24, #0x0
    285c:      	b.ne	0x286c <_mech_compact_numeric_41845_vector+0x76c>
    2860:      	mov	x21, #0x7ff             ; =2047
    2864:      	mov	x20, x13
    2868:      	b	0x3204 <_mech_compact_numeric_41845_vector+0x1104>
    286c:      	and	x1, x13, #0xffffffffff
    2870:      	mov	x11, #0x7c15            ; =31765
    2874:      	movk	x11, #0x7f4a, lsl #16
    2878:      	movk	x11, #0x79b9, lsl #32
    287c:      	movk	x11, #0x9e37, lsl #48
    2880:      	mul	x1, x1, x11
    2884:      	lsr	x1, x1, #52
    2888:      	add	x1, x1, #0x1, lsl #12   ; =0x1000
    288c:      	ldrh	w19, [x8, x1, lsl #1]
    2890:      	sub	x1, x24, #0x1
    2894:      	cmp	x1, x23
    2898:      	cset	x1, ls
    289c:      	and	w1, w22, w1
    28a0:      	uxtb	w1, w1
    28a4:      	cbnz	x1, 0x2a2c <_mech_compact_numeric_41845_vector+0x92c>
    28a8:      	sub	x1, x24, #0x1
    28ac:      	cmp	x24, x1
    28b0:      	b.lo	0x367c <_mech_compact_numeric_41845_vector+0x157c>
    28b4:      	sub	x1, x24, #0x1
    28b8:      	cmp	x1, x5
    28bc:      	b.hs	0x3688 <_mech_compact_numeric_41845_vector+0x1588>
    28c0:      	sub	x1, x24, #0x1
    28c4:      	ldrb	w20, [x4, x1]
    28c8:      	add	x1, x24, #0x1
    28cc:      	cmp	x1, x24
    28d0:      	b.lo	0x369c <_mech_compact_numeric_41845_vector+0x159c>
    28d4:      	cmp	x24, x5
    28d8:      	b.hs	0x36a8 <_mech_compact_numeric_41845_vector+0x15a8>
    28dc:      	ldrb	w21, [x4, x24]
    28e0:      	add	x11, x24, #0x1
    28e4:      	sub	x1, x24, #0x1
    28e8:      	cmp	x11, x1
    28ec:      	b.lo	0x36bc <_mech_compact_numeric_41845_vector+0x15bc>
    28f0:      	add	x1, x24, #0x2
    28f4:      	add	x11, x24, #0x1
    28f8:      	cmp	x1, x11
    28fc:      	b.lo	0x36c8 <_mech_compact_numeric_41845_vector+0x15c8>
    2900:      	add	x1, x24, #0x1
    2904:      	cmp	x1, x5
    2908:      	b.hs	0x36d4 <_mech_compact_numeric_41845_vector+0x15d4>
    290c:      	add	x1, x24, #0x1
    2910:      	ldrb	w25, [x4, x1]
    2914:      	add	x1, x24, #0x2
    2918:      	sub	x11, x24, #0x1
    291c:      	cmp	x1, x11
    2920:      	b.lo	0x36e8 <_mech_compact_numeric_41845_vector+0x15e8>
    2924:      	add	x11, x24, #0x3
    2928:      	add	x1, x24, #0x2
    292c:      	cmp	x11, x1
    2930:      	b.lo	0x36f4 <_mech_compact_numeric_41845_vector+0x15f4>
    2934:      	add	x1, x24, #0x2
    2938:      	cmp	x1, x5
    293c:      	b.hs	0x3700 <_mech_compact_numeric_41845_vector+0x1600>
    2940:      	add	x1, x24, #0x2
    2944:      	ldrb	w26, [x4, x1]
    2948:      	sub	x1, x24, #0x1
    294c:      	cmp	x11, x1
    2950:      	b.lo	0x3714 <_mech_compact_numeric_41845_vector+0x1614>
    2954:      	add	x1, x24, #0x4
    2958:      	cmp	x1, x11
    295c:      	b.lo	0x3720 <_mech_compact_numeric_41845_vector+0x1620>
    2960:      	cmp	x11, x5
    2964:      	b.hs	0x372c <_mech_compact_numeric_41845_vector+0x162c>
    2968:      	ldrb	w27, [x4, x11]
    296c:      	add	x1, x24, #0x4
    2970:      	sub	x11, x24, #0x1
    2974:      	cmp	x1, x11
    2978:      	b.lo	0x3740 <_mech_compact_numeric_41845_vector+0x1640>
    297c:      	add	x11, x24, #0x5
    2980:      	add	x1, x24, #0x4
    2984:      	cmp	x11, x1
    2988:      	b.lo	0x374c <_mech_compact_numeric_41845_vector+0x164c>
    298c:      	add	x11, x24, #0x4
    2990:      	cmp	x11, x5
    2994:      	b.hs	0x3758 <_mech_compact_numeric_41845_vector+0x1658>
    2998:      	add	x1, x24, #0x4
    299c:      	ldrb	w28, [x4, x1]
    29a0:      	add	x1, x24, #0x5
    29a4:      	sub	x11, x24, #0x1
    29a8:      	cmp	x1, x11
    29ac:      	b.lo	0x376c <_mech_compact_numeric_41845_vector+0x166c>
    29b0:      	add	x1, x24, #0x6
    29b4:      	add	x11, x24, #0x5
    29b8:      	cmp	x1, x11
    29bc:      	b.lo	0x3778 <_mech_compact_numeric_41845_vector+0x1678>
    29c0:      	add	x1, x24, #0x5
    29c4:      	cmp	x1, x5
    29c8:      	b.hs	0x3784 <_mech_compact_numeric_41845_vector+0x1684>
    29cc:      	add	x1, x24, #0x5
    29d0:      	ldrb	w11, [x4, x1]
    29d4:      	add	x1, x24, #0x6
    29d8:      	sub	x6, x24, #0x1
    29dc:      	cmp	x1, x6
    29e0:      	b.lo	0x3798 <_mech_compact_numeric_41845_vector+0x1698>
    29e4:      	add	x1, x24, #0x7
    29e8:      	add	x6, x24, #0x6
    29ec:      	cmp	x1, x6
    29f0:      	b.lo	0x37a4 <_mech_compact_numeric_41845_vector+0x16a4>
    29f4:      	add	x1, x24, #0x6
    29f8:      	cmp	x1, x5
    29fc:      	b.hs	0x37b0 <_mech_compact_numeric_41845_vector+0x16b0>
    2a00:      	add	x1, x24, #0x6
    2a04:      	ldrb	w1, [x4, x1]
    2a08:      	orr	x20, x20, x21, lsl #8
    2a0c:      	orr	x6, x25, x26, lsl #8
    2a10:      	orr	x20, x20, x6, lsl #16
    2a14:      	orr	x21, x27, x28, lsl #8
    2a18:      	orr	x1, x11, x1, lsl #8
    2a1c:      	orr	x1, x21, x1, lsl #16
    2a20:      	orr	x11, x20, x1, lsl #32
    2a24:      	mov	x20, x13
    2a28:      	b	0x2a38 <_mech_compact_numeric_41845_vector+0x938>
    2a2c:      	sub	x1, x24, #0x1
    2a30:      	ldr	x11, [x4, x1]
    2a34:      	mov	x20, x13
    2a38:      	eor	x1, x11, x20
    2a3c:      	and	x6, x1, #0xffffff
    2a40:      	cmp	x6, #0x0
    2a44:      	b.eq	0x2a50 <_mech_compact_numeric_41845_vector+0x950>
    2a48:      	mov	x21, x15
    2a4c:      	b	0x2cd4 <_mech_compact_numeric_41845_vector+0xbd4>
    2a50:      	rbit	x11, x1
    2a54:      	clz	x11, x11
    2a58:      	lsr	x21, x11, #3
    2a5c:      	cmp	x21, #0x8
    2a60:      	b.ls	0x2a68 <_mech_compact_numeric_41845_vector+0x968>
    2a64:      	mov	x21, #0x8               ; =8
    2a68:      	cmp	x21, #0x8
    2a6c:      	ccmp	x21, x12, #0x2, eq
    2a70:      	b.hs	0x2cd4 <_mech_compact_numeric_41845_vector+0xbd4>
    2a74:      	add	x1, x3, x12
    2a78:      	cmp	x1, x3
    2a7c:      	b.lo	0x37c4 <_mech_compact_numeric_41845_vector+0x16c4>
    2a80:      	sub	x11, x24, #0x1
    2a84:      	cmp	x1, x5
    2a88:      	ccmp	x11, x3, #0x2, ls
    2a8c:      	b.hs	0x37d0 <_mech_compact_numeric_41845_vector+0x16d0>
    2a90:      	mov	x1, #0x8                ; =8
    2a94:      	mov	x11, #-0x9              ; =-9
    2a98:      	cmp	x21, x12
    2a9c:      	ccmp	x12, x1, #0x0, ls
    2aa0:      	ccmp	x12, x11, #0x2, hs
    2aa4:      	b.ls	0x2b30 <_mech_compact_numeric_41845_vector+0xa30>
    2aa8:      	add	x1, x21, #0x8
    2aac:      	cmp	x1, x21
    2ab0:      	b.lo	0x37e0 <_mech_compact_numeric_41845_vector+0x16e0>
    2ab4:      	cmp	x1, x12
    2ab8:      	b.ls	0x2ac8 <_mech_compact_numeric_41845_vector+0x9c8>
    2abc:      	mov	x6, x3
    2ac0:      	mov	x25, x12
    2ac4:      	b	0x2c40 <_mech_compact_numeric_41845_vector+0xb40>
    2ac8:      	add	x11, x3, x21
    2acc:      	sub	x1, x5, #0x7
    2ad0:      	cmp	x5, #0x6
    2ad4:      	csel	x25, x1, x15, hi
    2ad8:      	cmp	x11, x25
    2adc:      	b.lo	0x2ae8 <_mech_compact_numeric_41845_vector+0x9e8>
    2ae0:      	mov	x11, x15
    2ae4:      	b	0x2aec <_mech_compact_numeric_41845_vector+0x9ec>
    2ae8:      	ldr	x11, [x4, x11]
    2aec:      	sub	x1, x24, #0x1
    2af0:      	add	x1, x1, x21
    2af4:      	cmp	x1, x25
    2af8:      	b.lo	0x2b04 <_mech_compact_numeric_41845_vector+0xa04>
    2afc:      	mov	x1, x15
    2b00:      	b	0x2b08 <_mech_compact_numeric_41845_vector+0xa08>
    2b04:      	ldr	x1, [x4, x1]
    2b08:      	eor	x1, x1, x11
    2b0c:      	cmp	x1, #0x0
    2b10:      	b.eq	0x2b28 <_mech_compact_numeric_41845_vector+0xa28>
    2b14:      	rbit	x1, x1
    2b18:      	clz	x1, x1
    2b1c:      	lsr	x1, x1, #3
    2b20:      	add	x21, x21, x1
    2b24:      	b	0x2cd4 <_mech_compact_numeric_41845_vector+0xbd4>
    2b28:      	add	x21, x21, #0x8
    2b2c:      	b	0x2aa8 <_mech_compact_numeric_41845_vector+0x9a8>
    2b30:      	sub	x1, x12, x21
    2b34:      	cmp	x1, #0x8
    2b38:      	b.lo	0x2c2c <_mech_compact_numeric_41845_vector+0xb2c>
    2b3c:      	sub	x1, x24, #0x1
    2b40:      	add	x25, x4, x1
    2b44:      	ldr	x1, [x25, x21]
    2b48:      	add	x26, x4, x3
    2b4c:      	ldr	x6, [x26, x21]
    2b50:      	eor	x11, x1, x6
    2b54:      	cbnz	x11, 0x2cc4 <_mech_compact_numeric_41845_vector+0xbc4>
    2b58:      	add	x21, x21, #0x8
    2b5c:      	sub	x6, x12, x21
    2b60:      	cmp	x6, #0x40
    2b64:      	b.lo	0x2bdc <_mech_compact_numeric_41845_vector+0xadc>
    2b68:      	ldr	q6, [x25, x21]
    2b6c:      	ldr	q7, [x26, x21]
    2b70:      	add	x6, x25, #0x10
    2b74:      	ldr	q16, [x6, x21]
    2b78:      	add	x6, x26, #0x10
    2b7c:      	ldr	q17, [x6, x21]
    2b80:      	add	x6, x25, #0x20
    2b84:      	ldr	q18, [x6, x21]
    2b88:      	add	x6, x26, #0x20
    2b8c:      	ldr	q19, [x6, x21]
    2b90:      	add	x6, x25, #0x30
    2b94:      	ldr	q20, [x6, x21]
    2b98:      	add	x6, x26, #0x30
    2b9c:      	ldr	q21, [x6, x21]
    2ba0:      	eor.16b	v6, v6, v7
    2ba4:      	eor.16b	v7, v16, v17
    2ba8:      	orr.16b	v6, v6, v7
    2bac:      	eor.16b	v7, v18, v19
    2bb0:      	orr.16b	v6, v6, v7
    2bb4:      	eor.16b	v7, v20, v21
    2bb8:      	orr.16b	v6, v6, v7
    2bbc:      	mov.d	x11, v6[0]
    2bc0:      	mov.d	x6, v6[1]
    2bc4:      	orr	x6, x11, x6
    2bc8:      	cbnz	x6, 0x2c2c <_mech_compact_numeric_41845_vector+0xb2c>
    2bcc:      	add	x21, x21, #0x40
    2bd0:      	sub	x11, x12, #0x40
    2bd4:      	cmp	x21, x11
    2bd8:      	b.ls	0x2b68 <_mech_compact_numeric_41845_vector+0xa68>
    2bdc:      	sub	x1, x12, x21
    2be0:      	cmp	x1, #0x10
    2be4:      	b.lo	0x2c2c <_mech_compact_numeric_41845_vector+0xb2c>
    2be8:      	ldr	q16, [x25, x21]
    2bec:      	ldr	q17, [x26, x21]
    2bf0:      	eor.16b	v16, v16, v17
    2bf4:      	mov.d	x1, v16[0]
    2bf8:      	mov.d	x11, v16[1]
    2bfc:      	orr	x6, x1, x11
    2c00:      	cbnz	x6, 0x2c18 <_mech_compact_numeric_41845_vector+0xb18>
    2c04:      	add	x21, x21, #0x10
    2c08:      	sub	x1, x12, #0x10
    2c0c:      	cmp	x21, x1
    2c10:      	b.ls	0x2be8 <_mech_compact_numeric_41845_vector+0xae8>
    2c14:      	b	0x2c2c <_mech_compact_numeric_41845_vector+0xb2c>
    2c18:      	cmp	x1, xzr
    2c1c:      	csel	x11, x1, x11, ne
    2c20:      	add	x25, x21, #0x8
    2c24:      	csel	x21, x21, x25, ne
    2c28:      	b	0x2cc4 <_mech_compact_numeric_41845_vector+0xbc4>
    2c2c:      	add	x1, x21, #0x8
    2c30:      	cmp	x1, x12
    2c34:      	b.ls	0x2c98 <_mech_compact_numeric_41845_vector+0xb98>
    2c38:      	mov	x6, x3
    2c3c:      	mov	x25, x12
    2c40:      	cmp	x21, x12
    2c44:      	b.hs	0x2c84 <_mech_compact_numeric_41845_vector+0xb84>
    2c48:      	add	x1, x3, x21
    2c4c:      	cmp	x1, x5
    2c50:      	b.lo	0x2c5c <_mech_compact_numeric_41845_vector+0xb5c>
    2c54:      	mov	x11, x15
    2c58:      	b	0x2c60 <_mech_compact_numeric_41845_vector+0xb60>
    2c5c:      	ldrb	w11, [x4, x1]
    2c60:      	sub	x1, x24, #0x1
    2c64:      	add	x1, x1, x21
    2c68:      	cmp	x1, x5
    2c6c:      	b.lo	0x2c78 <_mech_compact_numeric_41845_vector+0xb78>
    2c70:      	mov	x1, x15
    2c74:      	b	0x2c7c <_mech_compact_numeric_41845_vector+0xb7c>
    2c78:      	ldrb	w1, [x4, x1]
    2c7c:      	cmp	x11, x1
    2c80:      	b.eq	0x2c90 <_mech_compact_numeric_41845_vector+0xb90>
    2c84:      	mov	x3, x6
    2c88:      	mov	x12, x25
    2c8c:      	b	0x2cd4 <_mech_compact_numeric_41845_vector+0xbd4>
    2c90:      	add	x21, x21, #0x1
    2c94:      	b	0x2c40 <_mech_compact_numeric_41845_vector+0xb40>
    2c98:      	add	x1, x4, x3
    2c9c:      	ldr	x11, [x1, x21]
    2ca0:      	mov	x1, x21
    2ca4:      	sub	x6, x24, #0x1
    2ca8:      	add	x6, x4, x6
    2cac:      	ldr	x1, [x6, x1]
    2cb0:      	eor	x11, x1, x11
    2cb4:      	cmp	x11, #0x0
    2cb8:      	b.ne	0x2cc4 <_mech_compact_numeric_41845_vector+0xbc4>
    2cbc:      	add	x21, x21, #0x8
    2cc0:      	b	0x2c2c <_mech_compact_numeric_41845_vector+0xb2c>
    2cc4:      	rbit	x1, x11
    2cc8:      	clz	x1, x1
    2ccc:      	lsr	x1, x1, #3
    2cd0:      	add	x21, x21, x1
    2cd4:      	cmp	x21, #0x0
    2cd8:      	b.ne	0x2ce4 <_mech_compact_numeric_41845_vector+0xbe4>
    2cdc:      	mov	x21, #0x7ff             ; =2047
    2ce0:      	b	0x2d40 <_mech_compact_numeric_41845_vector+0xc40>
    2ce4:      	add	x1, x3, #0x1
    2ce8:      	cmp	x1, x3
    2cec:      	b.lo	0x37ec <_mech_compact_numeric_41845_vector+0x16ec>
    2cf0:      	cmp	x21, x10
    2cf4:      	b.hs	0x37f8 <_mech_compact_numeric_41845_vector+0x16f8>
    2cf8:      	ldrh	w25, [x9, x21, lsl #1]
    2cfc:      	mov	x26, #0x3e              ; =62
    2d00:      	add	x6, x3, #0x1
    2d04:      	sub	x11, x6, x24
    2d08:      	sub	x6, x11, #0x1
    2d0c:      	orr	x6, x6, #0x3
    2d10:      	clz	x1, x6
    2d14:      	sub	x6, x26, x1
    2d18:      	cmp	x25, x6
    2d1c:      	b.lo	0x2d2c <_mech_compact_numeric_41845_vector+0xc2c>
    2d20:      	sub	x1, x1, #0x3e
    2d24:      	add	x1, x25, x1
    2d28:      	b	0x2d30 <_mech_compact_numeric_41845_vector+0xc30>
    2d2c:      	mov	x1, x15
    2d30:      	mov	x6, #0x7ff              ; =2047
    2d34:      	sub	x6, x6, x11
    2d38:      	orr	x6, x6, x21, lsl #11
    2d3c:      	orr	x21, x6, x1, lsl #32
    2d40:      	cmp	x19, #0x0
    2d44:      	ccmp	x19, x24, #0x4, ne
    2d48:      	b.eq	0x3204 <_mech_compact_numeric_41845_vector+0x1104>
    2d4c:      	sub	x1, x19, #0x1
    2d50:      	cmp	x1, x23
    2d54:      	cset	x1, ls
    2d58:      	and	w1, w22, w1
    2d5c:      	uxtb	w1, w1
    2d60:      	cbnz	x1, 0x2ee4 <_mech_compact_numeric_41845_vector+0xde4>
    2d64:      	sub	x1, x19, #0x1
    2d68:      	cmp	x19, x1
    2d6c:      	b.lo	0x380c <_mech_compact_numeric_41845_vector+0x170c>
    2d70:      	sub	x1, x19, #0x1
    2d74:      	cmp	x1, x5
    2d78:      	b.hs	0x3818 <_mech_compact_numeric_41845_vector+0x1718>
    2d7c:      	sub	x1, x19, #0x1
    2d80:      	ldrb	w22, [x4, x1]
    2d84:      	add	x1, x19, #0x1
    2d88:      	cmp	x1, x19
    2d8c:      	b.lo	0x382c <_mech_compact_numeric_41845_vector+0x172c>
    2d90:      	cmp	x19, x5
    2d94:      	b.hs	0x3838 <_mech_compact_numeric_41845_vector+0x1738>
    2d98:      	ldrb	w23, [x4, x19]
    2d9c:      	add	x1, x19, #0x1
    2da0:      	sub	x6, x19, #0x1
    2da4:      	cmp	x1, x6
    2da8:      	b.lo	0x384c <_mech_compact_numeric_41845_vector+0x174c>
    2dac:      	add	x11, x19, #0x2
    2db0:      	add	x6, x19, #0x1
    2db4:      	cmp	x11, x6
    2db8:      	b.lo	0x3858 <_mech_compact_numeric_41845_vector+0x1758>
    2dbc:      	add	x11, x19, #0x1
    2dc0:      	cmp	x11, x5
    2dc4:      	b.hs	0x3864 <_mech_compact_numeric_41845_vector+0x1764>
    2dc8:      	add	x1, x19, #0x1
    2dcc:      	ldrb	w24, [x4, x1]
    2dd0:      	add	x1, x19, #0x2
    2dd4:      	sub	x6, x19, #0x1
    2dd8:      	cmp	x1, x6
    2ddc:      	b.lo	0x3878 <_mech_compact_numeric_41845_vector+0x1778>
    2de0:      	add	x11, x19, #0x3
    2de4:      	add	x1, x19, #0x2
    2de8:      	cmp	x11, x1
    2dec:      	b.lo	0x3884 <_mech_compact_numeric_41845_vector+0x1784>
    2df0:      	add	x1, x19, #0x2
    2df4:      	cmp	x1, x5
    2df8:      	b.hs	0x3890 <_mech_compact_numeric_41845_vector+0x1790>
    2dfc:      	add	x1, x19, #0x2
    2e00:      	ldrb	w25, [x4, x1]
    2e04:      	sub	x1, x19, #0x1
    2e08:      	cmp	x11, x1
    2e0c:      	b.lo	0x38a4 <_mech_compact_numeric_41845_vector+0x17a4>
    2e10:      	add	x1, x19, #0x4
    2e14:      	cmp	x1, x11
    2e18:      	b.lo	0x38b0 <_mech_compact_numeric_41845_vector+0x17b0>
    2e1c:      	cmp	x11, x5
    2e20:      	b.hs	0x38bc <_mech_compact_numeric_41845_vector+0x17bc>
    2e24:      	ldrb	w26, [x4, x11]
    2e28:      	add	x1, x19, #0x4
    2e2c:      	sub	x6, x19, #0x1
    2e30:      	cmp	x1, x6
    2e34:      	b.lo	0x38d0 <_mech_compact_numeric_41845_vector+0x17d0>
    2e38:      	add	x1, x19, #0x5
    2e3c:      	add	x6, x19, #0x4
    2e40:      	cmp	x1, x6
    2e44:      	b.lo	0x38dc <_mech_compact_numeric_41845_vector+0x17dc>
    2e48:      	add	x1, x19, #0x4
    2e4c:      	cmp	x1, x5
    2e50:      	b.hs	0x38e8 <_mech_compact_numeric_41845_vector+0x17e8>
    2e54:      	add	x6, x19, #0x4
    2e58:      	ldrb	w27, [x4, x6]
    2e5c:      	add	x11, x19, #0x5
    2e60:      	sub	x1, x19, #0x1
    2e64:      	cmp	x11, x1
    2e68:      	b.lo	0x38fc <_mech_compact_numeric_41845_vector+0x17fc>
    2e6c:      	add	x1, x19, #0x6
    2e70:      	add	x6, x19, #0x5
    2e74:      	cmp	x1, x6
    2e78:      	b.lo	0x3908 <_mech_compact_numeric_41845_vector+0x1808>
    2e7c:      	add	x1, x19, #0x5
    2e80:      	cmp	x1, x5
    2e84:      	b.hs	0x3914 <_mech_compact_numeric_41845_vector+0x1814>
    2e88:      	add	x1, x19, #0x5
    2e8c:      	ldrb	w11, [x4, x1]
    2e90:      	add	x1, x19, #0x6
    2e94:      	sub	x6, x19, #0x1
    2e98:      	cmp	x1, x6
    2e9c:      	b.lo	0x3928 <_mech_compact_numeric_41845_vector+0x1828>
    2ea0:      	add	x1, x19, #0x7
    2ea4:      	add	x6, x19, #0x6
    2ea8:      	cmp	x1, x6
    2eac:      	b.lo	0x3934 <_mech_compact_numeric_41845_vector+0x1834>
    2eb0:      	add	x1, x19, #0x6
    2eb4:      	cmp	x1, x5
    2eb8:      	b.hs	0x3940 <_mech_compact_numeric_41845_vector+0x1840>
    2ebc:      	add	x1, x19, #0x6
    2ec0:      	ldrb	w1, [x4, x1]
    2ec4:      	orr	x22, x22, x23, lsl #8
    2ec8:      	orr	x6, x24, x25, lsl #8
    2ecc:      	orr	x22, x22, x6, lsl #16
    2ed0:      	orr	x23, x26, x27, lsl #8
    2ed4:      	orr	x1, x11, x1, lsl #8
    2ed8:      	orr	x1, x23, x1, lsl #16
    2edc:      	orr	x11, x22, x1, lsl #32
    2ee0:      	b	0x2eec <_mech_compact_numeric_41845_vector+0xdec>
    2ee4:      	sub	x1, x19, #0x1
    2ee8:      	ldr	x11, [x4, x1]
    2eec:      	eor	x1, x11, x20
    2ef0:      	and	x6, x1, #0xffffff
    2ef4:      	cmp	x6, #0x0
    2ef8:      	b.eq	0x2f04 <_mech_compact_numeric_41845_vector+0xe04>
    2efc:      	mov	x22, x15
    2f00:      	b	0x3194 <_mech_compact_numeric_41845_vector+0x1094>
    2f04:      	rbit	x1, x1
    2f08:      	clz	x1, x1
    2f0c:      	lsr	x22, x1, #3
    2f10:      	cmp	x22, #0x8
    2f14:      	b.ls	0x2f1c <_mech_compact_numeric_41845_vector+0xe1c>
    2f18:      	mov	x22, #0x8               ; =8
    2f1c:      	cmp	x22, #0x8
    2f20:      	ccmp	x22, x12, #0x2, eq
    2f24:      	b.hs	0x3194 <_mech_compact_numeric_41845_vector+0x1094>
    2f28:      	add	x1, x3, x12
    2f2c:      	cmp	x1, x3
    2f30:      	b.lo	0x3954 <_mech_compact_numeric_41845_vector+0x1854>
    2f34:      	sub	x11, x19, #0x1
    2f38:      	cmp	x1, x5
    2f3c:      	ccmp	x11, x3, #0x2, ls
    2f40:      	b.hs	0x3960 <_mech_compact_numeric_41845_vector+0x1860>
    2f44:      	mov	x1, #0x8                ; =8
    2f48:      	mov	x11, #-0x9              ; =-9
    2f4c:      	cmp	x22, x12
    2f50:      	ccmp	x12, x1, #0x0, ls
    2f54:      	ccmp	x12, x11, #0x2, hs
    2f58:      	b.ls	0x2fe0 <_mech_compact_numeric_41845_vector+0xee0>
    2f5c:      	add	x1, x22, #0x8
    2f60:      	cmp	x1, x22
    2f64:      	b.lo	0x3970 <_mech_compact_numeric_41845_vector+0x1870>
    2f68:      	cmp	x1, x12
    2f6c:      	b.ls	0x2f78 <_mech_compact_numeric_41845_vector+0xe78>
    2f70:      	mov	x23, x3
    2f74:      	b	0x30ec <_mech_compact_numeric_41845_vector+0xfec>
    2f78:      	add	x1, x3, x22
    2f7c:      	sub	x11, x5, #0x7
    2f80:      	cmp	x5, #0x6
    2f84:      	csel	x23, x11, x15, hi
    2f88:      	cmp	x1, x23
    2f8c:      	b.lo	0x2f98 <_mech_compact_numeric_41845_vector+0xe98>
    2f90:      	mov	x11, x15
    2f94:      	b	0x2f9c <_mech_compact_numeric_41845_vector+0xe9c>
    2f98:      	ldr	x11, [x4, x1]
    2f9c:      	sub	x1, x19, #0x1
    2fa0:      	add	x1, x1, x22
    2fa4:      	cmp	x1, x23
    2fa8:      	b.lo	0x2fb4 <_mech_compact_numeric_41845_vector+0xeb4>
    2fac:      	mov	x1, x15
    2fb0:      	b	0x2fb8 <_mech_compact_numeric_41845_vector+0xeb8>
    2fb4:      	ldr	x1, [x4, x1]
    2fb8:      	eor	x1, x1, x11
    2fbc:      	cmp	x1, #0x0
    2fc0:      	b.eq	0x2fd8 <_mech_compact_numeric_41845_vector+0xed8>
    2fc4:      	rbit	x1, x1
    2fc8:      	clz	x1, x1
    2fcc:      	lsr	x1, x1, #3
    2fd0:      	add	x22, x22, x1
    2fd4:      	b	0x3194 <_mech_compact_numeric_41845_vector+0x1094>
    2fd8:      	add	x22, x22, #0x8
    2fdc:      	b	0x2f5c <_mech_compact_numeric_41845_vector+0xe5c>
    2fe0:      	sub	x1, x12, x22
    2fe4:      	cmp	x1, #0x8
    2fe8:      	b.lo	0x30dc <_mech_compact_numeric_41845_vector+0xfdc>
    2fec:      	sub	x1, x19, #0x1
    2ff0:      	add	x23, x4, x1
    2ff4:      	ldr	x1, [x23, x22]
    2ff8:      	add	x24, x4, x3
    2ffc:      	ldr	x6, [x24, x22]
    3000:      	eor	x11, x1, x6
    3004:      	cbnz	x11, 0x3184 <_mech_compact_numeric_41845_vector+0x1084>
    3008:      	add	x22, x22, #0x8
    300c:      	sub	x1, x12, x22
    3010:      	cmp	x1, #0x40
    3014:      	b.lo	0x308c <_mech_compact_numeric_41845_vector+0xf8c>
    3018:      	ldr	q0, [x23, x22]
    301c:      	ldr	q1, [x24, x22]
    3020:      	add	x1, x23, #0x10
    3024:      	ldr	q2, [x1, x22]
    3028:      	add	x1, x24, #0x10
    302c:      	ldr	q3, [x1, x22]
    3030:      	add	x1, x23, #0x20
    3034:      	ldr	q4, [x1, x22]
    3038:      	add	x1, x24, #0x20
    303c:      	ldr	q5, [x1, x22]
    3040:      	add	x1, x23, #0x30
    3044:      	ldr	q6, [x1, x22]
    3048:      	add	x1, x24, #0x30
    304c:      	ldr	q7, [x1, x22]
    3050:      	eor.16b	v0, v0, v1
    3054:      	eor.16b	v1, v2, v3
    3058:      	orr.16b	v0, v0, v1
    305c:      	eor.16b	v1, v4, v5
    3060:      	orr.16b	v0, v0, v1
    3064:      	eor.16b	v1, v6, v7
    3068:      	orr.16b	v0, v0, v1
    306c:      	mov.d	x1, v0[0]
    3070:      	mov.d	x6, v0[1]
    3074:      	orr	x1, x1, x6
    3078:      	cbnz	x1, 0x30dc <_mech_compact_numeric_41845_vector+0xfdc>
    307c:      	add	x22, x22, #0x40
    3080:      	sub	x1, x12, #0x40
    3084:      	cmp	x22, x1
    3088:      	b.ls	0x3018 <_mech_compact_numeric_41845_vector+0xf18>
    308c:      	sub	x6, x12, x22
    3090:      	cmp	x6, #0x10
    3094:      	b.lo	0x30dc <_mech_compact_numeric_41845_vector+0xfdc>
    3098:      	ldr	q16, [x23, x22]
    309c:      	ldr	q17, [x24, x22]
    30a0:      	eor.16b	v16, v16, v17
    30a4:      	mov.d	x1, v16[0]
    30a8:      	mov.d	x11, v16[1]
    30ac:      	orr	x6, x1, x11
    30b0:      	cbnz	x6, 0x30c8 <_mech_compact_numeric_41845_vector+0xfc8>
    30b4:      	add	x22, x22, #0x10
    30b8:      	sub	x11, x12, #0x10
    30bc:      	cmp	x22, x11
    30c0:      	b.ls	0x3098 <_mech_compact_numeric_41845_vector+0xf98>
    30c4:      	b	0x30dc <_mech_compact_numeric_41845_vector+0xfdc>
    30c8:      	cmp	x1, xzr
    30cc:      	csel	x11, x1, x11, ne
    30d0:      	add	x12, x22, #0x8
    30d4:      	csel	x22, x22, x12, ne
    30d8:      	b	0x3184 <_mech_compact_numeric_41845_vector+0x1084>
    30dc:      	add	x1, x22, #0x8
    30e0:      	cmp	x1, x12
    30e4:      	b.ls	0x3158 <_mech_compact_numeric_41845_vector+0x1058>
    30e8:      	mov	x23, x3
    30ec:      	cmp	x22, x12
    30f0:      	b.hs	0x3148 <_mech_compact_numeric_41845_vector+0x1048>
    30f4:      	add	x1, x3, x22
    30f8:      	cmp	x1, x5
    30fc:      	b.lo	0x3108 <_mech_compact_numeric_41845_vector+0x1008>
    3100:      	mov	x11, x15
    3104:      	b	0x3118 <_mech_compact_numeric_41845_vector+0x1018>
    3108:      	add	x6, x1, #0x1
    310c:      	cmp	x6, x1
    3110:      	b.lo	0x397c <_mech_compact_numeric_41845_vector+0x187c>
    3114:      	ldrb	w11, [x4, x1]
    3118:      	sub	x6, x19, #0x1
    311c:      	add	x1, x6, x22
    3120:      	cmp	x1, x5
    3124:      	b.lo	0x3130 <_mech_compact_numeric_41845_vector+0x1030>
    3128:      	mov	x1, x15
    312c:      	b	0x3140 <_mech_compact_numeric_41845_vector+0x1040>
    3130:      	add	x6, x22, x19
    3134:      	cmp	x6, x1
    3138:      	b.lo	0x3988 <_mech_compact_numeric_41845_vector+0x1888>
    313c:      	ldrb	w1, [x4, x1]
    3140:      	cmp	x11, x1
    3144:      	b.eq	0x3150 <_mech_compact_numeric_41845_vector+0x1050>
    3148:      	mov	x3, x23
    314c:      	b	0x3194 <_mech_compact_numeric_41845_vector+0x1094>
    3150:      	add	x22, x22, #0x1
    3154:      	b	0x30ec <_mech_compact_numeric_41845_vector+0xfec>
    3158:      	add	x1, x4, x3
    315c:      	ldr	x11, [x1, x22]
    3160:      	mov	x1, x22
    3164:      	sub	x6, x19, #0x1
    3168:      	add	x6, x4, x6
    316c:      	ldr	x1, [x6, x1]
    3170:      	eor	x11, x1, x11
    3174:      	cmp	x11, #0x0
    3178:      	b.ne	0x3184 <_mech_compact_numeric_41845_vector+0x1084>
    317c:      	add	x22, x22, #0x8
    3180:      	b	0x30dc <_mech_compact_numeric_41845_vector+0xfdc>
    3184:      	rbit	x1, x11
    3188:      	clz	x1, x1
    318c:      	lsr	x1, x1, #3
    3190:      	add	x22, x22, x1
    3194:      	cmp	x22, #0x0
    3198:      	b.ne	0x31a4 <_mech_compact_numeric_41845_vector+0x10a4>
    319c:      	mov	x0, #0x7ff              ; =2047
    31a0:      	b	0x31f8 <_mech_compact_numeric_41845_vector+0x10f8>
    31a4:      	add	x1, x3, #0x1
    31a8:      	cmp	x1, x3
    31ac:      	b.lo	0x3994 <_mech_compact_numeric_41845_vector+0x1894>
    31b0:      	cmp	x22, x10
    31b4:      	b.hs	0x39a0 <_mech_compact_numeric_41845_vector+0x18a0>
    31b8:      	ldrh	w0, [x9, x22, lsl #1]
    31bc:      	mov	x1, #0x3e               ; =62
    31c0:      	add	x6, x3, #0x1
    31c4:      	sub	x11, x6, x19
    31c8:      	sub	x6, x11, #0x1
    31cc:      	orr	x6, x6, #0x3
    31d0:      	clz	x12, x6
    31d4:      	sub	x6, x1, x12
    31d8:      	cmp	x0, x6
    31dc:      	b.lo	0x31e8 <_mech_compact_numeric_41845_vector+0x10e8>
    31e0:      	sub	x12, x12, #0x3e
    31e4:      	add	x15, x0, x12
    31e8:      	mov	x0, #0x7ff              ; =2047
    31ec:      	sub	x0, x0, x11
    31f0:      	orr	x0, x0, x22, lsl #11
    31f4:      	orr	x0, x0, x15, lsl #32
    31f8:      	cmp	x21, x0
    31fc:      	b.hs	0x3204 <_mech_compact_numeric_41845_vector+0x1104>
    3200:      	mov	x21, x0
    3204:      	add	w0, w3, #0x1
    3208:      	strh	w0, [x8, x14, lsl #1]
    320c:      	add	w0, w3, #0x1
    3210:      	and	x1, x13, #0xffffffffff
    3214:      	mov	x11, #0x7c15            ; =31765
    3218:      	movk	x11, #0x7f4a, lsl #16
    321c:      	movk	x11, #0x79b9, lsl #32
    3220:      	movk	x11, #0x9e37, lsl #48
    3224:      	mul	x1, x1, x11
    3228:      	lsr	x1, x1, #52
    322c:      	add	x1, x1, #0x1, lsl #12   ; =0x1000
    3230:      	strh	w0, [x8, x1, lsl #1]
    3234:      	lsr	x0, x21, #32
    3238:      	cmp	x0, #0x0
    323c:      	b.ne	0x3258 <_mech_compact_numeric_41845_vector+0x1158>
    3240:      	and	x0, x20, #0xff
    3244:      	add	x0, x0, x0
    3248:      	add	x0, x0, #0x4, lsl #12   ; =0x4000
    324c:      	ldrh	w1, [x8, x0]
    3250:      	add	w6, w1, #0x1
    3254:      	strh	w6, [x8, x0]
    3258:      	lsr	x0, x21, #32
    325c:      	mov	x1, #0x0                ; =0
    3260:      	cmp	x0, #0x0
    3264:      	cset	x0, eq
    3268:      	ldur	x6, [sp, #0x60]
    326c:      	and	w11, w6, w0
    3270:      	mov	x0, #0x1                ; =1
    3274:      	tbnz	w11, #0x0, 0x32a8 <_mech_compact_numeric_41845_vector+0x11a8>
    3278:      	str	x21, [x2, #0x28]
    327c:      	str	x3, [x2, #0x30]
    3280:      	mov	x0, x1
    3284:      	add	sp, sp, #0x80
    3288:      	ldp	x19, x20, [sp], #0x10
    328c:      	ldp	x21, x22, [sp], #0x10
    3290:      	ldp	x23, x24, [sp], #0x10
    3294:      	ldp	x25, x26, [sp], #0x10
    3298:      	ldp	x27, x28, [sp], #0x10
    329c:      	ldp	x29, x30, [sp], #0x10
    32a0:      	autibsp
    32a4:      	ret
    32a8:      	add	x1, x3, #0x1
    32ac:      	cmp	x1, x3
    32b0:      	b.lo	0x39b4 <_mech_compact_numeric_41845_vector+0x18b4>
    32b4:      	add	x3, x3, #0x1
    32b8:      	b	0x216c <_mech_compact_numeric_41845_vector+0x6c>
    32bc:      	mov	x12, #0xa37f            ; =41855
    32c0:      	str	x12, [x2]
    32c4:      	mov	x0, #0x1                ; =1
    32c8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    32cc:      	mov	x1, #0xa744             ; =42820
    32d0:      	str	x1, [x2]
    32d4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    32d8:      	mov	x0, #0xa745             ; =42821
    32dc:      	str	x0, [x2]
    32e0:      	mov	w0, #0x9301             ; =37633
    32e4:      	movk	w0, #0x1, lsl #16
    32e8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    32ec:      	mov	x7, #0xa748             ; =42824
    32f0:      	str	x7, [x2]
    32f4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    32f8:      	mov	x13, #0xa749            ; =42825
    32fc:      	str	x13, [x2]
    3300:      	mov	w0, #0x9301             ; =37633
    3304:      	movk	w0, #0x1, lsl #16
    3308:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    330c:      	mov	x1, #0xa74c             ; =42828
    3310:      	str	x1, [x2]
    3314:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3318:      	mov	x1, #0xa74d             ; =42829
    331c:      	str	x1, [x2]
    3320:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3324:      	mov	x0, #0xa74e             ; =42830
    3328:      	str	x0, [x2]
    332c:      	mov	w0, #0x9301             ; =37633
    3330:      	movk	w0, #0x1, lsl #16
    3334:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3338:      	mov	x1, #0xa72a             ; =42794
    333c:      	str	x1, [x2]
    3340:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3344:      	mov	x0, #0xa72b             ; =42795
    3348:      	str	x0, [x2]
    334c:      	mov	w0, #0x9301             ; =37633
    3350:      	movk	w0, #0x1, lsl #16
    3354:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3358:      	mov	x1, #0xa72e             ; =42798
    335c:      	str	x1, [x2]
    3360:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3364:      	mov	x4, #0xa72f             ; =42799
    3368:      	str	x4, [x2]
    336c:      	mov	w0, #0x9301             ; =37633
    3370:      	movk	w0, #0x1, lsl #16
    3374:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3378:      	mov	x12, #0xa733            ; =42803
    337c:      	str	x12, [x2]
    3380:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3384:      	mov	x1, #0xa734             ; =42804
    3388:      	str	x1, [x2]
    338c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3390:      	mov	x0, #0xa735             ; =42805
    3394:      	str	x0, [x2]
    3398:      	mov	w0, #0x9301             ; =37633
    339c:      	movk	w0, #0x1, lsl #16
    33a0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33a4:      	mov	x1, #0xa737             ; =42807
    33a8:      	str	x1, [x2]
    33ac:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33b0:      	mov	x1, #0xa738             ; =42808
    33b4:      	str	x1, [x2]
    33b8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33bc:      	mov	x0, #0xa739             ; =42809
    33c0:      	str	x0, [x2]
    33c4:      	mov	w0, #0x9301             ; =37633
    33c8:      	movk	w0, #0x1, lsl #16
    33cc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33d0:      	mov	x1, #0xa7c4             ; =42948
    33d4:      	str	x1, [x2]
    33d8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33dc:      	mov	x0, #0xa7c5             ; =42949
    33e0:      	str	x0, [x2]
    33e4:      	mov	w0, #0x9301             ; =37633
    33e8:      	movk	w0, #0x1, lsl #16
    33ec:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33f0:      	mov	x1, #0xa7c8             ; =42952
    33f4:      	str	x1, [x2]
    33f8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    33fc:      	mov	x0, #0xa7c9             ; =42953
    3400:      	str	x0, [x2]
    3404:      	mov	w0, #0x9301             ; =37633
    3408:      	movk	w0, #0x1, lsl #16
    340c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3410:      	mov	x5, #0xa7cd             ; =42957
    3414:      	str	x5, [x2]
    3418:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    341c:      	mov	x10, #0xa7ce            ; =42958
    3420:      	str	x10, [x2]
    3424:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3428:      	mov	x0, #0xa7cf             ; =42959
    342c:      	str	x0, [x2]
    3430:      	mov	w0, #0x9301             ; =37633
    3434:      	movk	w0, #0x1, lsl #16
    3438:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    343c:      	mov	x1, #0xa7d1             ; =42961
    3440:      	str	x1, [x2]
    3444:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3448:      	mov	x1, #0xa7d2             ; =42962
    344c:      	str	x1, [x2]
    3450:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3454:      	mov	x0, #0xa7d3             ; =42963
    3458:      	str	x0, [x2]
    345c:      	mov	w0, #0x9301             ; =37633
    3460:      	movk	w0, #0x1, lsl #16
    3464:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3468:      	mov	x1, #0xa7de             ; =42974
    346c:      	str	x1, [x2]
    3470:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3474:      	mov	x0, #0xa7df             ; =42975
    3478:      	str	x0, [x2]
    347c:      	mov	w0, #0x9301             ; =37633
    3480:      	movk	w0, #0x1, lsl #16
    3484:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3488:      	mov	x1, #0xa7e2             ; =42978
    348c:      	str	x1, [x2]
    3490:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3494:      	mov	x5, #0xa7e3             ; =42979
    3498:      	str	x5, [x2]
    349c:      	mov	w0, #0x9301             ; =37633
    34a0:      	movk	w0, #0x1, lsl #16
    34a4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34a8:      	mov	x12, #0xa7e6            ; =42982
    34ac:      	str	x12, [x2]
    34b0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34b4:      	mov	x1, #0xa7e7             ; =42983
    34b8:      	str	x1, [x2]
    34bc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34c0:      	mov	x0, #0xa7e8             ; =42984
    34c4:      	str	x0, [x2]
    34c8:      	mov	w0, #0x9301             ; =37633
    34cc:      	movk	w0, #0x1, lsl #16
    34d0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34d4:      	mov	x3, #0xa808             ; =43016
    34d8:      	str	x3, [x2]
    34dc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34e0:      	mov	x14, #0xa80f            ; =43023
    34e4:      	str	x14, [x2]
    34e8:      	mov	x0, #0x9                ; =9
    34ec:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34f0:      	mov	x1, #0xa81d             ; =43037
    34f4:      	str	x1, [x2]
    34f8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    34fc:      	mov	x3, #0xa83f             ; =43071
    3500:      	str	x3, [x2]
    3504:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3508:      	mov	x1, #0xa84d             ; =43085
    350c:      	str	x1, [x2]
    3510:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3514:      	mov	x1, #0xa90b             ; =43275
    3518:      	str	x1, [x2]
    351c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3520:      	mov	x5, #0xa915             ; =43285
    3524:      	str	x5, [x2]
    3528:      	mov	w0, #0x9301             ; =37633
    352c:      	movk	w0, #0x1, lsl #16
    3530:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3534:      	mov	x1, #0xa39d             ; =41885
    3538:      	str	x1, [x2]
    353c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3540:      	mov	x3, #0xa39e             ; =41886
    3544:      	str	x3, [x2]
    3548:      	mov	w0, #0x9301             ; =37633
    354c:      	movk	w0, #0x1, lsl #16
    3550:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3554:      	mov	x10, #0xa3a1            ; =41889
    3558:      	str	x10, [x2]
    355c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3560:      	mov	x0, #0xa3a2             ; =41890
    3564:      	str	x0, [x2]
    3568:      	mov	w0, #0x9301             ; =37633
    356c:      	movk	w0, #0x1, lsl #16
    3570:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3574:      	mov	x1, #0xa3a6             ; =41894
    3578:      	str	x1, [x2]
    357c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3580:      	mov	x1, #0xa3a7             ; =41895
    3584:      	str	x1, [x2]
    3588:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    358c:      	mov	x0, #0xa3a8             ; =41896
    3590:      	str	x0, [x2]
    3594:      	mov	w0, #0x9301             ; =37633
    3598:      	movk	w0, #0x1, lsl #16
    359c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35a0:      	mov	x1, #0xa3aa             ; =41898
    35a4:      	str	x1, [x2]
    35a8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35ac:      	mov	x1, #0xa3ab             ; =41899
    35b0:      	str	x1, [x2]
    35b4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35b8:      	mov	x0, #0xa3ac             ; =41900
    35bc:      	str	x0, [x2]
    35c0:      	mov	w0, #0x9301             ; =37633
    35c4:      	movk	w0, #0x1, lsl #16
    35c8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35cc:      	mov	x1, #0xa3b0             ; =41904
    35d0:      	str	x1, [x2]
    35d4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35d8:      	mov	x3, #0xa3b1             ; =41905
    35dc:      	str	x3, [x2]
    35e0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35e4:      	mov	x8, #0xa3b2             ; =41906
    35e8:      	str	x8, [x2]
    35ec:      	mov	w0, #0x9301             ; =37633
    35f0:      	movk	w0, #0x1, lsl #16
    35f4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    35f8:      	mov	x14, #0xa3b4            ; =41908
    35fc:      	str	x14, [x2]
    3600:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3604:      	mov	x1, #0xa3b5             ; =41909
    3608:      	str	x1, [x2]
    360c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3610:      	mov	x0, #0xa3b6             ; =41910
    3614:      	str	x0, [x2]
    3618:      	mov	w0, #0x9301             ; =37633
    361c:      	movk	w0, #0x1, lsl #16
    3620:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3624:      	mov	x1, #0xa3ba             ; =41914
    3628:      	str	x1, [x2]
    362c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3630:      	mov	x1, #0xa3bb             ; =41915
    3634:      	str	x1, [x2]
    3638:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    363c:      	mov	x0, #0xa3bc             ; =41916
    3640:      	str	x0, [x2]
    3644:      	mov	w0, #0x9301             ; =37633
    3648:      	movk	w0, #0x1, lsl #16
    364c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3650:      	mov	x1, #0xa3be             ; =41918
    3654:      	str	x1, [x2]
    3658:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    365c:      	mov	x1, #0xa3bf             ; =41919
    3660:      	str	x1, [x2]
    3664:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3668:      	mov	x0, #0xa3c0             ; =41920
    366c:      	str	x0, [x2]
    3670:      	mov	w0, #0x9301             ; =37633
    3674:      	movk	w0, #0x1, lsl #16
    3678:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    367c:      	mov	x1, #0xa3e5             ; =41957
    3680:      	str	x1, [x2]
    3684:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3688:      	mov	x0, #0xa3e6             ; =41958
    368c:      	str	x0, [x2]
    3690:      	mov	w0, #0x9301             ; =37633
    3694:      	movk	w0, #0x1, lsl #16
    3698:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    369c:      	mov	x1, #0xa3e9             ; =41961
    36a0:      	str	x1, [x2]
    36a4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36a8:      	mov	x1, #0xa3ea             ; =41962
    36ac:      	str	x1, [x2]
    36b0:      	mov	w0, #0x9301             ; =37633
    36b4:      	movk	w0, #0x1, lsl #16
    36b8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36bc:      	mov	x9, #0xa3ee             ; =41966
    36c0:      	str	x9, [x2]
    36c4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36c8:      	mov	x14, #0xa3ef            ; =41967
    36cc:      	str	x14, [x2]
    36d0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36d4:      	mov	x0, #0xa3f0             ; =41968
    36d8:      	str	x0, [x2]
    36dc:      	mov	w0, #0x9301             ; =37633
    36e0:      	movk	w0, #0x1, lsl #16
    36e4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36e8:      	mov	x1, #0xa3f2             ; =41970
    36ec:      	str	x1, [x2]
    36f0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    36f4:      	mov	x1, #0xa3f3             ; =41971
    36f8:      	str	x1, [x2]
    36fc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3700:      	mov	x0, #0xa3f4             ; =41972
    3704:      	str	x0, [x2]
    3708:      	mov	w0, #0x9301             ; =37633
    370c:      	movk	w0, #0x1, lsl #16
    3710:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3714:      	mov	x1, #0xa3f8             ; =41976
    3718:      	str	x1, [x2]
    371c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3720:      	mov	x1, #0xa3f9             ; =41977
    3724:      	str	x1, [x2]
    3728:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    372c:      	mov	x0, #0xa3fa             ; =41978
    3730:      	str	x0, [x2]
    3734:      	mov	w0, #0x9301             ; =37633
    3738:      	movk	w0, #0x1, lsl #16
    373c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3740:      	mov	x1, #0xa3fc             ; =41980
    3744:      	str	x1, [x2]
    3748:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    374c:      	mov	x4, #0xa3fd             ; =41981
    3750:      	str	x4, [x2]
    3754:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3758:      	mov	x10, #0xa3fe            ; =41982
    375c:      	str	x10, [x2]
    3760:      	mov	w0, #0x9301             ; =37633
    3764:      	movk	w0, #0x1, lsl #16
    3768:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    376c:      	mov	x1, #0xa402             ; =41986
    3770:      	str	x1, [x2]
    3774:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3778:      	mov	x1, #0xa403             ; =41987
    377c:      	str	x1, [x2]
    3780:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3784:      	mov	x0, #0xa404             ; =41988
    3788:      	str	x0, [x2]
    378c:      	mov	w0, #0x9301             ; =37633
    3790:      	movk	w0, #0x1, lsl #16
    3794:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3798:      	mov	x1, #0xa406             ; =41990
    379c:      	str	x1, [x2]
    37a0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37a4:      	mov	x1, #0xa407             ; =41991
    37a8:      	str	x1, [x2]
    37ac:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37b0:      	mov	x0, #0xa408             ; =41992
    37b4:      	str	x0, [x2]
    37b8:      	mov	w0, #0x9301             ; =37633
    37bc:      	movk	w0, #0x1, lsl #16
    37c0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37c4:      	mov	x1, #0xa42b             ; =42027
    37c8:      	str	x1, [x2]
    37cc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37d0:      	mov	x0, #0xa432             ; =42034
    37d4:      	str	x0, [x2]
    37d8:      	mov	x0, #0x9                ; =9
    37dc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37e0:      	mov	x1, #0xa440             ; =42048
    37e4:      	str	x1, [x2]
    37e8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37ec:      	mov	x1, #0xa52e             ; =42286
    37f0:      	str	x1, [x2]
    37f4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    37f8:      	mov	x0, #0xa538             ; =42296
    37fc:      	str	x0, [x2]
    3800:      	mov	w0, #0x9301             ; =37633
    3804:      	movk	w0, #0x1, lsl #16
    3808:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    380c:      	mov	x1, #0xa557             ; =42327
    3810:      	str	x1, [x2]
    3814:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3818:      	mov	x0, #0xa558             ; =42328
    381c:      	str	x0, [x2]
    3820:      	mov	w0, #0x9301             ; =37633
    3824:      	movk	w0, #0x1, lsl #16
    3828:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    382c:      	mov	x1, #0xa55b             ; =42331
    3830:      	str	x1, [x2]
    3834:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3838:      	mov	x0, #0xa55c             ; =42332
    383c:      	str	x0, [x2]
    3840:      	mov	w0, #0x9301             ; =37633
    3844:      	movk	w0, #0x1, lsl #16
    3848:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    384c:      	mov	x1, #0xa560             ; =42336
    3850:      	str	x1, [x2]
    3854:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3858:      	mov	x6, #0xa561             ; =42337
    385c:      	str	x6, [x2]
    3860:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3864:      	mov	x12, #0xa562            ; =42338
    3868:      	str	x12, [x2]
    386c:      	mov	w0, #0x9301             ; =37633
    3870:      	movk	w0, #0x1, lsl #16
    3874:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3878:      	mov	x1, #0xa564             ; =42340
    387c:      	str	x1, [x2]
    3880:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3884:      	mov	x1, #0xa565             ; =42341
    3888:      	str	x1, [x2]
    388c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3890:      	mov	x0, #0xa566             ; =42342
    3894:      	str	x0, [x2]
    3898:      	mov	w0, #0x9301             ; =37633
    389c:      	movk	w0, #0x1, lsl #16
    38a0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38a4:      	mov	x1, #0xa56a             ; =42346
    38a8:      	str	x1, [x2]
    38ac:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38b0:      	mov	x1, #0xa56b             ; =42347
    38b4:      	str	x1, [x2]
    38b8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38bc:      	mov	x0, #0xa56c             ; =42348
    38c0:      	str	x0, [x2]
    38c4:      	mov	w0, #0x9301             ; =37633
    38c8:      	movk	w0, #0x1, lsl #16
    38cc:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38d0:      	mov	x1, #0xa56e             ; =42350
    38d4:      	str	x1, [x2]
    38d8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38dc:      	mov	x1, #0xa56f             ; =42351
    38e0:      	str	x1, [x2]
    38e4:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38e8:      	mov	x3, #0xa570             ; =42352
    38ec:      	str	x3, [x2]
    38f0:      	mov	w0, #0x9301             ; =37633
    38f4:      	movk	w0, #0x1, lsl #16
    38f8:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    38fc:      	mov	x10, #0xa574            ; =42356
    3900:      	str	x10, [x2]
    3904:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3908:      	mov	x15, #0xa575            ; =42357
    390c:      	str	x15, [x2]
    3910:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3914:      	mov	x0, #0xa576             ; =42358
    3918:      	str	x0, [x2]
    391c:      	mov	w0, #0x9301             ; =37633
    3920:      	movk	w0, #0x1, lsl #16
    3924:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3928:      	mov	x1, #0xa578             ; =42360
    392c:      	str	x1, [x2]
    3930:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3934:      	mov	x1, #0xa579             ; =42361
    3938:      	str	x1, [x2]
    393c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3940:      	mov	x0, #0xa57a             ; =42362
    3944:      	str	x0, [x2]
    3948:      	mov	w0, #0x9301             ; =37633
    394c:      	movk	w0, #0x1, lsl #16
    3950:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3954:      	mov	x1, #0xa59d             ; =42397
    3958:      	str	x1, [x2]
    395c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3960:      	mov	x0, #0xa5a4             ; =42404
    3964:      	str	x0, [x2]
    3968:      	mov	x0, #0x9                ; =9
    396c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3970:      	mov	x1, #0xa5b2             ; =42418
    3974:      	str	x1, [x2]
    3978:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    397c:      	mov	x1, #0xa5d4             ; =42452
    3980:      	str	x1, [x2]
    3984:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3988:      	mov	x13, #0xa5e2            ; =42466
    398c:      	str	x13, [x2]
    3990:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    3994:      	mov	x1, #0xa6a0             ; =42656
    3998:      	str	x1, [x2]
    399c:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    39a0:      	mov	x0, #0xa6aa             ; =42666
    39a4:      	str	x0, [x2]
    39a8:      	mov	w0, #0x9301             ; =37633
    39ac:      	movk	w0, #0x1, lsl #16
    39b0:      	b	0x39bc <_mech_compact_numeric_41845_vector+0x18bc>
    39b4:      	mov	x1, #0xab1f             ; =43807
    39b8:      	str	x1, [x2]
    39bc:      	ldr	x1, [x2]
    39c0:      	add	sp, sp, #0x80
    39c4:      	ldp	x19, x20, [sp], #0x10
    39c8:      	ldp	x21, x22, [sp], #0x10
    39cc:      	ldp	x23, x24, [sp], #0x10
    39d0:      	ldp	x25, x26, [sp], #0x10
    39d4:      	ldp	x27, x28, [sp], #0x10
    39d8:      	ldp	x29, x30, [sp], #0x10
    39dc:      	autibsp
    39e0:      	ret
		...
