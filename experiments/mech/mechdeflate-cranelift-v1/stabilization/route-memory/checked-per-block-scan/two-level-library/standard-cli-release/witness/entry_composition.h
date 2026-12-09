#ifndef ENTRY_COMPOSITION_H
#define ENTRY_COMPOSITION_H

#include <stddef.h>
#include <stdint.h>

#if defined(__cplusplus)
extern "C" {
#define ENTRY_COMPOSITION_ALIGN(N) alignas(N)
#else
#define ENTRY_COMPOSITION_ALIGN(N) _Alignas(N)
#endif

typedef struct entry_composition_context_v1 entry_composition_context_v1;
enum {
    ENTRY_COMPOSITION_RESULT_SIZE_V1 = 128,
    ENTRY_COMPOSITION_RESULT_ALIGNMENT_V1 = 16
};
typedef struct {
    ENTRY_COMPOSITION_ALIGN(ENTRY_COMPOSITION_RESULT_ALIGNMENT_V1)
    unsigned char private_storage[ENTRY_COMPOSITION_RESULT_SIZE_V1];
} entry_composition_result_v1;

typedef struct {
    const uint8_t *data;
    size_t len;
    size_t capacity;
} entry_composition_loan_v1;

typedef struct {
    uint64_t class_code;
    uint64_t native_status;
    uint64_t native_origin;
} entry_composition_status_v1;

enum {
    ENTRY_COMPOSITION_OK = 0,
    ENTRY_COMPOSITION_ARGUMENT = 1,
    ENTRY_COMPOSITION_BINDING = 2,
    ENTRY_COMPOSITION_RESOURCE_OVERFLOW = 3,
    ENTRY_COMPOSITION_WORK_LIMIT = 4,
    ENTRY_COMPOSITION_STACK_LIMIT = 5,
    ENTRY_COMPOSITION_ALLOCATION = 6,
    ENTRY_COMPOSITION_NATIVE = 7,
    ENTRY_COMPOSITION_RESULT = 8
};

entry_composition_status_v1 entry_composition_context_create_v1(uint64_t work_per_call,
    uint64_t live_memory_bytes, uint64_t native_stack_bytes, entry_composition_context_v1 **out);
/* PACKAGE_LEVEL_CONSTRUCTOR */
void entry_composition_context_destroy_v1(entry_composition_context_v1 *context);
entry_composition_status_v1 entry_composition_result_init_v1(entry_composition_result_v1 *result);
entry_composition_loan_v1 entry_composition_result_view_v1(const entry_composition_result_v1 *result);
entry_composition_status_v1 entry_composition_result_release_v1(entry_composition_result_v1 *result);
entry_composition_status_v1 entry_composition_invoke_v1(const entry_composition_context_v1 *context,
    entry_composition_loan_v1 input, entry_composition_loan_v1 prefix, entry_composition_result_v1 *result);

#undef ENTRY_COMPOSITION_ALIGN
#ifdef __cplusplus
}
#endif
#endif
