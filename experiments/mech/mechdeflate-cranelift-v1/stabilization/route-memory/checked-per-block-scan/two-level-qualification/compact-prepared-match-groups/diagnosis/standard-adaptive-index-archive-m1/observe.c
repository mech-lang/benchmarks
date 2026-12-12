#include <errno.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>

static _Atomic unsigned created;
static _Atomic unsigned attempted;

static int counted_create(pthread_t *thread, const pthread_attr_t *attr,
                          void *(*entry)(void *), void *state) {
    const char *fail = getenv("MECH_TEST_STRIPE_FAILURE");
    const unsigned attempt = atomic_fetch_add_explicit(&attempted, 1, memory_order_relaxed) + 1;
    if (fail && strtoul(fail, NULL, 10) == attempt) {
        return EAGAIN;
    }
    const int status = pthread_create(thread, attr, entry, state);
    if (status == 0) {
        atomic_fetch_add_explicit(&created, 1, memory_order_relaxed);
    }
    return status;
}

__attribute__((used)) static const struct {
    int (*replacement)(pthread_t *, const pthread_attr_t *, void *(*)(void *), void *);
    int (*original)(pthread_t *, const pthread_attr_t *, void *(*)(void *), void *);
} interpose __attribute__((section("__DATA,__interpose"))) = {
    counted_create, pthread_create,
};

__attribute__((destructor)) static void report_threads(void) {
    fprintf(stderr, "worker_threads_created=%u\n",
            atomic_load_explicit(&created, memory_order_relaxed));
}
