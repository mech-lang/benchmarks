#include "fixture-public-abi.h"
#include <stdlib.h>
#include <time.h>

struct fixture_public {
    mechdeflate_context_v1 *context;
    mechdeflate_result_v1 result;
};

struct fixture_public *fixture_public_open(uint32_t level) {
    struct fixture_public *worker = calloc(1, sizeof *worker);
    if (worker == NULL) return NULL;
    if (mechdeflate_context_create_level_v1(level, UINT64_C(1) << 54, UINT64_C(1) << 30,
                                     UINT64_C(1) << 20, &worker->context).class_code
        != MECHDEFLATE_OK) {
        free(worker);
        return NULL;
    }
    if (mechdeflate_result_init_v1(&worker->result).class_code != MECHDEFLATE_OK) {
        mechdeflate_context_destroy_v1(worker->context);
        free(worker);
        return NULL;
    }
    return worker;
}

static uint64_t monotonic_ns(void) {
    struct timespec now;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &now) != 0) abort();
    return (uint64_t)now.tv_sec * UINT64_C(1000000000) + (uint64_t)now.tv_nsec;
}

mechdeflate_status_v1 fixture_public_invoke(struct fixture_public *worker,
                                          mechdeflate_loan_v1 input, mechdeflate_loan_v1 prefix,
                                          uint64_t *elapsed) {
    uint64_t start = monotonic_ns();
    mechdeflate_status_v1 status =
        mechdeflate_invoke_v1(worker->context, input, prefix, &worker->result);
    *elapsed = monotonic_ns() - start;
    return status;
}

mechdeflate_loan_v1 fixture_public_view(const struct fixture_public *worker) {
    return mechdeflate_result_view_v1(&worker->result);
}

int fixture_public_release(struct fixture_public *worker) {
    return (int)mechdeflate_result_release_v1(&worker->result).class_code;
}

void fixture_public_close(struct fixture_public *worker) {
    mechdeflate_context_destroy_v1(worker->context);
    free(worker);
}
