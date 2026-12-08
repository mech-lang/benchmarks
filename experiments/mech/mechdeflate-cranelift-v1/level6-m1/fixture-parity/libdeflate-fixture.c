#include "libdeflate.h"
#include "deploy.h"
#include <string.h>

static size_t output_capacity;

void fixture_prepare(size_t input_length, size_t prefix_length, size_t prefix_capacity) {
    libdeflate_set_memory_allocator(mi_malloc, mi_free);
    size_t bound = libdeflate_deflate_compress_bound(NULL, input_length) + prefix_length;
    output_capacity = bound > prefix_capacity ? bound : prefix_capacity;
}

int fixture_encode(const struct deploy_buffer *input, const struct deploy_buffer *prefix,
                   struct deploy_buffer *output) {
    struct libdeflate_compressor *encoder = libdeflate_alloc_compressor(6);
    if (!encoder) return 1;
    uint8_t *bytes = mi_malloc(output_capacity);
    size_t size = 0;
    if (bytes) {
        if (prefix->len) memcpy(bytes, prefix->data, prefix->len);
        size = libdeflate_deflate_compress(encoder, input->data, input->len,
                                           bytes + prefix->len, output_capacity - prefix->len);
    }
    libdeflate_free_compressor(encoder);
    if (!size) {
        mi_free(bytes);
        return 1;
    }
    *output = (struct deploy_buffer){bytes, size + prefix->len, output_capacity};
    return 0;
}

void deploy_release(struct deploy_buffer *output) {
    mi_free(output->data);
    *output = (struct deploy_buffer){0};
}
