/* Produce the Linux rand() sequence used by the pinned CFAL generator
   on systems whose default rand() differs. Check the generated files
   against the archive's own checksums before using them. */
#include <stdint.h>

static uint32_t state[31];
static unsigned index_next;

int cfal_rand(void) {
    unsigned other = (index_next + 28) % 31;
    state[index_next] += state[other];
    int value = (int)(state[index_next] >> 1);
    index_next = (index_next + 1) % 31;
    return value;
}

void cfal_srand(unsigned seed) {
    state[0] = seed ? seed : 1;
    for (unsigned i = 1; i < 31; ++i)
        state[i] = (uint32_t)((16807ULL * state[i - 1]) % 2147483647ULL);
    index_next = 3;
    for (unsigned i = 0; i < 310; ++i)
        (void)cfal_rand();
}
