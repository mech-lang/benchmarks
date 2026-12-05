#include "mechdeflate.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>

_Static_assert(sizeof(mechdeflate_result_v1) == MECHDEFLATE_RESULT_SIZE_V1, "result size");
_Static_assert(_Alignof(mechdeflate_result_v1) == MECHDEFLATE_RESULT_ALIGNMENT_V1, "result alignment");

static mechdeflate_context_v1 *context(uint64_t work, uint64_t memory) {
    mechdeflate_context_v1 *ctx = NULL;
    assert(mechdeflate_context_create_v1(work, memory, 65536, &ctx).class_code == MECHDEFLATE_OK);
    assert(ctx != NULL);
    return ctx;
}

static void inspect(mechdeflate_result_v1 *result, mechdeflate_loan_v1 data,
                    mechdeflate_loan_v1 prefix) {
    mechdeflate_loan_v1 view = mechdeflate_result_view_v1(result);
    assert(view.data != NULL);
    assert(view.len > prefix.len && view.len <= view.capacity);
    assert(view.capacity >= prefix.capacity);
    assert(view.data != data.data && view.data != prefix.data);
    if (prefix.len) assert(memcmp(view.data, prefix.data, prefix.len) == 0);
    uint8_t decoded[4096];
    z_stream z = {0};
    assert(inflateInit2(&z, -MAX_WBITS) == Z_OK);
    z.next_in = (Bytef *) (view.data + prefix.len);
    z.avail_in = (uInt) (view.len - prefix.len);
    z.next_out = decoded;
    z.avail_out = sizeof decoded;
    assert(inflate(&z, Z_FINISH) == Z_STREAM_END);
    assert(z.total_out == data.len && z.avail_in == 0);
    if (data.len) assert(memcmp(decoded, data.data, data.len) == 0);
    assert(inflateEnd(&z) == Z_OK);
}

static uint64_t exact_work(mechdeflate_loan_v1 input, mechdeflate_loan_v1 prefix) {
    uint64_t low = 0, high = 1 << 26;
    while (low + 1 < high) {
        uint64_t trial = low + (high - low) / 2;
        mechdeflate_context_v1 *ctx = context(trial, 1 << 20);
        mechdeflate_result_v1 result;
        assert(mechdeflate_result_init_v1(&result).class_code == 0);
        mechdeflate_status_v1 s = mechdeflate_invoke_v1(ctx, input, prefix, &result);
        if (s.class_code == MECHDEFLATE_OK) high = trial;
        else {
            assert(s.class_code == MECHDEFLATE_WORK_LIMIT);
            assert(mechdeflate_result_view_v1(&result).data == NULL);
            low = trial;
        }
        assert(mechdeflate_result_release_v1(&result).class_code == 0);
        mechdeflate_context_destroy_v1(ctx);
    }
    return high;
}

