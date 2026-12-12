#include <assert.h>
#include <stdio.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/resource.h>
#include "fixture-public-abi.h"
struct libdeflate_compressor;
void *mi_malloc(size_t);
void mi_free(void *);
void libdeflate_set_memory_allocator(void *(*)(size_t), void (*)(void *));
struct libdeflate_compressor *libdeflate_alloc_compressor(int);
void libdeflate_free_compressor(struct libdeflate_compressor *);
size_t libdeflate_deflate_compress_bound(struct libdeflate_compressor *,size_t);
size_t libdeflate_deflate_compress(struct libdeflate_compressor *,const void *,size_t,void *,size_t);
static uint64_t now(void) {
    struct timespec t;
    assert(!clock_gettime(CLOCK_MONOTONIC_RAW,&t));
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}
static uint64_t cpu(void) {
    struct timespec t;
    assert(!clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t));
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}
static mechdeflate_loan_v1 read_file(const char *path,size_t cap){
    FILE *f=fopen(path,"rb");assert(f && !fseek(f,0,SEEK_END));
    long n=ftell(f);assert(n>=0);rewind(f);
    if(cap<(size_t)n) cap=(size_t)n;
    unsigned char *s=malloc(cap?cap:1);
    assert(s && fread(s,1,n,f)==(size_t)n && !fclose(f));
    return (mechdeflate_loan_v1){s,(size_t)n,cap};
}
struct checkpoint {
    uint64_t time;
    long minor;
    long major;
};
static struct checkpoint trace[11];
void mech_invoke_checkpoint(uint32_t stage) {
    assert(stage < sizeof trace / sizeof *trace);
    struct rusage stats;
    assert(!getrusage(RUSAGE_SELF, &stats));
    trace[stage] = (struct checkpoint){now(), stats.ru_minflt, stats.ru_majflt};
}
int main(int argc,char **argv) {
    assert(argc==2);
    int level=atoi(argv[1]);
    assert(level==6 || level==12);
    struct fixture_public *worker=fixture_public_open(level);assert(worker);
    libdeflate_set_memory_allocator(mi_malloc,mi_free);
    char in[4096],pre[4096];size_t cap;int reverse;
    while(scanf("%4095s %4095s %zu %d",in,pre,&cap,&reverse)==4){
        mechdeflate_loan_v1 x=read_file(in,0),p=read_file(pre,cap),m={0};
        size_t bound=libdeflate_deflate_compress_bound(NULL,x.len)+p.len;
        if(bound<cap)bound=cap;
        uint64_t mt=0,lt=0,mc=0,lc=0;
        size_t len=0;unsigned char *l=NULL;
        for(int i=0;i<2;i++){
            uint64_t before=cpu();
            if(i==reverse){
                mech_invoke_checkpoint(0);
                mechdeflate_status_v1 status=fixture_public_invoke(worker,x,p,&mt);
                mech_invoke_checkpoint(10);
                for(size_t j=1;j<sizeof trace/sizeof *trace;j++){
                    assert(trace[j].time>=trace[j-1].time);
                    fprintf(stderr,"%zu %" PRIu64 " %ld %ld\n",j,trace[j].time-trace[j-1].time,
                            trace[j].minor-trace[j-1].minor,trace[j].major-trace[j-1].major);
                }

                mc=cpu()-before;
                assert(!status.class_code);
                m=fixture_public_view(worker);
                assert(m.data && m.len>p.len && m.len<=m.capacity);
            }else{
                uint64_t start=now();
                struct libdeflate_compressor *c=libdeflate_alloc_compressor(level);
                assert(c);l=mi_malloc(bound);assert(l);
                if(p.len)memcpy(l,p.data,p.len);
                len=libdeflate_deflate_compress(c,x.data,x.len,l+p.len,bound-p.len);
                libdeflate_free_compressor(c);
                lt=now()-start;lc=cpu()-before;assert(len);len+=p.len;
            }
        }
        printf("%" PRIu64 " %" PRIu64 " %zu %zu %" PRIu64 " %" PRIu64 "\n",mt,lt,m.len,len,mc,lc);
        assert(fwrite(m.data,1,m.len,stdout)==m.len && fwrite(l,1,len,stdout)==len && !fflush(stdout));
        assert(!fixture_public_release(worker));mi_free(l);free((void*)x.data);free((void*)p.data);
    }
    fixture_public_close(worker);return 0;
}
