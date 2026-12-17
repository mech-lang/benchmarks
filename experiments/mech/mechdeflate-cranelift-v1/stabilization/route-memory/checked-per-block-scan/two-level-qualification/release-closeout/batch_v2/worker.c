/* A single hardware interval encloses an entire group of real invocations.
 * Every result stays independently owned until checked after the stop tick. */
#include <CommonCrypto/CommonDigest.h>
#include <mach/mach_time.h>
#include <assert.h>
#include <inttypes.h>
#include <limits.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>
#ifdef NDEBUG
#error "Worker checks must remain active"
#endif
#if defined(PUBLIC)
#define ROLE "archive"
#include "mechdeflate.h"
#elif defined(PEER)
#define ROLE "libdeflate"
#include "libdeflate.h"
#include "deploy.h"
#elif defined(ROC)
#define ROLE "roc"
#include "roc.c"
#elif defined(HISTORY)
#define ROLE "F"
struct result { uint8_t *data; size_t len, capacity; };
extern int run_f(const uint64_t *, uint64_t *, struct result *);
extern void release_f(struct result);
#else
#error "Select a worker"
#endif

enum { MAX_CALLS = 512 };
typedef struct {
    const uint8_t *data;
    size_t len;
} Bytes;
typedef struct {
    uint8_t *prefix;
#if defined(PUBLIC)
    mechdeflate_result_v1 owned;
    mechdeflate_status_v1 status;
#elif defined(ROC)
    RocList src, dst, out;
#elif defined(HISTORY)
    uint64_t args[12], view[6];
    struct result owned;
    int status;
#else
    uint8_t *data;
    size_t bytes;
#endif
} Slot;
static Slot slots[MAX_CALLS];
static Bytes input, prefix, expected;
static uint8_t *source, *plain;
static size_t capacity, count, body_size;
static uint64_t warm[1 << 20];
static mach_timebase_info_data_t scale;
#if defined(PUBLIC)
static mechdeflate_context_v1 *context;
#endif

static Bytes load(const char *path) {
    FILE *file = fopen(path, "rb");
    assert(file && fseek(file, 0, SEEK_END) == 0);
    long n = ftell(file);
    assert(n >= 0 && (unsigned long)n < UINT_MAX);
    rewind(file);
    uint8_t *data = malloc(n ? (size_t)n : 1);
    assert(data && fread(data, 1, n, file) == (size_t)n && fclose(file) == 0);
    return (Bytes){data, n};
}

#ifdef ROC
static RocList shared(Bytes value, size_t cap) {
    assert(cap >= value.len);
    if (!cap) return (RocList){0};
    size_t *ref = roc_alloc(sizeof(*ref) + cap, _Alignof(size_t));
    *ref = 2; /* One borrowed alias and one argument consumed by Roc. */
    memcpy(ref + 1, value.data, value.len);
    return (RocList){.elements = (uint8_t *)(ref + 1), .length = value.len,
                     .capacity_or_alloc_ptr = cap << 1};
}
#endif

static void prepare(Slot *s) {
    if (prefix.len) memcpy(s->prefix, prefix.data, prefix.len);
#if defined(PUBLIC)
    assert(mechdeflate_result_init_v1(&s->owned).class_code == MECHDEFLATE_OK);
#elif defined(ROC)
    s->src = shared(input, input.len);
    s->dst = shared(prefix, capacity);
#elif defined(HISTORY)
    const uint64_t args[] = {(uintptr_t)source, input.len, input.len, 1, input.len, 0,
                             (uintptr_t)s->prefix, prefix.len, capacity, 1, prefix.len, 0};
    memcpy(s->args, args, sizeof args);
    memset(s->view, 0, sizeof s->view);
#else
    s->data = NULL;
#endif
}

