#ifndef FIXTURE_PUBLIC_ABI_H
#define FIXTURE_PUBLIC_ABI_H

#include "mechdeflate.h"

struct fixture_public;
struct fixture_public *fixture_public_open(uint32_t level);
mechdeflate_status_v1 fixture_public_invoke(struct fixture_public *worker,
                                          mechdeflate_loan_v1 input, mechdeflate_loan_v1 prefix,
                                          uint64_t *elapsed);
mechdeflate_loan_v1 fixture_public_view(const struct fixture_public *worker);
int fixture_public_release(struct fixture_public *worker);
void fixture_public_close(struct fixture_public *worker);

#endif
