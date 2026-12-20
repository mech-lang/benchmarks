// Exercise every mixture of direct header calls and original library symbols.
// The caller never reads the private storage.
#include "mechdeflate.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef mechdeflate_context_v1 Context;
typedef mechdeflate_result_v1 Result;
typedef mechdeflate_status_v1 Status;
typedef mechdeflate_loan_v1 Loan;
static Status (*volatile init_fn)(Result *) = mechdeflate_result_init_v1;
static Status (*volatile invoke_fn)(const Context *, Loan, Loan, Result *) = mechdeflate_invoke_v1;
static Status (*volatile release_fn)(Result *) = mechdeflate_result_release_v1;
static Loan (*volatile view_fn)(const Result *) = mechdeflate_result_view_v1;

static void ok(Status status) {
    assert(status.class_code == MECHDEFLATE_OK && !status.native_status && !status.native_origin);
}

static Context *make_context(unsigned level, uint64_t work) {
    Context *ctx = NULL;
    ok(mechdeflate_context_create_level_v1(level, work, UINT64_C(1) << 29,
                                         UINT64_C(1) << 21, &ctx));
    return ctx;
}

static Loan both_views(const Result *r) {
    Loan a = view_fn(r);
    Loan b = mechdeflate_result_view_v1(r);
    assert(a.data == b.data && a.len == b.len && a.capacity == b.capacity);
    return a;
}

static void run(unsigned level, unsigned order) {
    Context *ctx = make_context(level, UINT64_MAX);
    Context *limited = make_context(level, 1);
    Result first, second;
    uint8_t src[7] = {9, 4, 3, 8, 2, 6, 1}, seed[64] = {1, 2, 3}, copy[64];
    Loan input = {src, order % (sizeof src + 1), sizeof src};
    Loan prefix = {seed, 3, sizeof seed};
    ok((order & 1) ? init_fn(&first) : mechdeflate_result_init_v1(&first));
    ok(init_fn(&second));
    assert(!both_views(&first).data && !both_views(&second).data);
    ok((order & 2) ? invoke_fn(ctx, input, prefix, &first)
                    : mechdeflate_invoke_v1(ctx, input, prefix, &first));
    Loan a = both_views(&first);
    assert(a.data && a.len > prefix.len && a.len <= a.capacity && a.capacity <= sizeof copy);
    memcpy(copy, a.data, a.len);
    // Keeping the first lease live forces a separate output for the second slot.
    ok((order & 4) ? invoke_fn(ctx, input, prefix, &second)
                    : mechdeflate_invoke_v1(ctx, input, prefix, &second));
    Loan b = both_views(&second);
    assert(b.data != a.data && b.len == a.len && !memcmp(copy, b.data, a.len));
    Status denied = (order & 8) ? invoke_fn(limited, input, prefix, &first)
                                : mechdeflate_invoke_v1(limited, input, prefix, &first);
    assert(denied.class_code == MECHDEFLATE_WORK_LIMIT);
    assert(both_views(&first).data == a.data && !memcmp(copy, a.data, a.len));
    ok((order & 16) ? release_fn(&first) : mechdeflate_result_release_v1(&first));
    assert(!both_views(&first).data);
    // Replace an owned result by a lease and return it through either ABI.
    ok((order & 32) ? invoke_fn(ctx, input, prefix, &second)
                     : mechdeflate_invoke_v1(ctx, input, prefix, &second));
    Loan c = both_views(&second);
    assert(c.data && c.len == a.len && !memcmp(copy, c.data, c.len));
    if (order & 64) {
        // The leased view supplies its own replacement prefix.
        ok((order & 2) ? mechdeflate_invoke_v1(ctx, input, c, &second)
                        : invoke_fn(ctx, input, c, &second));
        assert(both_views(&second).len > c.len);
    }
    mechdeflate_context_destroy_v1(limited);
    mechdeflate_context_destroy_v1(ctx);
    assert(!memcmp(both_views(&second).data, copy, a.len));
    ok((order & 128) ? release_fn(&second) : mechdeflate_result_release_v1(&second));
    assert(!both_views(&second).data);
    ok(release_fn(&second));
    ok(mechdeflate_result_release_v1(&first));
}

int main(void) {
    for (unsigned level = 6; level <= 12; level += 6) {
        for (unsigned order = 0; order < 256; ++order) run(level, order);
        printf("Level %u passed 256 call combinations, retained denials and last-owner release.\n", level);
    }
}
