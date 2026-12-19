// One untimed compression. The diagnostic runtime prints its counters after joining.
#include "mechdeflate.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static void check(const char *op, mechdeflate_status_v1 status) {
    if (status.class_code) {
        fprintf(stderr, "%s failed %llu %llu %llu\n", op, status.class_code,
                status.native_status, status.native_origin);
        exit(3);
    }
}

int main(void) {
    uint32_t packet[2];
    if (fread(packet, sizeof packet, 1, stdin) != 1 || !packet[0] || packet[1] < packet[0]) return 1;
    uint8_t *input = malloc(packet[0]), *prefix = malloc(packet[1]);
    if (!input || !prefix || fread(input, 1, packet[0], stdin) != packet[0]) return 2;
    mechdeflate_context_v1 *ctx = NULL;
    mechdeflate_result_v1 slot;
    check("create", mechdeflate_context_create_level_v1(6, UINT64_MAX, 1ull<<30, 1ull<<20, &ctx));
    check("init", mechdeflate_result_init_v1(&slot));
    check("invoke", mechdeflate_invoke_v1(ctx, (mechdeflate_loan_v1){input,packet[0],packet[0]},
                              (mechdeflate_loan_v1){prefix,0,packet[1]}, &slot));
    mechdeflate_loan_v1 out = mechdeflate_result_view_v1(&slot);
    if (!out.data || out.len > out.capacity || fwrite(out.data, 1, out.len, stdout) != out.len) return 4;
    if (mechdeflate_result_release_v1(&slot).class_code) return 5;
    mechdeflate_context_destroy_v1(ctx);
    free(input);
    free(prefix);
    return 0;
}
