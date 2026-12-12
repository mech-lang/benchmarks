#include <assert.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>

extern void *mi_zalloc_aligned(size_t bytes, size_t alignment);
extern void mi_free(void *p);

static uint64_t now(void) {
    return clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
}

static uint64_t measure(unsigned mode, size_t bytes, const size_t *indices,
                        size_t touches) {
    const uint64_t start = now();
    void *allocation;
    if (mode == 0) {
        allocation = mi_zalloc_aligned(bytes, 2);
    } else if (mode == 1) {
        allocation = calloc(bytes / sizeof(uint16_t), sizeof(uint16_t));
    } else {
        allocation = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_ANONYMOUS | MAP_PRIVATE,
                          -1, 0);
        assert(allocation != MAP_FAILED);
    }
    assert(allocation);
    volatile uint16_t *p = allocation;
    for (size_t i = 0; i < touches; i++) {
        const size_t cell = indices[i];
        p[cell] = (uint16_t)(p[cell] + 1);
    }
    if (mode == 0) {
        mi_free(allocation);
    } else if (mode == 1) {
        free(allocation);
    } else {
        assert(munmap(allocation, bytes) == 0);
    }
    return now() - start;
}

int main(void) {
    const size_t batches[] = {17024, 131072, 524288, 1048576};
    const size_t accesses[] = {0, 256, 1024, 4096};
    size_t indices[4096];
    for (size_t b = 0; b < sizeof(batches) / sizeof(*batches); b++) {
        const size_t bytes = batches[b];
        uint64_t seed = UINT64_C(0x3141592653589793);
        for (size_t i = 0; i < 4096; i++) {
            seed ^= seed << 13;
            seed ^= seed >> 7;
            seed ^= seed << 17;
            indices[i] = seed % (bytes / sizeof(uint16_t));
        }
        for (size_t a = 0; a < sizeof(accesses) / sizeof(*accesses); a++) {
            for (size_t round = 0; round < 96; round++) {
                for (unsigned step = 0; step < 3; step++) {
                    const unsigned mode = (unsigned)((step + round) % 3);
                    const uint64_t elapsed = measure(mode, bytes, indices, accesses[a]);
                    printf("%zu %zu %u %zu %" PRIu64 "\n", bytes, accesses[a],
                           mode, round, elapsed);
                }
            }
        }
    }
}