int main(void) {
    const mechdeflate_loan_v1 empty = {NULL, 0, 0};
    uint8_t data[1024], prefix_data[64];
    memset(data, 'A', sizeof data);
    memset(prefix_data, 0xca, sizeof prefix_data);
    memcpy(prefix_data, "prefix", 6);
    const mechdeflate_loan_v1 small = {data, 4, sizeof data};
    const mechdeflate_loan_v1 dense = {data, sizeof data, sizeof data};
    const mechdeflate_loan_v1 prefix = {prefix_data, 6, sizeof prefix_data};
    const uint64_t work = exact_work(dense, prefix);
    printf("public_exact_work=%llu\n", (unsigned long long)work);

    mechdeflate_result_v1 prior, other;
    assert(mechdeflate_result_init_v1(&prior).class_code == 0);
    assert(mechdeflate_result_init_v1(&other).class_code == 0);
    mechdeflate_context_v1 *low = context(work - 1, 1 << 20);
    assert(mechdeflate_invoke_v1(low, empty, empty, &prior).class_code == 0);
    mechdeflate_loan_v1 before_work = mechdeflate_result_view_v1(&prior);
    mechdeflate_status_v1 s = mechdeflate_invoke_v1(low, dense, prefix, &prior);
    assert(s.class_code == MECHDEFLATE_WORK_LIMIT);
    assert(mechdeflate_result_view_v1(&prior).data == before_work.data);
    inspect(&prior, empty, empty);
    assert(mechdeflate_invoke_v1(low, small, prefix, &prior).class_code == 0);
    inspect(&prior, small, prefix);
    assert(mechdeflate_result_release_v1(&prior).class_code == 0);
    mechdeflate_context_destroy_v1(low);
    puts("one unit short denied and same-context retry succeeded");

    mechdeflate_context_v1 *ctx = context(work, 1 << 16);
    assert(mechdeflate_invoke_v1(ctx, empty, empty, &prior).class_code == 0);
    inspect(&prior, empty, empty);
    assert(mechdeflate_invoke_v1(ctx, small, prefix, &prior).class_code == 0);
    inspect(&prior, small, prefix);
    mechdeflate_loan_v1 saved = mechdeflate_result_view_v1(&prior);
    uint8_t keep[128];
    assert(saved.len <= saved.capacity && saved.capacity <= sizeof keep);
    memcpy(keep, saved.data, saved.len);

    uint8_t *large = malloc(1 << 18);
    assert(large);
    memcpy(large, prefix.data, prefix.len);
    mechdeflate_loan_v1 large_loan = {large, prefix.len, 1 << 18};
    s = mechdeflate_invoke_v1(ctx, small, large_loan, &prior);
    assert(s.class_code == MECHDEFLATE_NATIVE && s.native_status == 0x19402);
    mechdeflate_loan_v1 after = mechdeflate_result_view_v1(&prior);
    assert(after.data == saved.data && after.len == saved.len && after.capacity == saved.capacity);
    assert(memcmp(after.data, keep, after.len) == 0);
    printf("backing denial status=%llu site=%llu retained_capacity=%zu\n",
           (unsigned long long)s.native_status, (unsigned long long)s.native_origin, after.capacity);
    free(large);

    assert(mechdeflate_invoke_v1(ctx, dense, prefix, &other).class_code == 0);
    inspect(&other, dense, prefix);
    assert(mechdeflate_result_view_v1(&other).data != saved.data);
    assert(memcmp(saved.data, keep, saved.len) == 0);
    assert(mechdeflate_result_release_v1(&other).class_code == 0);
    assert(mechdeflate_invoke_v1(ctx, small, saved, &prior).class_code == 0);
    mechdeflate_loan_v1 saved_copy = {keep, saved.len, saved.capacity};
    inspect(&prior, small, saved_copy);
    assert(mechdeflate_invoke_v1(ctx, (mechdeflate_loan_v1){NULL, 1, 1}, empty, &other).class_code == MECHDEFLATE_ARGUMENT);
    assert(mechdeflate_invoke_v1(ctx, (mechdeflate_loan_v1){data, 2, 1}, empty, &other).class_code == MECHDEFLATE_ARGUMENT);
    assert(mechdeflate_invoke_v1(ctx, (mechdeflate_loan_v1){(const uint8_t *)&other, 1, 1}, empty, &other).class_code == MECHDEFLATE_ARGUMENT);
    for (size_t i = 0; i < sizeof data; ++i) assert(data[i] == 'A');
    assert(memcmp(prefix_data, "prefix", 6) == 0);
    for (size_t i = 6; i < sizeof prefix_data; ++i) assert(prefix_data[i] == 0xca);
    mechdeflate_context_destroy_v1(ctx);
    inspect(&prior, small, saved_copy);
    assert(mechdeflate_result_release_v1(&prior).class_code == 0);
    assert(mechdeflate_result_view_v1(&prior).data == NULL);
    puts("independent inflation, capacity, shared prior and same-context recovery passed");
}
