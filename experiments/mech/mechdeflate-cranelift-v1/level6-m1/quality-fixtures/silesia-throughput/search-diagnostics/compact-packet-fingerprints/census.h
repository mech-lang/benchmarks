/* Audit grouped suffix rejections without changing the match decisions. */
#include <stdio.h>

enum packet_count {
    PC_INDEXED, PC_INDEXED_DENSE_10, PC_INDEXED_DENSE_11,
    PC_SUFFIX_VISITS, PC_MISS_NIBBLE, PC_MISS_FIVE, PC_MISS_BYTE,
    PC_SUFFIX_PACKETS, PC_SUFFIX_DENSE_10, PC_SUFFIX_DENSE_11,
    PC_SKIP_10_FIVE, PC_SKIP_11_NIBBLE, PC_SKIP_EXACT,
    PC_COUNTERS
};
static unsigned long long pc_counts[PC_COUNTERS];

static forceinline unsigned pc_fingerprint(u8 x)
{
    return (x ^ (x >> 5)) & 31;
}

static forceinline void pc_indexed(hc_bucket_t old, s32 owner)
{
    const s32 newest = (mf_pos_t)old;
    const s32 oldest = (mf_pos_t)(old >> 48);
    pc_counts[PC_INDEXED]++;
    if (oldest < newest && newest < owner) {
        const s32 width = owner - oldest;
        pc_counts[PC_INDEXED_DENSE_10] += width <= 1023;
        pc_counts[PC_INDEXED_DENSE_11] += width <= 2047;
    }
}

static forceinline void pc_packet(const u8 *base, const u8 *query,
                                      hc_bucket_t bucket, s32 owner, s32 cutoff)
{
    const s32 newest = (mf_pos_t)bucket;
    const s32 oldest = (mf_pos_t)(bucket >> 48);
    if (oldest <= cutoff)
        return;
    pc_counts[PC_SUFFIX_PACKETS]++;
    const s32 span = owner - oldest;
    const unsigned expected = pc_fingerprint(query[4]);
    unsigned common = 0;
    unsigned common_nibble = 0;
    unsigned common_byte = 0;
    if (newest < owner && oldest < newest) {
        pc_counts[PC_SUFFIX_DENSE_10] += span <= 1023;
        pc_counts[PC_SUFFIX_DENSE_11] += span <= 2047;
    }
    for (unsigned lane = 0; lane < HC_BUCKET_WIDTH; lane++) {
        const s32 offset = (mf_pos_t)bucket;
        const u8 byte = base[offset + 4];
        const unsigned label = pc_fingerprint(byte);
        common |= label == expected;
        common_nibble |= (label & 15) == (expected & 15);
        common_byte |= byte == query[4];
        bucket >>= 16;
    }
    if (newest < owner && oldest < newest) {
        pc_counts[PC_SKIP_10_FIVE] += !common && span <= 1023;
        pc_counts[PC_SKIP_11_NIBBLE] += !common_nibble && span <= 2047;
    }
    pc_counts[PC_SKIP_EXACT] += !common_byte;
}

static forceinline void pc_candidate(const u8 *query, const u8 *match)
{
    const unsigned difference = pc_fingerprint(query[4]) ^ pc_fingerprint(match[4]);
    pc_counts[PC_SUFFIX_VISITS]++;
    pc_counts[PC_MISS_NIBBLE] += (difference & 15) != 0;
    pc_counts[PC_MISS_FIVE] += difference != 0;
    pc_counts[PC_MISS_BYTE] += query[4] != match[4];
}

__attribute__((destructor)) static void pc_print(void)
{
    fputs("packet-census", stderr);
    for (unsigned i = 0; i < PC_COUNTERS; i++)
        fprintf(stderr, " %llu", pc_counts[i]);
    fputc('\n', stderr);
}
