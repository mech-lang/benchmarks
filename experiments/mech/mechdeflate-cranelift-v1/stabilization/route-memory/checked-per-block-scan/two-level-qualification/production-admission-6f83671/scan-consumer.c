#include "scan_work.h"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

typedef scan_work_context_v1 Context;
typedef scan_work_result_v1 Result;
typedef scan_work_loan_v1 Loan;
typedef scan_work_status_v1 Status;

static const uint64_t large_work = UINT64_C(1) << 62;
static const uint64_t large_backing = UINT64_C(1) << 27;

static Context *context(uint64_t work, uint64_t backing) {
    Context *ctx = NULL;
    assert(scan_work_context_create_v1(work, backing, UINT64_C(1) << 22, &ctx).class_code == SCAN_WORK_OK);
    assert(ctx != NULL);
    return ctx;
}

static Loan diagnostic(Context *ctx, Result *result, Loan input, Loan prefix) {
    const size_t length = prefix.len;
    const uint8_t marker = input.data[input.len - 1];
    uint8_t retained[16];
    assert(length <= sizeof retained);
    if (length) memcpy(retained, prefix.data, length);
    assert(scan_work_invoke_v1(ctx, input, prefix, result).class_code == SCAN_WORK_OK);
    const Loan actual = scan_work_result_view_v1(result);
    assert(actual.len == length + 1 && actual.len <= actual.capacity);
    assert(!length || memcmp(actual.data, retained, length) == 0);
    assert(actual.data[length] == marker);
    return actual;
}

static void unchanged(const Result *result, Loan prior) {
    const Loan actual = scan_work_result_view_v1(result);
    assert(actual.data == prior.data && actual.len == prior.len && actual.capacity == prior.capacity);
}

static int backing_denied(Status status) {
    return status.class_code == SCAN_WORK_ALLOCATION || status.class_code == SCAN_WORK_NATIVE;
}

static uint64_t limit(Loan input, Loan prefix, int by_work) {
    Result result;
    assert(scan_work_result_init_v1(&result).class_code == SCAN_WORK_OK);
    uint64_t low = 0, high = by_work ? large_work : large_backing;
    while (high - low > 1) {
        const uint64_t mid = low + (high - low) / 2;
        Context *ctx = context(by_work ? mid : large_work, by_work ? large_backing : mid);
        Status status = scan_work_invoke_v1(ctx, input, prefix, &result);
        if (status.class_code == SCAN_WORK_OK) {
            high = mid;
        } else {
            assert(by_work ? status.class_code == SCAN_WORK_WORK_LIMIT : backing_denied(status));
            assert(scan_work_result_view_v1(&result).len == 0);
            low = mid;
        }
        scan_work_context_destroy_v1(ctx);
        assert(scan_work_result_release_v1(&result).class_code == SCAN_WORK_OK);
    }
    return high;
}

int main(void) {
    uint8_t input_bytes[] = {0, 21, 42, 63, 84, 105, 126, 147, 168};
    uint8_t prefix_bytes[32] = {9, 0, 18};
    const Loan prefix = {prefix_bytes, 3, sizeof prefix_bytes};
    const Loan smaller = {input_bytes, 8, sizeof input_bytes};
    const Loan larger = {input_bytes, sizeof input_bytes, sizeof input_bytes};
    Result result;
    assert(scan_work_result_init_v1(&result).class_code == SCAN_WORK_OK);
    Context *ctx = context(large_work, large_backing);
    Loan prior = diagnostic(ctx, &result, smaller, prefix);
    diagnostic(ctx, &result, larger, prior);
    scan_work_context_destroy_v1(ctx);
    assert(scan_work_result_release_v1(&result).class_code == SCAN_WORK_OK);

    const uint64_t needed = limit(larger, prefix, 1);
    assert(needed > limit(smaller, prefix, 1));
    ctx = context(needed - 1, large_backing);
    prior = diagnostic(ctx, &result, smaller, prefix);
    const Status denied = scan_work_invoke_v1(ctx, larger, prefix, &result);
    assert(denied.class_code == SCAN_WORK_WORK_LIMIT &&
           denied.native_status == 0 && denied.native_origin == 0);
    unchanged(&result, prior);
    assert(prior.data[3] == input_bytes[7]);
    diagnostic(ctx, &result, smaller, prefix);
    scan_work_context_destroy_v1(ctx);
    assert(scan_work_result_release_v1(&result).class_code == SCAN_WORK_OK);

    const uint64_t backing = limit(larger, prefix, 0);
    ctx = context(needed, backing);
    prior = diagnostic(ctx, &result, larger, prefix);
    assert(backing_denied(scan_work_invoke_v1(ctx, larger, prefix, &result)));
    unchanged(&result, prior);
    assert(prior.data[3] == input_bytes[8]);
    assert(scan_work_result_release_v1(&result).class_code == SCAN_WORK_OK);
    diagnostic(ctx, &result, larger, prefix);
    scan_work_context_destroy_v1(ctx);
    assert(scan_work_result_release_v1(&result).class_code == SCAN_WORK_OK);

    for (size_t i = 0; i < sizeof input_bytes; ++i) assert(input_bytes[i] == 21 * i);
    const uint8_t expected_prefix[32] = {9, 0, 18};
    assert(memcmp(prefix_bytes, expected_prefix, sizeof prefix_bytes) == 0);
    printf("reduced diagnostics and owner recovery passed at work %" PRIu64 " and backing %" PRIu64 "\n",
           needed, backing);
}
