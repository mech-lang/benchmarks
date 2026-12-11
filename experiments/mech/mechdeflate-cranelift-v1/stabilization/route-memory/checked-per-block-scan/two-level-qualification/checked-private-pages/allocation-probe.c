#include <assert.h>
#include <stdio.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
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

void *measured_zalloc_aligned(size_t,size_t);
static int active;
static size_t total, largest, calls;
static uint64_t latency;
static struct {size_t n; size_t align; uint64_t ns;} log_entry[256];
void *mi_zalloc_aligned(size_t n,size_t a) {
    if(!active)return measured_zalloc_aligned(n,a);
    uint64_t start=now();
    void *p=measured_zalloc_aligned(n,a);
    uint64_t ns=now()-start;
    if(calls<256) {
        log_entry[calls].n=n;
        log_entry[calls].align=a;
        log_entry[calls].ns=ns;
    }
    total+=n;latency+=ns;calls++;
    if(n>largest)largest=n;
    return p;
}
int main(int argc,char **argv) {
    assert(argc==2);
    struct fixture_public *worker=fixture_public_open(atoi(argv[1]));
    assert(worker);
    char in[4096],pre[4096],name[512];size_t cap;
    while(scanf("%4095s %4095s %zu %511s",in,pre,&cap,name)==4){
        mechdeflate_loan_v1 x=read_file(in,0),p=read_file(pre,cap);
        uint64_t mt=0; total=0;latency=0;largest=0;calls=0;active=1;
        mechdeflate_status_v1 status=fixture_public_invoke(worker,x,p,&mt);
        active=0;
        assert(!status.class_code);
        mechdeflate_loan_v1 m=fixture_public_view(worker);
        assert(m.data && m.len>p.len && m.len<=m.capacity);
        printf("%s %llu %llu %zu %zu %zu %zu",name,(unsigned long long)mt,(unsigned long long)latency,total,largest,calls,m.len);
        for(size_t i=0;i<256 && i<calls;i++)if(log_entry[i].n>=32768)
            printf(" %zu:%zu:%llu",log_entry[i].n,log_entry[i].align,(unsigned long long)log_entry[i].ns);
        printf("\n");fflush(stdout);
        assert(!fixture_public_release(worker));free((void*)x.data);free((void*)p.data);
    }
    fixture_public_close(worker);return 0;
}
