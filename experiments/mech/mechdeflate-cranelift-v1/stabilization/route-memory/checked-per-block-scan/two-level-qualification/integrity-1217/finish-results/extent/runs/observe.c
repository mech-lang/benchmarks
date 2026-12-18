#include <stdint.h>
#include <stdio.h>
#include <stddef.h>
extern const uint64_t *mech_compact_pin_prepared_matches(void *,const uint8_t *,size_t,size_t,size_t,uint64_t);
static uint64_t count[3], first[3], final[3], initial_floor[3], last_floor[3];
static void show(void) __attribute__((destructor));
static void show(void) {
    for (unsigned i=0;i<3;i++) fprintf(stderr,"%llu %llu %llu %llu %llu\n",count[i],first[i],final[i],initial_floor[i],last_floor[i]);
}
const uint64_t *observe_pin(void *heap,const uint8_t *data,size_t length,size_t through,size_t pos,uint64_t floor) {
    size_t i=pos/16384;
    if (i<3) {
        if (!count[i]++) { first[i]=pos; initial_floor[i]=floor; }
        final[i]=pos; last_floor[i]=floor;
    }
    return mech_compact_pin_prepared_matches(heap,data,length,through,pos,floor);
}