static void invoke(Slot *s) {
#if defined(PUBLIC)
    s->status = mechdeflate_invoke_v1(context,
        (mechdeflate_loan_v1){source, input.len, input.len},
        (mechdeflate_loan_v1){s->prefix, prefix.len, capacity}, &s->owned);
#elif defined(ROC)
    s->out = roc_compress(s->src, s->dst);
#elif defined(HISTORY)
    s->status = run_f(s->args, s->view, &s->owned);
#else
    struct libdeflate_compressor *c = libdeflate_alloc_compressor(12);
    assert(c);
    s->data = mi_malloc(capacity);
    assert(s->data);
    if (prefix.len) memcpy(s->data, s->prefix, prefix.len);
    s->bytes = libdeflate_deflate_compress(c, source, input.len,
                                          s->data + prefix.len, capacity - prefix.len);
    libdeflate_free_compressor(c);
#endif
}

static int disjoint(const uint8_t *a, size_t n, const uint8_t *b, size_t m) {
    uintptr_t x = (uintptr_t)a, y = (uintptr_t)b;
    return !n || !m || (x < y ? y - x >= n : x - y >= m);
}

static void verify(Slot *s, char hash[65]) {
#if defined(PUBLIC)
    assert(s->status.class_code == MECHDEFLATE_OK);
    mechdeflate_loan_v1 v = mechdeflate_result_view_v1(&s->owned);
    assert(v.capacity == capacity);
    Bytes out = {v.data, v.len};
#elif defined(ROC)
    assert(s->out.capacity_or_alloc_ptr == capacity << 1);
    assert(!input.len || memcmp(s->src.elements, input.data, input.len) == 0);
    assert(memcmp(s->dst.elements, prefix.data, prefix.len) == 0);
    assert(disjoint(s->out.elements, capacity, s->src.elements, input.len));
    assert(disjoint(s->out.elements, capacity, s->dst.elements, capacity));
    assert(!input.len || *((size_t *)s->src.elements - 1) == 1);
    assert(*((size_t *)s->dst.elements - 1) == 1);
    assert(s->out.elements && *((size_t *)s->out.elements - 1) == 1);
    Bytes out = {s->out.elements, s->out.length};
#elif defined(HISTORY)
    assert(s->status == 0 && s->owned.capacity == capacity);
    Bytes out = {s->owned.data, s->owned.len};
#else
    assert(s->bytes && s->bytes <= capacity - prefix.len);
    Bytes out = {s->data, s->bytes + prefix.len};
#endif
    assert(out.data && disjoint(out.data, capacity, source, input.len));
    assert(disjoint(out.data, capacity, s->prefix, capacity));
    assert(out.len > prefix.len && out.len <= capacity);
    assert(memcmp(out.data, prefix.data, prefix.len) == 0);
    assert(memcmp(s->prefix, prefix.data, prefix.len) == 0);
    assert(memcmp(source, input.data, input.len) == 0);
#ifndef PEER
    assert(out.len == expected.len && !memcmp(out.data, expected.data, expected.len));
#endif
    const uint8_t *body = out.data + prefix.len;
    size_t length = out.len - prefix.len;
    if (!body_size) body_size = length;
    assert(length == body_size);
    z_stream stream = {0};
    stream.next_in = (Bytef *)body;
    stream.avail_in = (uInt)length;
    stream.next_out = plain;
    stream.avail_out = (uInt)(input.len + 1);
    assert(inflateInit2(&stream, -MAX_WBITS) == Z_OK);
    assert(inflate(&stream, Z_FINISH) == Z_STREAM_END);
    assert(stream.avail_in == 0 && stream.total_out == input.len);
    assert(memcmp(input.data, plain, input.len) == 0 && inflateEnd(&stream) == Z_OK);
    uint8_t digest[CC_SHA256_DIGEST_LENGTH];
    assert(CC_SHA256(body, (CC_LONG)length, digest));
    char text[65];
    for (int j = 0; j < CC_SHA256_DIGEST_LENGTH; ++j)
        snprintf(text + j * 2, 3, "%02x", digest[j]);
    if (!*hash) memcpy(hash, text, sizeof text);
    assert(!strcmp(hash, text));
#if defined(PUBLIC)
    assert(mechdeflate_result_release_v1(&s->owned).class_code == MECHDEFLATE_OK);
#elif defined(ROC)
    release_list_data(s->src.elements);
    release_list_data(s->dst.elements);
    release_list_data(s->out.elements);
#elif defined(HISTORY)
    release_f(s->owned);
#else
    mi_free(s->data);
#endif
}

