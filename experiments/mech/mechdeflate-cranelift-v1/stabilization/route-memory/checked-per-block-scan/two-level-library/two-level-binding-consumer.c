#include "mechdeflate.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static const mechdeflate_loan_v1 empty = {NULL, 0, 0};

static void invoke(mechdeflate_context_v1 *ctx, mechdeflate_loan_v1 input,
                   mechdeflate_loan_v1 prefix, unsigned char suffix,
                   mechdeflate_result_v1 *result) {
    assert(mechdeflate_invoke_v1(ctx, input, prefix, result).class_code == MECHDEFLATE_OK);
    const mechdeflate_loan_v1 returned = mechdeflate_result_view_v1(result);
    assert(returned.len == prefix.len + 1);
    if (prefix.len != 0) {
        assert(memcmp(returned.data, prefix.data, prefix.len) == 0);
    }
    assert(returned.data[prefix.len] == suffix);
}

int main(void) {
    mechdeflate_context_v1 *default_ctx = NULL;
    mechdeflate_context_v1 *level12 = NULL;
    mechdeflate_context_v1 *level6 = NULL;
    const uint64_t work = 1 << 24, memory = 1 << 20, stack = 1 << 20;
    assert(mechdeflate_context_create_v1(work, memory, stack, &default_ctx).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_context_create_level_v1(12, work, memory, stack, &level12).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_context_create_level_v1(6, work, memory, stack, &level6).class_code == MECHDEFLATE_OK);
    mechdeflate_context_v1 *unsupported = level6;
    assert(mechdeflate_context_create_level_v1(7, work, memory, stack, &unsupported).class_code == MECHDEFLATE_ARGUMENT);
    assert(unsupported == NULL);

    unsigned char payload[64] = {0};
    const unsigned char prefix_bytes[] = {4, 0, 9};
    const mechdeflate_loan_v1 input = {payload, sizeof payload, sizeof payload};
    const mechdeflate_loan_v1 prefix = {prefix_bytes, sizeof prefix_bytes, sizeof prefix_bytes};
    mechdeflate_result_v1 a, b;
    assert(mechdeflate_result_init_v1(&a).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_result_init_v1(&b).class_code == MECHDEFLATE_OK);
    invoke(default_ctx, empty, prefix, 0, &a);
    invoke(level6, empty, prefix, 6, &b);
    invoke(level12, input, prefix, 1, &a);
    invoke(level6, input, prefix, 7, &b);
    invoke(default_ctx, input, prefix, 1, &a);
    assert(memcmp(prefix.data, (unsigned char[]){4, 0, 9}, prefix.len) == 0);
    assert(mechdeflate_result_release_v1(&a).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_result_release_v1(&b).class_code == MECHDEFLATE_OK);
    mechdeflate_context_destroy_v1(default_ctx);
    mechdeflate_context_destroy_v1(level12);
    mechdeflate_context_destroy_v1(level6);
    puts("default Level 12, explicit levels, reversed ports, unsupported level and interleaved calls passed");
}
