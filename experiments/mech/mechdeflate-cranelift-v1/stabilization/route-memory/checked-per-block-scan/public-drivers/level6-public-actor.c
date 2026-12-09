#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "fixture-public-abi.h"

static mechdeflate_loan_v1 read_loan(const char *path, size_t capacity) {
    FILE *file = fopen(path, "rb");
    if (!file || fseek(file, 0, SEEK_END) != 0) exit(2);
    long size = ftell(file);
    if (size < 0 || fseek(file, 0, SEEK_SET) != 0) exit(2);
    size_t length = (size_t)size;
    if (capacity < length) capacity = length;
    uint8_t *data = malloc(capacity ? capacity : 1);
    if (!data || fread(data, 1, length, file) != length || fclose(file) != 0) exit(2);
    return (mechdeflate_loan_v1){data, length, capacity};
}

static mechdeflate_loan_v1 invoke(struct fixture_public *worker, mechdeflate_loan_v1 input,
                                 mechdeflate_loan_v1 prefix, uint64_t *elapsed) {
    mechdeflate_status_v1 status = fixture_public_invoke(worker, input, prefix, elapsed);
    mechdeflate_loan_v1 output = fixture_public_view(worker);
    if (status.class_code != MECHDEFLATE_OK || !output.data || output.len <= prefix.len ||
        output.len > output.capacity || output.data == prefix.data || output.data == input.data) {
        fprintf(stderr, "public Level 6 encoder failed with status %" PRIu64 " at %" PRIu64 "\n",
                (uint64_t)status.class_code, status.native_origin);
        exit(4);
    }
    return output;
}

static int verify(struct fixture_public *worker, mechdeflate_loan_v1 input,
                  mechdeflate_loan_v1 prefix, const char *input_path, const char *prefix_path) {
    mechdeflate_loan_v1 original_input = read_loan(input_path, 0);
    mechdeflate_loan_v1 original_prefix = read_loan(prefix_path, 0);
    uint64_t elapsed;
    mechdeflate_loan_v1 output = invoke(worker, input, prefix, &elapsed);
    int failed = input.len != original_input.len || prefix.len != original_prefix.len ||
                 memcmp(input.data, original_input.data, input.len) != 0 ||
                 memcmp(prefix.data, original_prefix.data, prefix.len) != 0 ||
                 memcmp(output.data, original_prefix.data, prefix.len) != 0 ||
                 fwrite(output.data, 1, output.len, stdout) != output.len;
    free((void *)original_input.data);
    free((void *)original_prefix.data);
    int release = fixture_public_release(worker);
    return failed || release != MECHDEFLATE_OK || fflush(stdout) != 0 ? 5 : 0;
}

static int serve(struct fixture_public *worker, mechdeflate_loan_v1 input,
                 mechdeflate_loan_v1 prefix) {
    if (puts("READY") < 0 || fflush(stdout) != 0) return 6;
    unsigned calls;
    while (scanf("%u", &calls) == 1) {
        if (!calls) return 0;
        uint64_t nanoseconds = 0;
        size_t length = 0;
        for (unsigned i = 0; i < calls; ++i) {
            uint64_t elapsed;
            mechdeflate_loan_v1 output = invoke(worker, input, prefix, &elapsed);
            if (UINT64_MAX - nanoseconds < elapsed || (i && length != output.len)) return 5;
            nanoseconds += elapsed;
            length = output.len;
            if (fixture_public_release(worker) != MECHDEFLATE_OK) return 5;
        }
        if (printf("%" PRIu64 "\t%zu\n", nanoseconds, length) < 0 || fflush(stdout) != 0)
            return 6;
    }
    return 6;
}

int main(int argc, char **argv) {
    const int emit = argc == 5 && strcmp(argv[4], "--verify") == 0;
    if (argc != 4 && !emit) return 1;
    char *end;
    errno = 0;
    uintmax_t capacity = strtoumax(argv[3], &end, 10);
    if (*argv[3] < '0' || *argv[3] > '9' || *end || errno || capacity > SIZE_MAX) return 1;
    mechdeflate_loan_v1 input = read_loan(argv[1], 0);
    mechdeflate_loan_v1 prefix = read_loan(argv[2], (size_t)capacity);
    struct fixture_public *worker = fixture_public_open(6);
    if (!worker) return 4;
    int status = emit ? verify(worker, input, prefix, argv[1], argv[2]) :
                        serve(worker, input, prefix);
    fixture_public_close(worker);
    free((void *)input.data);
    free((void *)prefix.data);
    return status;
}