static uint64_t batch(char hash[65], size_t *checked) {
    for (size_t i = 0; i < count; ++i) prepare(&slots[i]);
    const uint64_t start = mach_absolute_time();
    for (size_t i = 0; i < count; ++i) invoke(&slots[i]);
    const uint64_t end = mach_absolute_time();
    assert(end >= start);
    for (size_t i = 0; i < count; ++i) {
        verify(&slots[i], hash);
        ++*checked;
    }
    return end - start;
}

int main(int argc, char **argv) {
    assert(argc == 7 && mach_timebase_info(&scale) == KERN_SUCCESS && scale.numer && scale.denom);
    input = load(argv[1]);
    prefix = load(argv[2]);
    expected = load(argv[3]);
    capacity = strtoull(argv[4], NULL, 10);
    count = strtoull(argv[5], NULL, 10);
    assert(capacity && capacity < UINT_MAX && capacity >= expected.len && expected.len > prefix.len);
    assert(count && count <= MAX_CALLS && strlen(argv[6]) == 64);
    assert(memcmp(prefix.data, expected.data, prefix.len) == 0);
    source = malloc(input.len + 1);
    plain = malloc(input.len + 1);
    assert(source && plain);
    memcpy(source, input.data, input.len);
    for (size_t i = 0; i < count; i++) {
        slots[i].prefix = malloc(capacity);
        assert(slots[i].prefix);
    }
#if defined(PUBLIC)
    assert(mechdeflate_context_create_level_v1(12, UINT64_MAX, UINT64_C(1) << 30,
        UINT64_C(1) << 20, &context).class_code == MECHDEFLATE_OK);
#elif defined(PEER)
    libdeflate_set_memory_allocator(mi_malloc, mi_free);
#endif
    printf("ready batch-v2 " ROLE " %u %u\n", scale.numer, scale.denom);
    fflush(stdout);
    size_t index = 0;
    for (;;) {
        int cmd = getchar();
        if (cmd == 'Q') break;
        assert(cmd == 'B' || cmd == 'W');
        char hash[65] = {0};
        size_t checked = 0, groups = 0;
        uint64_t ticks = 0, start = mach_absolute_time();
        do {
            const uint64_t span = batch(hash, &checked);
            assert(groups < sizeof(warm)/sizeof(warm[0]));
            warm[groups++] = span;
            if (!span) {
                fprintf(stderr, "rejected %c %zu %zu 0 %zu %s\n", cmd, index, groups, checked, hash);
                return 2;
            }
            assert(strcmp(argv[6], hash) == 0);
            assert(span <= UINT64_MAX - ticks);
            ticks += span;
        } while (cmd == 'W' && (mach_absolute_time()-start)*scale.numer < 200000000ULL*scale.denom);
        uint64_t wall = mach_absolute_time() - start;
        assert(checked == count * groups && wall >= ticks);
        printf(ROLE " %c %zu %" PRIu64 " %zu %s %" PRIu64 " %zu", cmd, index++, ticks, checked, hash, wall, body_size);
        if (cmd == 'W')
            for (size_t i = 0; i < groups; ++i) printf(" %" PRIu64, warm[i]);
        putchar('\n');
        fflush(stdout);
    }
#ifdef PUBLIC
    mechdeflate_context_destroy_v1(context);
#endif
    for (size_t i = 0; i < count; ++i) free(slots[i].prefix);
    free(plain);
    free(source);
    free((void *)input.data);
    free((void *)prefix.data);
    free((void *)expected.data);
    puts("released");
    return 0;
}
