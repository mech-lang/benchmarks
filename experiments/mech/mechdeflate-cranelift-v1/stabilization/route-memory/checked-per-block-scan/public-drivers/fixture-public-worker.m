// Public C ABI timing with the archived persistent fixture wire protocol.
#import <Foundation/Foundation.h>
#include "mechdeflate.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <zlib.h>

struct fixture_public;
extern struct fixture_public *fixture_public_open(uint32_t level);
extern mechdeflate_status_v1 fixture_public_invoke(struct fixture_public *, mechdeflate_loan_v1,
                                                    mechdeflate_loan_v1, uint64_t *);
extern mechdeflate_loan_v1 fixture_public_view(const struct fixture_public *);
extern int fixture_public_release(struct fixture_public *);
extern void fixture_public_close(struct fixture_public *);

static double now_seconds(void) {
    struct timespec timestamp;
    assert(clock_gettime(CLOCK_MONOTONIC_RAW, &timestamp) == 0);
    return (double)timestamp.tv_sec + (double)timestamp.tv_nsec * 1e-9;
}

static id read_json(NSString *path) {
    NSData *bytes = [NSData dataWithContentsOfFile:path];
    assert(bytes != nil);
    id value = [NSJSONSerialization JSONObjectWithData:bytes options:0 error:NULL];
    assert(value != nil);
    return value;
}

static void verify_inflate(mechdeflate_loan_v1 view, size_t prefix_len, NSData *input,
                           uint8_t *decoded) {
    z_stream stream = {0};
    assert(view.len > prefix_len && view.len - prefix_len <= UINT_MAX);
    assert(input.length < UINT_MAX);
    stream.next_in = (Bytef *)(view.data + prefix_len);
    stream.avail_in = (uInt)(view.len - prefix_len);
    stream.next_out = decoded;
    stream.avail_out = (uInt)(input.length + 1);
    assert(inflateInit2(&stream, -MAX_WBITS) == Z_OK);
    assert(inflate(&stream, Z_FINISH) == Z_STREAM_END);
    assert(stream.total_out == input.length && stream.avail_in == 0);
    assert(input.length == 0 || memcmp(decoded, input.bytes, input.length) == 0);
    assert(inflateEnd(&stream) == Z_OK);
}

static NSDictionary *invoke(struct fixture_public *worker, NSString *name, NSData *input,
                            NSData *prefix, NSData *expected, mechdeflate_loan_v1 prepared,
                            uint8_t *decoded, size_t sample, size_t samples) {
    const mechdeflate_loan_v1 data = {input.bytes, input.length, input.length};
    uint64_t elapsed = 0;
    const mechdeflate_status_v1 status = fixture_public_invoke(worker, data, prepared, &elapsed);
    assert(status.class_code == MECHDEFLATE_OK);
    const mechdeflate_loan_v1 view = fixture_public_view(worker);
    assert(view.data && view.len > prefix.length && view.len <= view.capacity);
    assert(view.capacity == prepared.capacity && view.data != prepared.data && view.data != data.data);
    assert(view.len == expected.length && memcmp(view.data, expected.bytes, view.len) == 0);
    verify_inflate(view, prefix.length, input, decoded);
    assert(!prefix.length || memcmp(prepared.data, prefix.bytes, prefix.length) == 0);
    assert(fixture_public_release(worker) == MECHDEFLATE_OK);
    return @{
        @"case": name, @"sample": @(sample), @"warmup": @(sample == 0),
        @"profile": @(sample == samples + 1), @"seconds": @(elapsed * 1e-9),
        @"input_bytes": @(input.length), @"prefix_bytes": @(prefix.length),
        @"raw_bytes": @(view.len - prefix.length), @"capacity": @(view.capacity),
        @"exact_reference": @YES, @"independent_inflation": @YES, @"input_alias_unchanged": @YES,
        @"borrowed_output_alias_unchanged": @YES,
        @"boundary": @"one public mechdeflate_invoke_v1 call with prepared borrowed arguments"
    };
}

static void run(NSDictionary *row, size_t samples, uint32_t level) {
    NSString *name = row[@"name"];
    NSData *input = [NSData dataWithContentsOfFile:row[@"input"]];
    NSData *prefix = [NSData dataWithContentsOfFile:row[@"prefix"]];
    NSData *expected = [NSData dataWithContentsOfFile:row[@"expected"]];
    assert(input && prefix && expected && input.length < UINT_MAX);
    size_t capacity = [row[@"capacity"] unsignedLongLongValue];
    assert(prefix.length <= capacity);
    uint8_t *prepared_bytes = capacity ? malloc(capacity) : NULL;
    assert(!capacity || prepared_bytes != NULL);
    if (prefix.length) memcpy(prepared_bytes, prefix.bytes, prefix.length);
    uint8_t *decoded = malloc(input.length + 1);
    assert(decoded);
    const mechdeflate_loan_v1 prepared = {prepared_bytes, prefix.length, capacity};
    struct fixture_public *worker = fixture_public_open(level);
    assert(worker);
    printf("CASE_READY\t%s\n", name.UTF8String);
    assert(fflush(stdout) == 0);
    size_t sample = 0;
    while (sample < samples + 2) {
        int command = getchar();
        if (command == 'W') {
            double start = now_seconds();
            size_t calls = 0;
            while (now_seconds() - start < 0.2) {
                @autoreleasepool {
                    invoke(worker, name, input, prefix, expected, prepared, decoded, SIZE_MAX, samples);
                }
                ++calls;
            }
            printf("WARMUP_DONE\t%s\t%zu\t%.9f\n", name.UTF8String, calls, now_seconds() - start);
        } else {
            assert(command == 'N');
            NSDictionary *observation =
                invoke(worker, name, input, prefix, expected, prepared, decoded, sample, samples);
            NSData *encoded = [NSJSONSerialization dataWithJSONObject:observation options:0 error:NULL];
            assert(encoded && fwrite(encoded.bytes, 1, encoded.length, stdout) == encoded.length);
            assert(putchar('\n') != EOF);
            ++sample;
        }
        assert(fflush(stdout) == 0);
    }
    fixture_public_close(worker);
    free(prepared_bytes);
    free(decoded);
    printf("CASE_DONE\t%s\n", name.UTF8String);
    assert(fflush(stdout) == 0);
}

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(argc == 3);
        NSDictionary *binding = read_json(@(argv[1]));
        assert([binding[@"symbol"] isEqualToString:@"mechdeflate_invoke_v1"]);
        const uint32_t level = binding[@"level"] ? [binding[@"level"] unsignedIntValue] : 12;
        assert(level == 6 || level == 12);
        NSArray *cases = read_json(@(argv[2]));
        puts("SESSION_READY");
        assert(fflush(stdout) == 0);
        char line[128];
        while (fgets(line, sizeof line, stdin)) {
            if (strcmp(line, "Q\n") == 0) {
                fputs("CLEANUP public_result_and_context_released=1\n", stderr);
                return 0;
            }
            size_t index, samples;
            char trailing;
            assert(sscanf(line, "C\t%zu\t%zu%c", &index, &samples, &trailing) == 3);
            assert(trailing == '\n' && index < cases.count && samples <= SIZE_MAX - 2);
            @autoreleasepool {
                run(cases[index], samples, level);
            }
        }
    }
    return 1;
}
