#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "alphabet_phase_witness.h"

static void check(alphabet_phase_witness_context_v1 *context,
                  alphabet_phase_witness_result_v1 *result,
                  alphabet_phase_witness_loan_v1 input, uint8_t count) {
    const uint8_t prefix[] = {42, 0, 17};
    alphabet_phase_witness_loan_v1 loan = {prefix, sizeof prefix, sizeof prefix};
    assert(alphabet_phase_witness_invoke_v1(context, input, loan, result).class_code ==
           ALPHABET_PHASE_WITNESS_OK);
    alphabet_phase_witness_loan_v1 rendered = alphabet_phase_witness_result_view_v1(result);
    assert(rendered.len == sizeof prefix + 1);
    assert(memcmp(rendered.data, prefix, sizeof prefix) == 0);
    assert(rendered.data[sizeof prefix] == count);
    assert(alphabet_phase_witness_result_release_v1(result).class_code == ALPHABET_PHASE_WITNESS_OK);
}

int main(void) {
    alphabet_phase_witness_context_v1 *context = NULL;
    alphabet_phase_witness_result_v1 result;
    assert(alphabet_phase_witness_context_create_v1(UINT64_C(1) << 32, UINT64_C(1) << 25,
           UINT64_C(1) << 20, &context).class_code == ALPHABET_PHASE_WITNESS_OK);
    assert(alphabet_phase_witness_result_init_v1(&result).class_code == ALPHABET_PHASE_WITNESS_OK);
    const uint8_t bytes[] = {0, 255};
    alphabet_phase_witness_loan_v1 empty = {NULL, 0, 0};
    alphabet_phase_witness_loan_v1 input = {bytes, sizeof bytes, sizeof bytes};
    check(context, &result, empty, 0);
    check(context, &result, input, 3);
    alphabet_phase_witness_context_destroy_v1(context);
    puts("Alphabet witness returned 0 for empty input and 3 for nonempty input");
    return 0;
}
