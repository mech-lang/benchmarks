// Mix calls via the original external symbols with ordinary header calls.
// A volatile function pointer forces dispatch to the linked definition.
#include "mechdeflate.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef mechdeflate_status_v1 Status;
typedef mechdeflate_result_v1 Result;
typedef mechdeflate_context_v1 Context;
typedef mechdeflate_loan_v1 Loan;

static Status (*volatile init_external)(Result *) = mechdeflate_result_init_v1;
static Loan (*volatile view_external)(const Result *) = mechdeflate_result_view_v1;
static Status (*volatile invoke_external)(const Context *, Loan, Loan, Result *) =
    mechdeflate_invoke_v1;

static Loan views(const Result *slot) {
    Loan a = mechdeflate_result_view_v1(slot);
    Loan b = view_external(slot);
    assert(a.data == b.data && a.capacity == b.capacity && a.len == b.len);
    return a;
}

int main(void) {
    uint8_t bytes[2048] = {9, 4, 1, 5}, seed[64] = {0xaa, 0x02, 0x86};
    Result slot;
    assert(init_external(NULL).class_code == MECHDEFLATE_ARGUMENT);
    assert(mechdeflate_result_init_v1(NULL).class_code == MECHDEFLATE_ARGUMENT);
    assert(!views(NULL).data);
    for (unsigned level = 6; level <= 12; level += 6) {
        for (unsigned order = 0; order < 4; ++order) {
            memset(&slot, 0x55, sizeof slot);
            Context *ctx = NULL;
            assert(!mechdeflate_context_create_level_v1(level, UINT64_MAX,
                UINT64_C(1) << 30, UINT64_C(1) << 21, &ctx).class_code);
            Status start = order & 1 ? init_external(&slot) : mechdeflate_result_init_v1(&slot);
            assert(!start.class_code && !views(&slot).data);
            Loan input = {bytes, 3, sizeof bytes}, prefix = {seed, 3, sizeof seed};
            Status first = order & 2 ? invoke_external(ctx, input, prefix, &slot)
                                      : mechdeflate_invoke_v1(ctx, input, prefix, &slot);
            assert(!first.class_code);
            Loan a = views(&slot);
            assert(a.len > prefix.len && a.len <= sizeof seed && !memcmp(a.data, seed, prefix.len));
            uint8_t saved[sizeof seed];
            memcpy(saved, a.data, a.len);
            input.len = sizeof bytes;
            Status second = order & 2 ? mechdeflate_invoke_v1(ctx, input, a, &slot)
                                       : invoke_external(ctx, input, a, &slot);
            assert(!second.class_code);
            mechdeflate_context_destroy_v1(ctx);
            Loan b = views(&slot);
            assert(b.len > a.len && !memcmp(b.data, saved, a.len));
            assert(!mechdeflate_result_release_v1(&slot).class_code);
            assert(!views(&slot).data);
            assert(!mechdeflate_result_release_v1(&slot).class_code);
        }
    }
    puts("External and header calls agreed on empty, leased, replaced and released results.");
}
