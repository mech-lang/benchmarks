/* General macOS allocation observer. Diagnostic runs only; no workload code. */
#include <malloc/malloc.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define LIMIT 4096
static _Atomic uint64_t calls[4][LIMIT + 2];
static _Atomic int observing = 1;
static void record(unsigned api, size_t bytes) {
  if (atomic_load_explicit(&observing, memory_order_relaxed))
    atomic_fetch_add_explicit(&calls[api][bytes <= LIMIT ? bytes : LIMIT + 1], 1, memory_order_relaxed);
}
static void *observe_malloc(size_t bytes) {
  record(0, bytes);
  return malloc(bytes);
}
static void *observe_calloc(size_t count, size_t bytes) {
  record(1, count * bytes);
  return calloc(count, bytes);
}
static void *observe_realloc(void *ptr, size_t bytes) {
  record(2, bytes);
  return realloc(ptr, bytes);
}
static void *observe_zone_malloc(malloc_zone_t *zone, size_t bytes) {
  record(3, bytes);
  return malloc_zone_malloc(zone, bytes);
}
#define INTERPOSE(replacement, original) \
  __attribute__((used)) static const struct { const void *replacement; const void *original; } \
  pair_##original __attribute__((section("__DATA,__interpose"))) = { (const void *)replacement, (const void *)original }
INTERPOSE(observe_malloc, malloc);
INTERPOSE(observe_calloc, calloc);
INTERPOSE(observe_realloc, realloc);
INTERPOSE(observe_zone_malloc, malloc_zone_malloc);

__attribute__((destructor)) static void report_allocations(void) {
  atomic_store_explicit(&observing, 0, memory_order_relaxed);
  const char *names[] = {"malloc", "calloc", "realloc", "malloc_zone_malloc"};
  fputs("{", stderr);
  for (unsigned api = 0; api < 4; api++) {
    fprintf(stderr, "%s\"%s\":{", api ? "," : "", names[api]);
    int comma = 0;
    for (unsigned size = 0; size < LIMIT + 2; size++) {
      uint64_t count = atomic_load_explicit(&calls[api][size], memory_order_relaxed);
      if (count) {
        fprintf(stderr, "%s\"%u\":%llu", comma ? "," : "", size, (unsigned long long)count);
        comma = 1;
      }
    }
    fputs("}", stderr);
  }
  fputs("}\n", stderr);
}
