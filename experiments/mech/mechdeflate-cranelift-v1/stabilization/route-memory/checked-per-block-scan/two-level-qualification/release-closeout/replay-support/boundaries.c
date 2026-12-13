// Use the maintained consumer's public API, zlib verifier and ownership helpers.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main production_consumer_main
#include "production-consumer.c"
#undef main
#pragma clang diagnostic pop
#include <pthread.h>

static void *exercise(void *arg) {
    const uint32_t level = *(uint32_t *)arg;
    const size_t lengths[] = {
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17,
        513, 514, 515, 516, 4095, 4096, 4097, 5838, 5839, 5840,
        5999, 6000, 6001, 9999, 10000, 10001,
        32772, 32773, 32774, 65540, 65541, 65542,
        98308, 98309, 98310, 304998, 304999, 305000, 305001
    };
    mechdeflate_context_v1 *ctx = create(level, UINT64_MAX, backing);
    mechdeflate_result_v1 result;
    ok(mechdeflate_result_init_v1(&result));
    uint8_t prefix[29] = {0, 255, 127, 5, 255}, prior[sizeof prefix];
    memcpy(prior, prefix, sizeof prefix);
    for (size_t j = 0; j < sizeof lengths / sizeof lengths[0]; ++j) {
        size_t n = lengths[j];
        uint8_t *data = malloc(n + 31), *saved = malloc(n + 31);
        assert(data && saved);
        for (unsigned mode = 0; mode < 3; ++mode) {
            uint32_t x = 0x735561u;
            for (size_t i = 0; i < n + 31; ++i) {
                x ^= x << 13;
                x ^= x >> 17;
                x ^= x << 5;
                // Flat, skewed, then a change from random to a repeated window.
                data[i] = mode == 0 ? (uint8_t)i :
                          mode == 1 ? (i % 97 ? 'a' : (uint8_t)x) :
                          (i >= 32768 && i > n / 2 ? data[i - 32768] : (uint8_t)x);
            }
            memcpy(saved, data, n + 31);
            check(ctx, &result, (mechdeflate_loan_v1){data,n,n+31},
                  (mechdeflate_loan_v1){prefix,5,sizeof prefix});
            assert(!memcmp(data,saved,n+31) && !memcmp(prior,prefix,sizeof prefix));
            ok(mechdeflate_result_release_v1(&result));
            printf("%u %zu %u ok\n", level, n, mode);
        }
        free(data);
        free(saved);
    }
    mechdeflate_context_destroy_v1(ctx);
    return NULL;
}

int main(int argc, char **argv) {
    assert(argc == 3);
    for (uint32_t level = 6; level <= 12; level += 6) {
        size_t native = strtoull(argv[level/6], NULL, 10);
        // The contract covers generated frames only. Reserve an additional
        // MiB for this caller, the runtime, allocator and zlib, rounded to 16K.
        size_t bytes = (native + (1u << 20) + 16383) & ~(size_t)16383;
        pthread_attr_t attr;
        pthread_t thread;
        assert(pthread_attr_init(&attr) == 0);
        assert(pthread_attr_setstacksize(&attr, bytes) == 0);
        assert(pthread_create(&thread, &attr, exercise, &level) == 0);
        assert(pthread_join(thread, NULL) == 0);
        assert(pthread_attr_destroy(&attr) == 0);
        printf("level %u native %zu thread %zu\n", level, native, bytes);
    }
    return 0;
}
