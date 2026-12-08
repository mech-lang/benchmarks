    unsigned lane = 0;
    u32 remaining = max_search_depth;
    s32 owner = cur_pos;
    hc_bucket_t packet = relative;

    if (best_len < 4) {
        if (cur_node3 <= cutoff)
            goto out;

        seq4 = load_u32_unaligned(in_next);
        if (best_len < 3) {
            matchptr = &in_base[cur_node3];
            if (load_u24_unaligned(matchptr) == loaded_u32_to_u24(seq4)) {
                best_len = 3;
                best_matchptr = matchptr;
            }
        }

        do {
            u32 distance = hc_relative_distance(packet, lane);
            s32 candidate = owner - (s32)distance;
            if (!distance || candidate <= cutoff)
                goto out;

            matchptr = &in_base[candidate];
            bool matches = load_u32_unaligned(matchptr) == seq4;
            --remaining;
            if (matches) {
                best_matchptr = matchptr;
                best_len = lz_extend(in_next, matchptr, 4, max_len);
                if (!remaining || best_len >= nice_len)
                    goto out;
            }
            if (++lane == 4) {
                owner = candidate;
                packet = hc_reload_packet(mf, owner);
                lane = 0;
            }
            if (matches)
                break;
        } while (remaining);
    }

    if (!remaining || best_len >= nice_len)
        goto out;

    seq4 = load_u32_unaligned(in_next);
    const unsigned fingerprint = hc_byte_fingerprint(in_next[4]);
    u32 tail_offset = best_len - 3;
    u32 tail = load_u32_unaligned(in_next + tail_offset);

    while (remaining) {
        if (HC_CACHE_FINGERPRINT && lane == 0 && remaining >= 4) {
            packet = hc_maybe_pack_fingerprints(mf, in_base, packet, owner, cutoff);
            if (hc_tagged(packet)) {
                unsigned matches = hc_possible_fingerprints(packet, fingerprint);
                HC_COUNT(hc_tagged_batches, 1);
                if (!matches)
                    HC_COUNT(hc_skipped_batches, 1);
                while (matches) {
                    const unsigned index = (unsigned)__builtin_ctz(matches) >> 2;
                    matches &= matches - 1;
                    const s32 candidate = owner - (s32)hc_relative_distance(packet, index);
                    if (candidate <= cutoff)
                        goto out;

                    HC_COUNT(hc_tagged_positions, 1);
                    matchptr = &in_base[candidate];
                    if (load_u32_unaligned(matchptr + tail_offset) == tail &&
                        load_u32_unaligned(matchptr) == seq4) {
                        len = lz_extend(in_next, matchptr, 4, max_len);
                        if (len > best_len) {
                            best_len = len;
                            best_matchptr = matchptr;
                            if (best_len >= nice_len)
                                goto out;
                            tail_offset = len - 3;
                            tail = load_u32_unaligned(in_next + tail_offset);
                        }
                    }
                }
                remaining -= 4;
                owner -= (s32)hc_relative_distance(packet, 3);
                if (!remaining || owner <= cutoff)
                    goto out;
                packet = hc_reload_packet(mf, owner);
                continue;
            }
        }

        const u32 distance = hc_relative_distance(packet, lane);
        const s32 candidate = owner - (s32)distance;
        if (!distance || candidate <= cutoff)
            goto out;
        matchptr = &in_base[candidate];
        if (load_u32_unaligned(matchptr + tail_offset) == tail &&
            load_u32_unaligned(matchptr) == seq4) {
            len = lz_extend(in_next, matchptr, 4, max_len);
            if (len > best_len) {
                best_len = len;
                best_matchptr = matchptr;
                if (best_len >= nice_len)
                    goto out;
                tail_offset = len - 3;
                tail = load_u32_unaligned(in_next + tail_offset);
            }
        }
        --remaining;
        if (++lane == 4) {
            owner = candidate;
            packet = hc_reload_packet(mf, owner);
            lane = 0;
        }
    }
