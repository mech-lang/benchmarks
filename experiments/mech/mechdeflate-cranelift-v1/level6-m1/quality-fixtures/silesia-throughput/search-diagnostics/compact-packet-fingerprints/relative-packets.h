/*
 * Saved packets hold distances from the record owner. The hash table
 * continues to use epoch positions. The packed ranges do not change
 * when its epoch advances.
 */
#define HC_LANE_HIGH UINT64_C(0x8000800080008000)
#define HC_LANE_LOW UINT64_C(0x0001000100010001)
#define HC_FINGERPRINT_PACKET (UINT64_C(1) << 63)
#define HC_FINGERPRINT_RANK_BITS 11

static forceinline hc_bucket_t
hc_relative_packet(hc_bucket_t positions, u32 owner)
{
    const u64 ordinals = ((u64)owner + 32768) * HC_LANE_LOW;
    const u64 previous = positions ^ HC_LANE_HIGH;
    const u64 distances = ordinals - previous;
    const u64 expired = distances & HC_LANE_HIGH;
    const u64 padding = expired - (expired >> 15);
    return distances & ~(expired | padding);
}

static forceinline bool
hc_tagged(hc_bucket_t packet)
{
    return HC_CACHE_FINGERPRINT && (packet & HC_FINGERPRINT_PACKET) != 0;
}

static forceinline u32
hc_relative_distance(hc_bucket_t packet, unsigned lane)
{
    if (hc_tagged(packet))
        return (packet >> (HC_FINGERPRINT_RANK_BITS * lane)) & 2047;
    return (u16)(packet >> (16 * lane));
}

static forceinline hc_bucket_t
hc_reload_packet(const struct hc_matchfinder *mf, s32 owner)
{
    return hc_bucket_read(&mf->next_tab[(u32)owner & (MATCHFINDER_WINDOW_SIZE - 1)]);
}

static forceinline unsigned
hc_byte_fingerprint(u8 byte)
{
    return (byte ^ (byte >> 5)) & 15;
}

#if HC_FINGERPRINT_REPORT
#include <stdio.h>
static unsigned long long hc_materializations;
static unsigned long long hc_tagged_batches;
static unsigned long long hc_skipped_batches;
static unsigned long long hc_tagged_positions;

__attribute__((destructor)) static void hc_cache_summary(void)
{
    fprintf(stderr, "packet-cache %llu %llu %llu %llu\n",
            hc_materializations, hc_tagged_batches, hc_skipped_batches, hc_tagged_positions);
}
#define HC_COUNT(x, n) ((x) += (n))
#else
#define HC_COUNT(x, n) ((void)0)
#endif

static forceinline hc_bucket_t
hc_maybe_pack_fingerprints(struct hc_matchfinder *mf, const u8 *base,
                           hc_bucket_t relative, s32 owner, s32 cutoff)
{
    if (!HC_CACHE_FINGERPRINT || hc_tagged(relative))
        return relative;
    const u32 oldest = relative >> 48;
    if (oldest == 0 || oldest > 2047 || owner - (s32)oldest <= cutoff)
        return relative;

    /*
     * All four positions are now live and their distances fit in eleven
     * bits. Fingerprints are stable even if a later query changes best_len.
     */
    hc_bucket_t packed = HC_FINGERPRINT_PACKET;
    for (unsigned lane = 0; lane < 4; lane++) {
        const u32 distance = (u16)(relative >> (16 * lane));
        const unsigned tag = hc_byte_fingerprint(base[owner - (s32)distance + 4]);
        packed |= (u64)distance << (HC_FINGERPRINT_RANK_BITS * lane);
        packed |= (u64)tag << (44 + 4 * lane);
    }
    hc_bucket_write(&mf->next_tab[(u32)owner & (MATCHFINDER_WINDOW_SIZE - 1)], packed);
    HC_COUNT(hc_materializations, 1);
    return packed;
}

static forceinline unsigned
hc_possible_fingerprints(hc_bucket_t packet, unsigned query)
{
    const unsigned diff = ((packet >> 44) & 65535) ^ (query * 0x1111);
    return ~(((diff & 0x7777) + 0x7777) | diff) & 0x8888;
}
