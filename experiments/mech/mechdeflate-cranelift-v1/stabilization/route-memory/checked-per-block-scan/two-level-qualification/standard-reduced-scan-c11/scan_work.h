#ifndef SCAN_WORK_H
#define SCAN_WORK_H

#include <stddef.h>
#include <stdint.h>

#if defined(__cplusplus)
extern "C" {
#define SCAN_WORK_ALIGN(N) alignas(N)
#else
#define SCAN_WORK_ALIGN(N) _Alignas(N)
#endif

typedef struct scan_work_context_v1 scan_work_context_v1;
enum {
    SCAN_WORK_RESULT_SIZE_V1 = 128,
    SCAN_WORK_RESULT_ALIGNMENT_V1 = 16
};
typedef struct {
    SCAN_WORK_ALIGN(SCAN_WORK_RESULT_ALIGNMENT_V1)
    unsigned char private_storage[SCAN_WORK_RESULT_SIZE_V1];
} scan_work_result_v1;

typedef struct {
    const uint8_t *data;
    size_t len;
    size_t capacity;
} scan_work_loan_v1;

typedef struct {
    uint64_t class_code;
    uint64_t native_status;
    uint64_t native_origin;
} scan_work_status_v1;

enum {
    SCAN_WORK_OK = 0,
    SCAN_WORK_ARGUMENT = 1,
    SCAN_WORK_BINDING = 2,
    SCAN_WORK_RESOURCE_OVERFLOW = 3,
    SCAN_WORK_WORK_LIMIT = 4,
    SCAN_WORK_STACK_LIMIT = 5,
    SCAN_WORK_ALLOCATION = 6,
    SCAN_WORK_NATIVE = 7,
    SCAN_WORK_RESULT = 8
};

scan_work_status_v1 scan_work_context_create_v1(uint64_t work_per_call,
    uint64_t live_memory_bytes, uint64_t native_stack_bytes, scan_work_context_v1 **out);
/* PACKAGE_LEVEL_CONSTRUCTOR */
void scan_work_context_destroy_v1(scan_work_context_v1 *context);
scan_work_status_v1 scan_work_result_init_v1(scan_work_result_v1 *result);
scan_work_loan_v1 scan_work_result_view_v1(const scan_work_result_v1 *result);
scan_work_status_v1 scan_work_result_release_v1(scan_work_result_v1 *result);
scan_work_status_v1 scan_work_invoke_v1(const scan_work_context_v1 *context,
    scan_work_loan_v1 input, scan_work_loan_v1 prefix, scan_work_result_v1 *result);

#undef SCAN_WORK_ALIGN
#ifdef __cplusplus
}
#endif
#endif
