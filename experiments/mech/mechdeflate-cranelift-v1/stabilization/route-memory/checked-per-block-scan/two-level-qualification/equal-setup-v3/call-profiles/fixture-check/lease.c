// Run with assertions enabled. Only the consumer touches the published result.
// Rotate the last owner and race the two drops on every third iteration.
#include "mechdeflate.h"
#include <assert.h>
#include <pthread.h>
#include <sched.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>

enum { ROUNDS = 3072 };
static mechdeflate_result_v1 slot;
static unsigned char saved[64];
static size_t length, capacity;
static atomic_uint ready, done;

static void wait_until(atomic_uint *epoch, unsigned target) {
    while (atomic_load_explicit(epoch, memory_order_acquire) < target)
        sched_yield();
}

static void verify(void) {
    mechdeflate_loan_v1 bytes = mechdeflate_result_view_v1(&slot);
    assert(bytes.len == length && bytes.capacity == capacity);
    assert(!memcmp(saved, bytes.data, length));
}

static void *consume(void *unused) {
    (void)unused;
    for (unsigned i = 1; i <= ROUNDS; ++i) {
        wait_until(&ready, i);
        verify();
        assert(!mechdeflate_result_release_v1(&slot).class_code);
        atomic_store_explicit(&done, i, memory_order_release);
    }
    return NULL;
}

static void exercise(unsigned level) {
    pthread_t other;
    atomic_store(&ready, 0);
    atomic_store(&done, 0);
    assert(!pthread_create(&other, NULL, consume, NULL));
    for (unsigned i = 1; i <= ROUNDS; ++i) {
        mechdeflate_context_v1 *ctx = NULL;
        uint8_t input[8], prefix[64];
        memset(input, (int)i, sizeof input);
        memset(prefix, (int)(i + 1), sizeof prefix);
        assert(!mechdeflate_context_create_level_v1(level, UINT64_MAX,
            UINT64_C(1) << 30, UINT64_C(1) << 21, &ctx).class_code);
        assert(!mechdeflate_result_init_v1(&slot).class_code);
        mechdeflate_loan_v1 src = {input, i % 8, sizeof input};
        mechdeflate_loan_v1 dest = {prefix, i / 8 % 8, sizeof prefix};
        assert(!mechdeflate_invoke_v1(ctx, src, dest, &slot).class_code);
        mechdeflate_loan_v1 bytes = mechdeflate_result_view_v1(&slot);
        length = bytes.len;
        capacity = bytes.capacity;
        assert(length > dest.len && length <= capacity && capacity <= sizeof saved);
        assert(!memcmp(bytes.data, prefix, dest.len));
        memcpy(saved, bytes.data, length);
        const mechdeflate_loan_v1 invalid[] = {
            {input, 2, 1}, {NULL, 1, 1},
            {(const uint8_t *)ctx, 1, 1}, {slot.private_storage, 1, 1}
        };
        for (size_t j = 0; j < sizeof invalid / sizeof invalid[0]; ++j) {
            assert(mechdeflate_invoke_v1(ctx, invalid[j], dest, &slot).class_code);
            verify();
            assert(mechdeflate_invoke_v1(ctx, src, invalid[j], &slot).class_code);
            verify();
        }
        if (i % 3 == 0) mechdeflate_context_destroy_v1(ctx);
        atomic_store_explicit(&ready, i, memory_order_release);
        if (i % 3 == 1) mechdeflate_context_destroy_v1(ctx);
        wait_until(&done, i);
        if (i % 3 == 2) mechdeflate_context_destroy_v1(ctx);
    }
    assert(!pthread_join(other, NULL));
    printf("Level %u passed %u iterations, %u per drop order including races, "
           "and %u rejected calls with retained output.\n",
           level, ROUNDS, ROUNDS / 3, ROUNDS * 8);
}

int main(void) {
    exercise(6);
    exercise(12);
}
