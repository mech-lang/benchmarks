
#include <mechdeflate.h>
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

enum { SAMPLES = 64 };
static uint64_t timer(void) {
    struct timespec t;
    assert(!clock_gettime(CLOCK_MONOTONIC_RAW, &t));
    return (uint64_t)t.tv_sec * UINT64_C(1000000000) + (uint64_t)t.tv_nsec;
}

static void call(mechdeflate_context_v1 *context,
                 mechdeflate_loan_v1 data, mechdeflate_loan_v1 prefix,
                 mechdeflate_result_v1 *result) {
    const mechdeflate_status_v1 status = mechdeflate_invoke_v1(context, data, prefix, result);
    assert(status.class_code == 4);
}

int main(int argc, char **argv) {
    assert(argc == 2);
    const int level = atoi(argv[1]);
    mechdeflate_context_v1 *context = NULL;
    assert(mechdeflate_context_create_level_v1((uint32_t) level, 1, 1048576, 65536, &context).class_code == 0);
    mechdeflate_result_v1 result;
    assert(mechdeflate_result_init_v1(&result).class_code == 0);
    uint8_t data[2048] = {0};
    const uint8_t prefix[4] = {1, 2, 3, 4};
    const mechdeflate_loan_v1 prefix_loan = {prefix, sizeof prefix, sizeof prefix};
    for (size_t i = 0; i < 4; ++i) {
        call(context, (mechdeflate_loan_v1){data, 1024, sizeof data}, prefix_loan, &result);
    }
    uint64_t same[SAMPLES], changed[SAMPLES];
    for (size_t i = 0; i < SAMPLES; ++i) {
        const size_t next_length = 1024 + (i & 1);
        const mechdeflate_loan_v1 loan = {data, next_length, sizeof data};
        uint64_t start = timer();
        call(context, loan, prefix_loan, &result);
        changed[i] = timer() - start;
        start = timer();
        call(context, loan, prefix_loan, &result);
        same[i] = timer() - start;
    }
    assert(mechdeflate_result_view_v1(&result).len == 0);
    assert(mechdeflate_result_release_v1(&result).class_code == 0);
    mechdeflate_context_destroy_v1(context);
    for (size_t i = 0; i < SAMPLES; ++i) {
        printf("%zu %" PRIu64 " %" PRIu64 "\n", i, changed[i], same[i]);
    }
}
