#ifndef PRODUCTION_ROW_JOIN_H
#define PRODUCTION_ROW_JOIN_H

#include <stddef.h>
#include <stdint.h>

#if defined(__cplusplus)
extern "C" {
#define PRODUCTION_ROW_JOIN_ALIGN(N) alignas(N)
#else
#define PRODUCTION_ROW_JOIN_ALIGN(N) _Alignas(N)
#endif

typedef struct production_row_join_context_v1 production_row_join_context_v1;
enum {
    PRODUCTION_ROW_JOIN_RESULT_SIZE_V1 = 128,
    PRODUCTION_ROW_JOIN_RESULT_ALIGNMENT_V1 = 16
};
typedef struct {
    PRODUCTION_ROW_JOIN_ALIGN(PRODUCTION_ROW_JOIN_RESULT_ALIGNMENT_V1)
    unsigned char private_storage[PRODUCTION_ROW_JOIN_RESULT_SIZE_V1];
} production_row_join_result_v1;

typedef struct {
    const uint8_t *data;
    size_t len;
    size_t capacity;
} production_row_join_loan_v1;

typedef struct {
    uint64_t class_code;
    uint64_t native_status;
    uint64_t native_origin;
} production_row_join_status_v1;

enum {
    PRODUCTION_ROW_JOIN_OK = 0,
    PRODUCTION_ROW_JOIN_ARGUMENT = 1,
    PRODUCTION_ROW_JOIN_BINDING = 2,
    PRODUCTION_ROW_JOIN_RESOURCE_OVERFLOW = 3,
    PRODUCTION_ROW_JOIN_WORK_LIMIT = 4,
    PRODUCTION_ROW_JOIN_STACK_LIMIT = 5,
    PRODUCTION_ROW_JOIN_ALLOCATION = 6,
    PRODUCTION_ROW_JOIN_NATIVE = 7,
    PRODUCTION_ROW_JOIN_RESULT = 8
};

production_row_join_status_v1 production_row_join_context_create_v1(uint64_t work_per_call,
    uint64_t live_memory_bytes, uint64_t native_stack_bytes, production_row_join_context_v1 **out);
/* PACKAGE_LEVEL_CONSTRUCTOR */
void production_row_join_context_destroy_v1(production_row_join_context_v1 *context);
production_row_join_status_v1 production_row_join_result_init_v1(production_row_join_result_v1 *result);
production_row_join_loan_v1 production_row_join_result_view_v1(const production_row_join_result_v1 *result);
production_row_join_status_v1 production_row_join_result_release_v1(production_row_join_result_v1 *result);
production_row_join_status_v1 production_row_join_invoke_v1(const production_row_join_context_v1 *context,
    production_row_join_loan_v1 input, production_row_join_loan_v1 prefix, production_row_join_result_v1 *result);

#undef PRODUCTION_ROW_JOIN_ALIGN
#ifdef __cplusplus
}
#endif
#endif
