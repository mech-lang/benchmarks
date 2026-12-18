#define main original_consumer_main
#include "consumer-with-return.h"
#undef main

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    char *end = NULL;
    uint64_t ceiling = strtoull(argv[1], &end, 10);
    assert(*end == 0 && ceiling && ceiling < UINT64_MAX);
    uint8_t data[200003];
    for (size_t i = 0; i < sizeof data; i++)
        data[i] = i >= 32767 && (i / 32767) % 3 != 2
            ? data[i - 32767] : (uint8_t)((i * 193 + i / 77) % 253);
    const mechdeflate_loan_v1 src = {data, sizeof data, sizeof data};
    mechdeflate_result_v1 result;
    ok(mechdeflate_result_init_v1(&result));
    mechdeflate_context_v1 *ctx = create(12, ceiling, backing);
    check(ctx, &result, empty, empty);
    mechdeflate_loan_v1 prior = mechdeflate_result_view_v1(&result);
    mechdeflate_status_v1 outcome = mechdeflate_invoke_v1(ctx, src, empty, &result);
    if (outcome.class_code == MECHDEFLATE_OK) {
        verify(mechdeflate_result_view_v1(&result), src, empty);
        puts("stream verified");
    } else {
        assert(outcome.class_code == MECHDEFLATE_WORK_LIMIT && !outcome.native_status && !outcome.native_origin);
        same(&result, prior);
        verify(prior, empty, empty);
        puts("work limit reached, previous result preserved");
    }
    check(ctx, &result, empty, empty);
    mechdeflate_context_destroy_v1(ctx);
    ok(mechdeflate_result_release_v1(&result));
    return 0;
}
