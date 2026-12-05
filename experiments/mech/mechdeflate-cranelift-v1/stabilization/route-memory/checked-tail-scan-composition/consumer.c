#include "multiple_tails.h"
#include "receipt.h"
#include <assert.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static const multiple_tails_loan_v1 empty = {0};

static multiple_tails_context_v1 *context(uint64_t work) {
    multiple_tails_context_v1 *ctx = NULL;
    assert(multiple_tails_context_create_v1(work, 1u << 20, 65536, &ctx).class_code == MULTIPLE_TAILS_OK);
    return ctx;
}

static multiple_tails_loan_v1 view(const multiple_tails_result_v1 *slot, size_t count) {
    multiple_tails_loan_v1 row = multiple_tails_result_view_v1(slot);
    assert(row.data && row.len == count && row.capacity >= row.len);
    for (size_t i = 0; i < count; ++i) assert(row.data[i] == 7);
    return row;
}

int main(void) {
    uint8_t first[64] = {1, 0, 2, 0xcc}, second[32] = {0, 3, 0xdd};
    uint8_t dense_first[64] = {1, 4, 2, 0xee}, dense_second[32] = {5, 3, 0xff};
    uint8_t single[] = {5, 0xaa};
    uint8_t zeros_a[64] = {0}, zeros_b[32] = {0};
    const multiple_tails_loan_v1 a = {first, 3, sizeof first}, b = {second, 2, sizeof second};
    const multiple_tails_loan_v1 c = {dense_first, 3, sizeof dense_first}, d = {dense_second, 2, sizeof dense_second};
    const multiple_tails_loan_v1 small = {single, 1, sizeof single};
    const multiple_tails_loan_v1 za = {zeros_a, 3, sizeof zeros_a}, zb = {zeros_b, 2, sizeof zeros_b};
    multiple_tails_result_v1 result;
    assert(multiple_tails_result_init_v1(&result).class_code == MULTIPLE_TAILS_OK);
    multiple_tails_context_v1 *low = context(WORK - 1);
    assert(multiple_tails_invoke_v1(low, empty, small, &result).class_code == MULTIPLE_TAILS_OK);
    multiple_tails_loan_v1 prior = view(&result, 2);
    assert(multiple_tails_invoke_v1(low, c, d, &result).class_code == MULTIPLE_TAILS_WORK_LIMIT);
    assert(view(&result, 2).data == prior.data);
    assert(multiple_tails_invoke_v1(low, empty, small, &result).class_code == MULTIPLE_TAILS_OK);
    view(&result, 2);
    multiple_tails_context_destroy_v1(low);

    multiple_tails_context_v1 *exact = context(WORK);
    assert(multiple_tails_invoke_v1(exact, a, b, &result).class_code == MULTIPLE_TAILS_OK);
    view(&result, 8);
    assert(multiple_tails_invoke_v1(exact, c, d, &result).class_code == MULTIPLE_TAILS_OK);
    prior = view(&result, 13);
    multiple_tails_status_v1 invalid = multiple_tails_invoke_v1(exact, za, zb, &result);
    assert(invalid.class_code == MULTIPLE_TAILS_NATIVE && invalid.native_status == 0x19403u);
    assert(invalid.native_origin == RANGE_ORIGIN);
    assert(view(&result, 13).data == prior.data);
    assert(multiple_tails_invoke_v1(exact, a, b, &result).class_code == MULTIPLE_TAILS_OK);
    view(&result, 8);
    assert(memcmp(first, (const uint8_t[]){1,0,2,0xcc}, 4) == 0);
    assert(memcmp(second, (const uint8_t[]){0,3,0xdd}, 3) == 0);
    assert(memcmp(dense_first, (const uint8_t[]){1,4,2,0xee}, 4) == 0);
    assert(memcmp(dense_second, (const uint8_t[]){5,3,0xff}, 3) == 0);
    assert(memcmp(single, (const uint8_t[]){5,0xaa}, 2) == 0);
    for (size_t i = 0; i < sizeof zeros_a; ++i) assert(zeros_a[i] == 0);
    for (size_t i = 0; i < sizeof zeros_b; ++i) assert(zeros_b[i] == 0);
    multiple_tails_context_destroy_v1(exact);
    view(&result, 8);
    assert(multiple_tails_result_release_v1(&result).class_code == MULTIPLE_TAILS_OK);
    printf("owned output lengths 8, 13, 2; offered %" PRIu64 " then %" PRIu64
        "; INVALID origin %" PRIu64 "; prior result and borrowed capacity preserved\n",
        (uint64_t) WORK - 1, (uint64_t) WORK, invalid.native_origin);
    return 0;
}
