#include <errno.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

struct result {
    uint64_t status;
    uint64_t detail;
};

extern struct result mech_compact_sample_v2(void *, const uint64_t *, uint64_t *);

struct result mech_compact_closed_v2(void *heap, const uint64_t *input, uint64_t *out) {
    uint64_t packet[12];
    memcpy(packet, input, sizeof(packet));

    const char *layout = getenv("MECH_WITNESS_ROWS");
    if (layout != NULL) {
        char *end = NULL;
        errno = 0;
        uint64_t rows = strtoull(layout, &end, 10);
        if (errno || end == layout || *end != '\0' || rows == 0 || packet[1] % rows != 0) {
            abort();
        }
        packet[3] = rows;
        packet[4] = packet[1] / rows;
    }

    return mech_compact_sample_v2(heap, packet, out);
}
