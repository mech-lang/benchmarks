// A single context, simultaneous varying-length byte loans, disjoint output slots.
#include "mechdeflate.h"
#include <assert.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#define ZLIB_CONST
#include <zlib.h>

enum { THREADS = 8, CALLS = 128, CAP = 2048 };
static mechdeflate_context_v1 *context;
static atomic_int ready;
static mechdeflate_result_v1 slots[THREADS];

static void check(mechdeflate_result_v1 *slot, const uint8_t *src, size_t size,
                  const uint8_t *prefix, size_t used) {
    mechdeflate_loan_v1 result = mechdeflate_result_view_v1(slot);
    assert(result.len > used && result.len <= result.capacity);
    assert(!memcmp(prefix, result.data, used));
    uint8_t decoded[CAP + 1];
    z_stream stream = {0};
    stream.next_in = result.data + used;
    stream.avail_in = (uInt)(result.len - used);
    stream.next_out = decoded;
    stream.avail_out = sizeof decoded;
    assert(inflateInit2(&stream, -15) == Z_OK);
    assert(inflate(&stream, Z_FINISH) == Z_STREAM_END);
    assert(!stream.avail_in && stream.total_out == size);
    assert(!memcmp(src, decoded, size));
    assert(inflateEnd(&stream) == Z_OK);
}

static void *run(void *arg) {
    uintptr_t t = (uintptr_t)arg;
    uint8_t input[CAP], prefix[32];
    memset(prefix, (int)(t + 1), sizeof prefix);
    mechdeflate_result_v1 *slot = &slots[t];
    assert(!mechdeflate_result_init_v1(slot).class_code);
    atomic_fetch_add(&ready, 1);
    while (atomic_load(&ready) < THREADS) {}
    for (size_t i = 0; i < CALLS; i++) {
        size_t size = ((i + t) * 193) % (i % 2 ? CAP : 32);
        size_t used = (i + 7 * t) % sizeof prefix;
        for (size_t j = 0; j < size; ++j) input[j] = (uint8_t)(j * 73 + t + i + j / 99);
        assert(!mechdeflate_invoke_v1(context,
            (mechdeflate_loan_v1){input, size, sizeof input},
            (mechdeflate_loan_v1){prefix, used, sizeof prefix}, slot).class_code);
        check(slot, input, size, prefix, used);
    }
    return NULL;
}

int main(void) {
    const unsigned levels[] = {6, 12};
    for (int level = 0; level < 2; level++) {
        assert(!mechdeflate_context_create_level_v1(levels[level], UINT64_MAX,
            UINT64_C(1) << 30, UINT64_C(1) << 21, &context).class_code);
        pthread_t threads[THREADS];
        atomic_store(&ready, 0);
        for (uintptr_t t = 0; t < THREADS; ++t)
            assert(!pthread_create(&threads[t], NULL, run, (void *)t));
        for (size_t t = 0; t < THREADS; ++t) assert(!pthread_join(threads[t], NULL));
        mechdeflate_context_destroy_v1(context);
        for (size_t t = 0; t < THREADS; ++t) {
            assert(mechdeflate_result_view_v1(&slots[t]).len);
            assert(!mechdeflate_result_release_v1(&slots[t]).class_code);
        }
        printf("level %u passed %u overlapping calls with %u threads\n",
               levels[level], THREADS * CALLS, THREADS);
    }
}
