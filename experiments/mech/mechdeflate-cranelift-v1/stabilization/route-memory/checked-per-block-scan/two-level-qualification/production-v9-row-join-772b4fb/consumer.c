#include "production_row_join.h"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

typedef production_row_join_context_v1 Context;
typedef production_row_join_result_v1 Result;
typedef production_row_join_loan_v1 Loan;
typedef production_row_join_status_v1 Status;

extern const struct {
    uint8_t magic[16];
    uint64_t version, size;
    const uint8_t *contract;
    uint64_t length;
    const void *digest;
    const void *entry;
} mech_compact_production_row_join_v2;

static uint64_t word(const uint8_t *p) {
    uint64_t value = 0;
    for (unsigned i = 0; i < 8; ++i) {
        value |= (uint64_t)p[i] << (8 * i);
    }
    return value;
}

static uint64_t work(size_t input, size_t prefix) {
    const uint8_t *bytes = mech_compact_production_row_join_v2.contract;
    const uint64_t count = word(bytes + 136), root = word(bytes + 144);
    assert(memcmp(bytes, "MCCTRT09", 8) == 0 && word(bytes + 64) == 9);
    assert(count > 0 && count <= 2048 && root == count - 1);
    assert(mech_compact_production_row_join_v2.length == 160 + count * 24 + 3 * 56);
    const size_t ports[] = {prefix, input};
    uint64_t values[2048];
    for (uint64_t i = 0; i < count; ++i) {
        const uint8_t *node = bytes + 160 + 24 * i;
        const uint64_t op = word(node), lhs = word(node + 8), rhs = word(node + 16);
        if (op == 0) {
            values[i] = lhs;
        } else if (op == 1) {
            assert(lhs < 2 && rhs == 5);
            values[i] = ports[lhs];
        } else {
            assert(lhs < i && rhs < i && op >= 2 && op <= 5);
            const uint64_t a = values[lhs], b = values[rhs];
            switch (op) {
            case 2: values[i] = a + b; break;
            case 3: values[i] = a * b; break;
            case 4: values[i] = a < b ? a : b; break;
            case 5: values[i] = a > b ? a : b; break;
            }
        }
    }
    return word(bytes + 112) + values[root];
}

static Context *make(uint64_t budget, uint64_t backing) {
    Context *ctx = NULL;
    assert(production_row_join_context_create_v1(budget, backing, 1 << 20, &ctx).class_code == 0);
    assert(ctx);
    return ctx;
}

static Loan check(Context *ctx, Result *result, Loan input, Loan prefix) {
    assert(production_row_join_invoke_v1(ctx, input, prefix, result).class_code == 0);
    const Loan output = production_row_join_result_view_v1(result);
    assert(output.len == input.len + prefix.len && output.capacity >= output.len);
    assert(!prefix.len || memcmp(output.data, prefix.data, prefix.len) == 0);
    assert(!input.len || memcmp(output.data + prefix.len, input.data, input.len) == 0);
    return output;
}

static void unchanged(const Result *result, Loan prior) {
    Loan output = production_row_join_result_view_v1(result);
    assert(output.data == prior.data && output.len == prior.len && output.capacity == prior.capacity);
}

int main(void) {
    uint8_t prefix_bytes[32] = {51, 0, 71};
    uint8_t input_bytes[128];
    memset(input_bytes, 91, sizeof input_bytes);
    const Loan prefix = {prefix_bytes, 3, sizeof prefix_bytes}, input = {input_bytes, 96, sizeof input_bytes};
    const Loan empty = {0};
    const uint64_t needed = work(input.len, prefix.len);
    assert(needed > work(0, prefix.len));

    Result result;
    assert(production_row_join_result_init_v1(&result).class_code == 0);
    Context *ctx = make(needed, 1 << 20);
    Loan prior = check(ctx, &result, input, prefix);
    assert(prior.data != prefix.data && prior.data != input.data);
    const uint8_t prefix_snapshot[3] = {51, 0, 71};
    assert(memcmp(prefix_bytes, prefix_snapshot, sizeof prefix_snapshot) == 0);
    for (size_t i = 0; i < sizeof input_bytes; ++i) assert(input_bytes[i] == 91);
    uint8_t prior_copy[99];
    assert(prior.len == sizeof prior_copy);
    memcpy(prior_copy, prior.data, prior.len);
    assert(production_row_join_invoke_v1(ctx, empty, prior, &result).class_code == 0);
    assert(memcmp(production_row_join_result_view_v1(&result).data, prior_copy, sizeof prior_copy) == 0);
    production_row_join_context_destroy_v1(ctx);
    assert(production_row_join_result_release_v1(&result).class_code == 0);

    ctx = make(needed - 1, 1 << 20);
    prior = check(ctx, &result, empty, prefix);
    Status denied = production_row_join_invoke_v1(ctx, input, prefix, &result);
    assert(denied.class_code == PRODUCTION_ROW_JOIN_WORK_LIMIT);
    assert(denied.native_status == 0 && denied.native_origin == 0);
    unchanged(&result, prior);
    check(ctx, &result, empty, prefix);
    production_row_join_context_destroy_v1(ctx);
    assert(production_row_join_result_release_v1(&result).class_code == 0);

    uint64_t low = 0, high = 1 << 20;
    while (high - low > 1) {
        uint64_t mid = low + (high - low) / 2;
        ctx = make(needed, mid);
        const Status trial = production_row_join_invoke_v1(ctx, input, prefix, &result);
        if (trial.class_code == 0) {
            high = mid;
        } else {
            assert(trial.class_code == PRODUCTION_ROW_JOIN_NATIVE ||
                   trial.class_code == PRODUCTION_ROW_JOIN_ALLOCATION);
            low = mid;
        }
        production_row_join_context_destroy_v1(ctx);
        assert(production_row_join_result_release_v1(&result).class_code == 0);
    }
    ctx = make(needed, high);
    prior = check(ctx, &result, input, prefix);
    denied = production_row_join_invoke_v1(ctx, input, prefix, &result);
    assert(denied.class_code == PRODUCTION_ROW_JOIN_NATIVE ||
           denied.class_code == PRODUCTION_ROW_JOIN_ALLOCATION);
    unchanged(&result, prior);
    assert(production_row_join_result_release_v1(&result).class_code == 0);
    check(ctx, &result, input, prefix);
    production_row_join_context_destroy_v1(ctx);
    assert(production_row_join_result_release_v1(&result).class_code == 0);
    printf("v9 copies and publication verified at work %" PRIu64 " and backing %" PRIu64 "\n", needed, high);
}
