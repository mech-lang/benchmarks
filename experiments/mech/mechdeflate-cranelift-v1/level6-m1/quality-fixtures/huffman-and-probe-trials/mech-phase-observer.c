#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

struct bytes {
    uint8_t *data;
    size_t length;
    size_t capacity;
};

extern void fixture_prepare(size_t input_length, size_t prefix_length, size_t prefix_capacity);
extern int fixture_encode(const struct bytes *input, const struct bytes *prefix, struct bytes *output);
extern void deploy_release(struct bytes *output);

static struct bytes read_bytes(const char *path, size_t capacity) {
    FILE *file = fopen(path, "rb");
    if (!file || fseek(file, 0, SEEK_END) != 0) exit(2);
    long size = ftell(file);
    if (size < 0 || fseek(file, 0, SEEK_SET) != 0) exit(2);
    size_t length = (size_t)size;
    if (capacity < length) capacity = length;
    uint8_t *data = malloc(capacity ? capacity : 1);
    if (!data || fread(data, 1, length, file) != length || fclose(file) != 0) exit(2);
    return (struct bytes){data, length, capacity};
}

static uint64_t now_ns(void) {
    struct timespec clock;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &clock) != 0) exit(3);
    return (uint64_t)clock.tv_sec * UINT64_C(1000000000) + (uint64_t)clock.tv_nsec;
}

static uint64_t previous_stamp;
static uint64_t amounts[7];
static uint64_t counts[7];

uint64_t mech_compact_phase_observe(uint64_t context, uint64_t site, uint64_t selected) {
    (void)context;
    (void)selected;
    if (previous_stamp == 0) return 0;
    uint64_t now = now_ns();
    const uint64_t sites[] = {32453, 32465, 32616, 34090, 34360, 36562};
    site ^= UINT64_C(1) << 49;
    for (size_t index = 0; index < sizeof sites / sizeof *sites; ++index) {
        if (sites[index] == site) {
            amounts[index] += now - previous_stamp;
            counts[index]++;
            previous_stamp = now;
            return 0;
        }
    }
    exit(7);
}

static void check(int status, const struct bytes *output, const struct bytes *prefix) {
    if (status != 0 || output->data == NULL || output->length <= prefix->length ||
        output->length > output->capacity || output->data == prefix->data) {
        fprintf(stderr, "encoder failed: %d, output length %zu, capacity %zu\n",
                status, output->length, output->capacity);
        exit(4);
    }
}

int main(int argc, char **argv) {
    if (argc != 4 && (argc != 5 || strcmp(argv[4], "--verify") != 0)) return 1;
    char *end;
    unsigned long capacity = strtoul(argv[3], &end, 10);
    if (!*argv[3] || *end) return 1;
    struct bytes input = read_bytes(argv[1], 0);
    struct bytes prefix = read_bytes(argv[2], capacity);
    fixture_prepare(input.length, prefix.length, prefix.capacity);
    if (argc == 5) {
        struct bytes original_input = read_bytes(argv[1], 0);
        struct bytes original_prefix = read_bytes(argv[2], 0);
        struct bytes output = {0};
        int status = fixture_encode(&input, &prefix, &output);
        check(status, &output, &prefix);
        if (memcmp(input.data, original_input.data, input.length) ||
            memcmp(prefix.data, original_prefix.data, prefix.length) ||
            memcmp(output.data, prefix.data, prefix.length) || output.data == input.data) return 5;
        if (fwrite(output.data, 1, output.length, stdout) != output.length) return 5;
        deploy_release(&output);
        free(original_input.data);
        free(original_prefix.data);
    } else {
        if (puts("READY") < 0 || fflush(stdout)) return 6;
        unsigned calls;
        while (scanf("%u", &calls) == 1 && calls != 0) {
            uint64_t nanoseconds = 0;
            size_t length = 0;
            memset(amounts, 0, sizeof amounts);
            memset(counts, 0, sizeof counts);
            for (unsigned i = 0; i < calls; ++i) {
                struct bytes output = {0};
                uint64_t start = now_ns();
                previous_stamp = start;
                int status = fixture_encode(&input, &prefix, &output);
                uint64_t stop = now_ns();
                nanoseconds += stop - start;
                amounts[6] += stop - previous_stamp;
                counts[6]++;
                previous_stamp = 0;
                check(status, &output, &prefix);
                if (i && length != output.length) return 5;
                length = output.length;
                deploy_release(&output);
            }
            for (size_t index = 0; index < sizeof counts / sizeof *counts; ++index)
                fprintf(stderr, "%zu %llu %llu\n", index,
                        (unsigned long long)counts[index], (unsigned long long)amounts[index]);
            if (printf("%" PRIu64 "\t%zu\n", nanoseconds, length) < 0 || fflush(stdout)) return 6;
        }
    }
    free(input.data);
    free(prefix.data);
    return fflush(stdout) != 0;
}
