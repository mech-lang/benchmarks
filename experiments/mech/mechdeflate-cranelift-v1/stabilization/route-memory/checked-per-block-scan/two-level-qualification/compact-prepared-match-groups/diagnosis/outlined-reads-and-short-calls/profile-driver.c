#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "fixture-public-abi.h"

static mechdeflate_loan_v1 read_file(const char *path, size_t capacity) {
    FILE *file = fopen(path, "rb");
    assert(file && !fseek(file, 0, SEEK_END));
    const long length = ftell(file);
    assert(length >= 0);
    rewind(file);
    if (capacity < (size_t)length) {
        capacity = (size_t)length;
    }
    unsigned char *bytes = malloc(capacity ? capacity : 1);
    assert(bytes && fread(bytes, 1, (size_t)length, file) == (size_t)length);
    assert(!fclose(file));
    return (mechdeflate_loan_v1){bytes, (size_t)length, capacity};
}

static uint64_t monotonic_ns(void) {
    struct timespec now;
    assert(!clock_gettime(CLOCK_MONOTONIC_RAW, &now));
    return (uint64_t)now.tv_sec * UINT64_C(1000000000) + now.tv_nsec;
}

int main(int argc, char **argv) {
    assert(argc == 7);
    unsigned level = (unsigned)atoi(argv[1]);
    mechdeflate_loan_v1 input = read_file(argv[2], 0);
    mechdeflate_loan_v1 prefix = read_file(argv[3], strtoull(argv[4], NULL, 10));
    mechdeflate_loan_v1 expected = read_file(argv[5], 0);
    struct fixture_public *worker = fixture_public_open(level);
    assert(worker && expected.len);
    uint64_t elapsed;
    assert(!fixture_public_invoke(worker, input, prefix, &elapsed).class_code);
    mechdeflate_loan_v1 result = fixture_public_view(worker);
    assert(result.len == expected.len && !memcmp(result.data, expected.data, expected.len));
    assert(!fixture_public_release(worker));

    puts("READY");
    fflush(stdout);
    assert(getchar() == 'N');
    const uint64_t end = monotonic_ns() + strtoull(argv[6], NULL, 10);
    size_t calls = 0;
    do {
        assert(!fixture_public_invoke(worker, input, prefix, &elapsed).class_code);
        result = fixture_public_view(worker);
        assert(result.len == expected.len);
        assert(!fixture_public_release(worker));
        calls += 1;
    } while (monotonic_ns() < end);
    printf("%zu\n", calls);
    fixture_public_close(worker);
    free((void *)expected.data);
    free((void *)prefix.data);
    free((void *)input.data);
    return 0;
}
