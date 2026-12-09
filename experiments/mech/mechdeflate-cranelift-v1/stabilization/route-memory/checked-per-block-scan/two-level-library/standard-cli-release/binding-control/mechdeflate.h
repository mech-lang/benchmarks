#ifndef MECHDEFLATE_H
#define MECHDEFLATE_H

#include <stddef.h>
#include <stdint.h>

#if defined(__cplusplus)
extern "C" {
#define MECHDEFLATE_ALIGN(N) alignas(N)
#else
#define MECHDEFLATE_ALIGN(N) _Alignas(N)
#endif

typedef struct mechdeflate_context_v1 mechdeflate_context_v1;
enum {
    MECHDEFLATE_RESULT_SIZE_V1 = 128,
    MECHDEFLATE_RESULT_ALIGNMENT_V1 = 16
};
typedef struct {
    MECHDEFLATE_ALIGN(MECHDEFLATE_RESULT_ALIGNMENT_V1)
    unsigned char private_storage[MECHDEFLATE_RESULT_SIZE_V1];
} mechdeflate_result_v1;

typedef struct {
    const uint8_t *data;
    size_t len;
    size_t capacity;
} mechdeflate_loan_v1;

typedef struct {
    uint64_t class_code;
    uint64_t native_status;
    uint64_t native_origin;
} mechdeflate_status_v1;

enum {
    MECHDEFLATE_OK = 0,
    MECHDEFLATE_ARGUMENT = 1,
    MECHDEFLATE_BINDING = 2,
    MECHDEFLATE_RESOURCE_OVERFLOW = 3,
    MECHDEFLATE_WORK_LIMIT = 4,
    MECHDEFLATE_STACK_LIMIT = 5,
    MECHDEFLATE_ALLOCATION = 6,
    MECHDEFLATE_NATIVE = 7,
    MECHDEFLATE_RESULT = 8
};

mechdeflate_status_v1 mechdeflate_context_create_v1(uint64_t work_per_call,
    uint64_t live_memory_bytes, uint64_t native_stack_bytes, mechdeflate_context_v1 **out);
mechdeflate_status_v1 mechdeflate_context_create_level_v1(uint32_t level, uint64_t work_per_call,
    uint64_t live_memory_bytes, uint64_t native_stack_bytes, mechdeflate_context_v1 **out);
void mechdeflate_context_destroy_v1(mechdeflate_context_v1 *context);
mechdeflate_status_v1 mechdeflate_result_init_v1(mechdeflate_result_v1 *result);
mechdeflate_loan_v1 mechdeflate_result_view_v1(const mechdeflate_result_v1 *result);
mechdeflate_status_v1 mechdeflate_result_release_v1(mechdeflate_result_v1 *result);
mechdeflate_status_v1 mechdeflate_invoke_v1(const mechdeflate_context_v1 *context,
    mechdeflate_loan_v1 input, mechdeflate_loan_v1 prefix, mechdeflate_result_v1 *result);

#undef MECHDEFLATE_ALIGN
#ifdef __cplusplus
}
#endif
#endif
