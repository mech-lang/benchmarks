// Differential check for scalar append projections and the ordinary checked entry.
#include "mechdeflate.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef mechdeflate_context_v1 Context;
typedef mechdeflate_result_v1 Slot;
typedef mechdeflate_loan_v1 Loan;

static Context *create(unsigned level, uint64_t work, uint64_t memory, uint64_t stack) {
    Context *c = NULL;
    assert(!mechdeflate_context_create_level_v1(level, work, memory, stack, &c).class_code);
    return c;
}

static void run(unsigned level) {
    uint8_t bytes[96], prefix[192];
    for (unsigned i = 0; i < sizeof prefix; ++i) prefix[i] = (uint8_t)(97*i + 9);
    Slot actual, control;
    assert(!mechdeflate_result_init_v1(&actual).class_code);
    assert(!mechdeflate_result_init_v1(&control).class_code);
    Context *normal = create(level, UINT64_MAX, 1u << 29, 1u << 21);
    Context *work = create(level, 1, 1u << 29, 1u << 21);
    Context *stack = create(level, UINT64_MAX, 1u << 29, 1);
    Context *memory = create(level, UINT64_MAX, 1, 1u << 21);
    Context *limited[] = {work, stack, memory};
    size_t pairs = 0;
    for (size_t n = 0; n <= sizeof bytes; ++n) {
        for (size_t used = 0; used <= 48; used += 3) {
            for (size_t j = 0; j < n; ++j) bytes[j] = (uint8_t)(j * 43 + 83 * used + j * n);
            Loan input = {bytes, n, sizeof bytes};
            // A full borrowed prefix leaves no spare byte for the projected writes.
            assert(!mechdeflate_invoke_v1(normal, input, (Loan){prefix, used, used}, &control).class_code);
            Loan ref = mechdeflate_result_view_v1(&control);
            size_t caps[] = {ref.len - 1, ref.len, 64, 65, sizeof prefix};
            for (size_t i = 0; i < sizeof caps / sizeof caps[0]; ++i) {
                if (caps[i] < used || caps[i] > sizeof prefix) continue;
                const Loan pre = {prefix, used, caps[i]};
                assert(!mechdeflate_invoke_v1(normal, input, pre, &actual).class_code);
                Loan view = mechdeflate_result_view_v1(&actual);
                assert(view.len == ref.len && view.len <= view.capacity);
                assert(!memcmp(view.data, ref.data, ref.len));
                for (size_t j = 0; j < 3; ++j) {
                    uint64_t code = mechdeflate_invoke_v1(limited[j], input, pre, &actual).class_code;
                    assert(code == (j == 0 ? MECHDEFLATE_WORK_LIMIT :
                                    j == 1 ? MECHDEFLATE_STACK_LIMIT : MECHDEFLATE_ALLOCATION));
                    Loan held = mechdeflate_result_view_v1(&actual);
                    assert(held.data == view.data && held.capacity == view.capacity);
                    assert(held.len == ref.len && !memcmp(held.data, ref.data, ref.len));
                }
                assert(!mechdeflate_result_release_v1(&actual).class_code);
                ++pairs;
            }
        }
    }
    mechdeflate_context_destroy_v1(normal);
    for (size_t i = 0; i < 3; ++i) mechdeflate_context_destroy_v1(limited[i]);
    assert(!mechdeflate_result_release_v1(&control).class_code);
    printf("level %u passed %zu differential capacity pairs and %zu preserved denials\n",
           level, pairs, pairs * 3);
}
int main(void) { run(6); run(12); }
