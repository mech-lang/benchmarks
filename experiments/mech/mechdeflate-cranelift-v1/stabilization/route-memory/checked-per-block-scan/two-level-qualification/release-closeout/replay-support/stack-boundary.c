// This test uses the existing consumer helpers without calling its main.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main production_consumer_main
#include "production-consumer.c"
#undef main
#pragma clang diagnostic pop

static mechdeflate_context_v1 *with_stack(uint32_t level, uint64_t bytes) {
    mechdeflate_context_v1 *ctx = NULL;
    ok(mechdeflate_context_create_level_v1(level, work, backing, bytes, &ctx));
    return ctx;
}

static uint64_t stack_bound(uint32_t level, mechdeflate_loan_v1 input) {
    uint64_t low = 0, high = stack;
    mechdeflate_result_v1 result;
    ok(mechdeflate_result_init_v1(&result));
    while (high - low > 1) {
        const uint64_t middle = low + (high - low) / 2;
        mechdeflate_context_v1 *ctx = with_stack(level, middle);
        const mechdeflate_status_v1 observed = mechdeflate_invoke_v1(ctx, input, empty, &result);
        if (observed.class_code == MECHDEFLATE_OK) {
            verify(mechdeflate_result_view_v1(&result), input, empty);
            high = middle;
        } else {
            assert(observed.class_code == MECHDEFLATE_STACK_LIMIT);
            assert(mechdeflate_result_view_v1(&result).len == 0);
            low = middle;
        }
        mechdeflate_context_destroy_v1(ctx);
        ok(mechdeflate_result_release_v1(&result));
    }
    assert(high > 1);
    mechdeflate_context_v1 *accepted = with_stack(level, high);
    mechdeflate_context_v1 *rejected = with_stack(level, high - 1);
    check(accepted, &result, input, empty);
    const mechdeflate_loan_v1 prior = mechdeflate_result_view_v1(&result);
    const mechdeflate_status_v1 denied = mechdeflate_invoke_v1(rejected, input, empty, &result);
    assert(denied.class_code == MECHDEFLATE_STACK_LIMIT);
    assert(denied.native_status == 0 && denied.native_origin == 0);
    same(&result, prior);
    verify(prior, input, empty);
    ok(mechdeflate_result_release_v1(&result));
    check(accepted, &result, input, empty);
    ok(mechdeflate_result_release_v1(&result));
    mechdeflate_context_destroy_v1(rejected);
    mechdeflate_context_destroy_v1(accepted);
    return high;
}

int main(void) {
    uint8_t data[200003];
    for (size_t i = 0; i < sizeof data; ++i) {
        if (i >= 32767 && (i / 32767) % 3 != 2) {
            data[i] = data[i - 32767];
        } else {
            data[i] = (uint8_t)((i * 193 + i / 77) % 253);
        }
    }
    const mechdeflate_loan_v1 input = {data, sizeof data, sizeof data};
    for (uint32_t level = 6; level <= 12; level += 6) {
        printf("level %u, %zu input bytes, checked native stack %" PRIu64 " bytes\n",
               level, input.len, stack_bound(level, input));
    }
    return 0;
}
