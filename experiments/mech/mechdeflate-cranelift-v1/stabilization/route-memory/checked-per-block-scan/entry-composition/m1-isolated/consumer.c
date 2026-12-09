#include "mechdeflate.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static const mechdeflate_loan_v1 empty = {NULL, 0, 0};

static void expect_marker(const mechdeflate_result_v1 *result,
                          const mechdeflate_loan_v1 prefix, uint8_t marker) {
    const mechdeflate_loan_v1 view = mechdeflate_result_view_v1(result);
    assert(view.data != NULL && view.len == prefix.len + 1 && view.capacity >= view.len);
    if (prefix.len != 0) {
        assert(memcmp(view.data, prefix.data, prefix.len) == 0);
    }
    assert(view.data[prefix.len] == marker);
}

static void expect_denial(mechdeflate_context_v1 *context, mechdeflate_loan_v1 input,
                          mechdeflate_loan_v1 prefix, mechdeflate_result_v1 *result,
                          uint64_t expected_class) {
    const mechdeflate_loan_v1 previous = mechdeflate_result_view_v1(result);
    uint8_t saved[32];
    assert(previous.len <= sizeof saved);
    memcpy(saved, previous.data, previous.len);

    const mechdeflate_status_v1 status = mechdeflate_invoke_v1(context, input, prefix, result);
    assert(status.class_code == expected_class);
    const mechdeflate_loan_v1 after = mechdeflate_result_view_v1(result);
    assert(after.data == previous.data && after.len == previous.len && after.capacity == previous.capacity);
    assert(memcmp(after.data, saved, previous.len) == 0);
    printf("denied class %llu and native status %llu, previous result retained\n",
           (unsigned long long)status.class_code, (unsigned long long)status.native_status);
}

int main(void) {
    static const uint8_t zeroes[7000] = {0};
    static const uint8_t prefix_bytes[] = {4, 0, 9};
    static const uint8_t large_capacity[1 << 18] = {4, 0, 9};
    const mechdeflate_loan_v1 prefix = {prefix_bytes, sizeof prefix_bytes, sizeof prefix_bytes};
    const mechdeflate_loan_v1 large_prefix = {large_capacity, sizeof prefix_bytes, sizeof large_capacity};
    const mechdeflate_loan_v1 long_loan = {zeroes, 5000, sizeof zeroes};
    const mechdeflate_loan_v1 over_work = {zeroes, sizeof zeroes, sizeof zeroes};
    const uint64_t work = FIXED_WORK + 2 * (6000 + 1);
    mechdeflate_context_v1 *context = NULL;
    assert(mechdeflate_context_create_v1(work, 1 << 16, 1 << 20, &context).class_code == MECHDEFLATE_OK);
    mechdeflate_result_v1 result;
    assert(mechdeflate_result_init_v1(&result).class_code == MECHDEFLATE_OK);

    assert(mechdeflate_invoke_v1(context, empty, empty, &result).class_code == MECHDEFLATE_OK);
    expect_marker(&result, empty, 0);
    assert(mechdeflate_invoke_v1(context, empty, prefix, &result).class_code == MECHDEFLATE_OK);
    expect_marker(&result, prefix, 0);
    assert(mechdeflate_invoke_v1(context, long_loan, prefix, &result).class_code == MECHDEFLATE_OK);
    expect_marker(&result, prefix, 1);

    const mechdeflate_loan_v1 previous = mechdeflate_result_view_v1(&result);
    expect_denial(context, over_work, previous, &result, MECHDEFLATE_WORK_LIMIT);
    expect_denial(context, long_loan, large_prefix, &result, MECHDEFLATE_NATIVE);
    assert(memcmp(prefix.data, (uint8_t[]){4, 0, 9}, prefix.len) == 0);
    assert(memcmp(large_prefix.data, prefix.data, prefix.len) == 0);
    for (size_t i = 0; i < sizeof zeroes; ++i) {
        assert(zeroes[i] == 0);
    }

    /* The previous result is borrowed as both inputs for the affordable retry. */
    assert(mechdeflate_invoke_v1(context, previous, previous, &result).class_code == MECHDEFLATE_OK);
    const uint8_t previous_bytes[] = {4, 0, 9, 1};
    const mechdeflate_loan_v1 saved = {previous_bytes, sizeof previous_bytes, sizeof previous_bytes};
    expect_marker(&result, saved, 1);
    assert(mechdeflate_result_release_v1(&result).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_result_view_v1(&result).len == 0);
    mechdeflate_context_destroy_v1(context);
    puts("C11 empty, zero input above sample cap, borrowed prefix, denial, alias retry, and release passed");
}
