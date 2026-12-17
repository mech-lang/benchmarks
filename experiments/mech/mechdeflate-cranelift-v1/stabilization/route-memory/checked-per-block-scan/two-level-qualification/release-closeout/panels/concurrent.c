// Race the first use of each linked module, then verify context-local limits.
#include "mechdeflate.h"
#include <assert.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

enum { THREADS = 12, REPEATS = 32 };
static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t changed = PTHREAD_COND_INITIALIZER;
static int waiting;
static unsigned invalid;

static void *run(void *number) {
    const unsigned level = (uintptr_t)number % 2 ? 6 : 12;
    assert(pthread_mutex_lock(&m)==0);
    waiting++;
    if (waiting==THREADS) assert(pthread_cond_broadcast(&changed)==0);
    while (waiting!=THREADS) assert(pthread_cond_wait(&changed,&m)==0);
    assert(pthread_mutex_unlock(&m)==0);
    const uint8_t expected[] = {7,8,1,1,0,254,255,9};
    uint8_t prefix[32] = {7,8};
    const uint8_t input[] = {9};
    for (int i=0;i<REPEATS;i++) {
        mechdeflate_context_v1 *ctx = NULL;
        unsigned mode = (i+(uintptr_t)number)%4;
        uint64_t work = mode==1 ? 1 : UINT64_MAX;
        uint64_t memory = mode==2 ? 1 : UINT64_C(1)<<30;
        uint64_t stack = mode==3 ? 1 : UINT64_C(1)<<20;
        unsigned created = mechdeflate_context_create_level_v1(level,work,memory,stack,&ctx).class_code;
        if(invalid==level) {
            assert(created==MECHDEFLATE_BINDING && !ctx);
            continue;
        }
        assert(created==MECHDEFLATE_OK && ctx);
        mechdeflate_result_v1 slot;
        assert(mechdeflate_result_init_v1(&slot).class_code==MECHDEFLATE_OK);
        unsigned code = mechdeflate_invoke_v1(ctx,(mechdeflate_loan_v1){input,1,1},
            (mechdeflate_loan_v1){prefix,2,sizeof prefix},&slot).class_code;
        mechdeflate_context_destroy_v1(ctx);
        mechdeflate_loan_v1 view = mechdeflate_result_view_v1(&slot);
        if(mode==0) {
            assert(code==MECHDEFLATE_OK && view.len==sizeof expected);
            assert(!memcmp(view.data,expected,sizeof expected));
        } else {
            assert(!view.len);
            if(mode==1) assert(code==MECHDEFLATE_WORK_LIMIT);
            if(mode==2) assert(code==MECHDEFLATE_ALLOCATION);
            if(mode==3) assert(code==MECHDEFLATE_STACK_LIMIT);
        }
        assert(prefix[0]==7 && prefix[1]==8 && input[0]==9);
        assert(mechdeflate_result_release_v1(&slot).class_code==MECHDEFLATE_OK);
    }
    return NULL;
}

int main(int argc,char **argv) {
    assert(argc==2);
    if(!strcmp(argv[1],"6")) invalid=6;
    else if(!strcmp(argv[1],"12")) invalid=12;
    else assert(!strcmp(argv[1],"0"));
    pthread_t threads[THREADS];
    for(uintptr_t i=0;i<THREADS;i++) assert(!pthread_create(&threads[i],NULL,run,(void *)i));
    for(int i=0;i<THREADS;i++) assert(!pthread_join(threads[i],NULL));
    printf("%u initializers, %u attempts, invalid module %u\n",THREADS,THREADS*REPEATS,invalid);
}
