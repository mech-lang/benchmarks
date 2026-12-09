#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "mechdeflate.h"

static uint64_t now_ns(void) {
    struct timespec timestamp;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &timestamp) != 0) {
        exit(3);
    }
    return (uint64_t)timestamp.tv_sec * UINT64_C(1000000000) + (uint64_t)timestamp.tv_nsec;
}

static int encode(mechdeflate_context_v1 *context, const uint8_t *input,
                  size_t length, int emit_stream) {
    const mechdeflate_loan_v1 prepared = {input, length, length};
    const mechdeflate_loan_v1 empty = {NULL, 0, 0};
    mechdeflate_result_v1 result;
    if (mechdeflate_result_init_v1(&result).class_code != MECHDEFLATE_OK) {
        return 4;
    }
    uint64_t start = now_ns();
    mechdeflate_status_v1 status = mechdeflate_invoke_v1(context, prepared, empty, &result);
    uint64_t elapsed = now_ns() - start;
    const mechdeflate_loan_v1 output = mechdeflate_result_view_v1(&result);
    if (status.class_code != MECHDEFLATE_OK || !output.data || !output.len ||
        output.len > output.capacity) {
        fprintf(stderr, "public encoder failed with status %" PRIu64 " at %" PRIu64 "\n",
                (uint64_t)status.class_code, status.native_origin);
        mechdeflate_result_release_v1(&result);
        return 4;
    }
    int failed;
    if (emit_stream) {
        failed = fwrite(output.data, 1, output.len, stdout) != output.len;
    } else {
        failed = printf("%" PRIu64 "\t%zu\n", elapsed, output.len) < 0;
    }
    if (mechdeflate_result_release_v1(&result).class_code != MECHDEFLATE_OK) {
        return 5;
    }
    return failed || fflush(stdout) != 0 ? 5 : 0;
}

int main(int argc, char **argv) {
    const int emit_stream = argc == 3 && strcmp(argv[2], "--verify") == 0;
    if (argc != 2 && !emit_stream) {
        return 1;
    }
    const char *selected = getenv("MECHDEFLATE_LEVEL");
    uint32_t level = 12;
    if (selected && strcmp(selected, "6") == 0) {
        level = 6;
    } else if (selected && strcmp(selected, "12") != 0) {
        fprintf(stderr, "MECHDEFLATE_LEVEL must be 6 or 12\n");
        return 1;
    }
    FILE *file = fopen(argv[1], "rb");
    if (!file || fseek(file, 0, SEEK_END) != 0) {
        return 2;
    }
    long size = ftell(file);
    if (size <= 0 || fseek(file, 0, SEEK_SET) != 0) {
        return 2;
    }
    size_t length = (size_t)size;
    uint8_t *input = malloc(length);
    if (!input || fread(input, 1, length, file) != length || fclose(file) != 0) {
        return 2;
    }
    mechdeflate_context_v1 *context = NULL;
    if (mechdeflate_context_create_level_v1(level, UINT64_C(1) << 54, UINT64_C(1) << 30,
                                     UINT64_C(1) << 20, &context).class_code != MECHDEFLATE_OK) {
        free(input);
        return 4;
    }
    int status = 0;
    if (emit_stream) {
        status = encode(context, input, length, 1);
    } else {
        if (puts("READY") < 0 || fflush(stdout) != 0) {
            return 5;
        }
        int command;
        while ((command = getchar()) == 'N') {
            status = encode(context, input, length, 0);
            if (status != 0) {
                break;
            }
        }
        if (!status && command != 'Q') {
            status = 6;
        }
    }
    mechdeflate_context_destroy_v1(context);
    free(input);
    return status;
}
