#ifdef REDUCED_STORED_ONLY
#include "stored_writer_frontier.h"
#define ENTRY stored_writer_frontier
#define STATUS STORED_WRITER_FRONTIER
#else
#include "literal_quad_writer_frontier.h"
#define ENTRY literal_quad_writer_frontier
#define STATUS LITERAL_QUAD_WRITER_FRONTIER
#endif

#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define ZLIB_CONST
#include <zlib.h>

#define JOIN_NAME_INNER(prefix, suffix) prefix##suffix
#define JOIN_NAME(prefix, suffix) JOIN_NAME_INNER(prefix, suffix)
#define API(name) JOIN_NAME(ENTRY, name)
#define CODE(name) JOIN_NAME(STATUS, name)

typedef API(_context_v1) Context;
typedef API(_loan_v1) Loan;
typedef API(_result_v1) Result;
typedef API(_status_v1) Status;

static const uint64_t budget = UINT64_C(1) << 60;
static const uint64_t backing = UINT64_C(1) << 27;
static const uint64_t stack = UINT64_C(1) << 22;

static Context *create(uint64_t work) {
    Context *context = NULL;
    assert(API(_context_create_v1)(work, backing, stack, &context).class_code == CODE(_OK));
    assert(context);
    return context;
}

static Loan encode(Context *context, Result *result, Loan input, Loan prefix, unsigned block_type) {
    assert(prefix.len < 32);
    uint8_t saved[32];
    if (prefix.len) memcpy(saved, prefix.data, prefix.len);
    const Status status = API(_invoke_v1)(context, input, prefix, result);
    assert(status.class_code == CODE(_OK));
    const Loan output = API(_result_view_v1)(result);
    assert(output.len > prefix.len && output.len <= output.capacity);
    if (prefix.len) assert(memcmp(output.data, saved, prefix.len) == 0);
    const uint8_t *compressed = output.data + prefix.len;
    size_t suffix = output.len - prefix.len;
#ifndef REDUCED_STORED_ONLY
    uint8_t complete_block[8];
    if (block_type == 1) {
        // The reduced writer exports seven complete body bytes. Its public
        // result has no block header or pending end-of-block bits.
        assert(input.len == 6 && suffix == 7);
        uint64_t body = 0;
        for (size_t i = 0; i < input.len; ++i) {
            assert(input.data[i] >= 144);
            const unsigned code = 0x190u + input.data[i] - 144u;
            unsigned reversed = 0;
            for (unsigned bit = 0; bit < 9; ++bit) {
                reversed = (reversed << 1) | ((code >> bit) & 1u);
            }
            body |= (uint64_t)reversed << (9 * i);
        }
        for (size_t i = 0; i < suffix; ++i) {
            assert(compressed[i] == (uint8_t)(body >> (8 * i)));
        }
        // Build a separate raw block for independent inflation. The fixed
        // header consumes three bits and the zero end code consumes seven.
        const uint64_t block = (body << 3) | 3u;
        for (size_t i = 0; i < sizeof complete_block; ++i) {
            complete_block[i] = (uint8_t)(block >> (8 * i));
        }
        compressed = complete_block;
        suffix = sizeof complete_block;
    }
#endif
    assert(suffix <= UINT_MAX && input.len < UINT_MAX);
    assert(((compressed[0] >> 1) & 3) == block_type);
    uint8_t *decoded = malloc(input.len + 1);
    assert(decoded);
    z_stream stream = {0};
    assert(inflateInit2(&stream, -MAX_WBITS) == Z_OK);
    stream.next_in = compressed;
    stream.avail_in = (uInt)suffix;
    stream.next_out = decoded;
    stream.avail_out = (uInt)input.len + 1;
    assert(inflate(&stream, Z_FINISH) == Z_STREAM_END);
    assert(stream.avail_in == 0 && stream.total_out == input.len);
    if (input.len) assert(memcmp(input.data, decoded, input.len) == 0);
    assert(inflateEnd(&stream) == Z_OK);
    free(decoded);
    return output;
}

static uint64_t exact_work(Loan input, Loan prefix) {
    uint64_t low = 0, high = budget;
    Result result;
    assert(API(_result_init_v1)(&result).class_code == CODE(_OK));
    while (high - low > 1) {
        uint64_t mid = low + (high - low) / 2;
        Context *context = create(mid);
        const Status status = API(_invoke_v1)(context, input, prefix, &result);
        if (status.class_code == CODE(_OK)) {
            high = mid;
        } else {
            assert(status.class_code == CODE(_WORK_LIMIT));
            assert(status.native_status == 0 && status.native_origin == 0);
            assert(API(_result_view_v1)(&result).len == 0);
            low = mid;
        }
        assert(API(_result_release_v1)(&result).class_code == CODE(_OK));
        API(_context_destroy_v1)(context);
    }
    return high;
}

int main(void) {
    const uint8_t prefix_bytes[32] = {9, 0, 18};
    const uint8_t short_bytes[] = {70, 21, 236};
#ifdef REDUCED_STORED_ONLY
    // Crossing 65,535 bytes exercises clipped spans and the next stored header.
    uint8_t *long_bytes = malloc(65536);
    assert(long_bytes);
    for (size_t i = 0; i < 65536; ++i) long_bytes[i] = (uint8_t)(i * 37);
    Loan long_input = {long_bytes, 65536, 65536};
    const unsigned long_block = 0;
#else
    // Six nine-bit fixed literals fit in the seven complete bytes exported
    // by this body writer. The separate inflation block occupies eight bytes.
    const uint8_t long_bytes[] = {144, 145, 165, 190, 226, 255};
    const Loan long_input = {long_bytes, sizeof long_bytes, sizeof long_bytes};
    const unsigned long_block = 1;
#endif
    const Loan prefix = {prefix_bytes, 3, sizeof prefix_bytes};
    const Loan short_input = {short_bytes, sizeof short_bytes, sizeof short_bytes};
    const Loan empty = {0};
    Result result;
    assert(API(_result_init_v1)(&result).class_code == CODE(_OK));
    Context *context = create(budget);
    encode(context, &result, empty, prefix, 0);
    const Loan prior = encode(context, &result, short_input, prefix, 0);
    encode(context, &result, long_input, prior, long_block);
    assert(API(_result_release_v1)(&result).class_code == CODE(_OK));
    API(_context_destroy_v1)(context);

    const uint64_t needed = exact_work(long_input, prefix);
    context = create(needed);
    const Loan funded = encode(context, &result, long_input, prefix, long_block);
    API(_context_destroy_v1)(context);
    context = create(needed - 1);
    const Status denied = API(_invoke_v1)(context, long_input, prefix, &result);
    assert(denied.class_code == CODE(_WORK_LIMIT) && denied.native_status == 0 && denied.native_origin == 0);
    const Loan retained = API(_result_view_v1)(&result);
    assert(retained.data == funded.data && retained.len == funded.len && retained.capacity == funded.capacity);
    assert(retained.data[0] == 9 && retained.data[2] == 18);
    assert(API(_result_release_v1)(&result).class_code == CODE(_OK));
    API(_context_destroy_v1)(context);
#ifdef REDUCED_STORED_ONLY
    free(long_bytes);
#endif
    puts("reduced byte writers passed raw inflation, relocation and work-boundary checks");
}
