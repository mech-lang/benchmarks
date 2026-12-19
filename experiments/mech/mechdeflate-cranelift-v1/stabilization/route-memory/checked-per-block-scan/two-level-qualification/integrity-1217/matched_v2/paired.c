// Paired lifetime measurements. A separate build of this consumer is used for profiling.
#define _DARWIN_C_SOURCE
#include <CommonCrypto/CommonDigest.h>
#include "mechdeflate.h"
#include "libdeflate.h"
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>
#include <libproc.h>
#include <unistd.h>

// Process CPU includes work done on worker threads, even if they exit.
static uint64_t cpu(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t)) abort();
    return t.tv_sec*1000000000ull+t.tv_nsec;
}
static int threads(void) {
    struct proc_taskinfo info;
    if (proc_pidinfo(getpid(),PROC_PIDTASKINFO,0,&info,sizeof info)!=(int)sizeof info ||
        info.pti_threadnum<1) abort();
    return info.pti_threadnum;
}
#include <zlib.h>

typedef struct libdeflate_compressor C;
extern int libdeflate_get_compression_level(C *);
typedef mechdeflate_context_v1 M;
typedef mechdeflate_loan_v1 Loan;
extern void *mi_malloc(size_t);
extern void mi_free(void *);
static void ok(mechdeflate_status_v1 s) {
    if (s.class_code) { fprintf(stderr, "status %llu\n",s.class_code); exit(4); }
}
static uint64_t now(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC_RAW,&t)) abort();
    return t.tv_sec*1000000000ull+t.tv_nsec;
}
static M *create(int level) {
    M *m = NULL;
    ok(mechdeflate_context_create_level_v1(level, UINT64_MAX, 1ull<<30, 1ull<<20, &m));
    return m;
}
static void digest(const void *data, size_t n) {
    unsigned char h[CC_SHA256_DIGEST_LENGTH];
    if (n>UINT32_MAX || !CC_SHA256(data,(CC_LONG)n,h)) abort();
    for (int i=0;i<CC_SHA256_DIGEST_LENGTH;i++) printf("%02x",h[i]);
}
static void verify(Loan input, Loan prefix, Loan output, int emit) {
    if (!output.data || output.len>output.capacity || output.len<=prefix.len ||
        memcmp(output.data,prefix.data,prefix.len)) abort();
    unsigned char *buf=malloc(input.len+1);
    z_stream z={0};
    if (!buf || inflateInit2(&z,-15)!=Z_OK) abort();
    z.next_out=buf; z.avail_out=input.len+1;
    z.next_in=(unsigned char *)output.data+prefix.len;
    z.avail_in=output.len-prefix.len;
    if (inflate(&z,Z_FINISH)!=Z_STREAM_END || z.total_out!=input.len || z.avail_in ||
        memcmp(input.data,buf,input.len) || inflateEnd(&z)!=Z_OK) abort();
    free(buf);
    if (emit) {
        uint64_t header[]={output.len,output.capacity};
        if (fwrite(header,sizeof header,1,stdout)!=1 ||
            fwrite(output.data,1,output.len,stdout)!=output.len) abort();
    } else {
        printf(" %zu %zu ",output.capacity,output.len-prefix.len);
        digest(output.data+prefix.len,output.len-prefix.len); putchar('\n');
    }
}
// As in the independent consumer, allocate, transfer, compress and free inside each call.
static size_t batch(int role,int level,Loan in,Loan pre,M *m,C *c,size_t cap,int n,int check) {
    size_t total=0;
    for (int i=0;i<n;i++) {
        if (role<2) {
            M *ctx=role==0 ? m : create(level);
            mechdeflate_result_v1 r;
            ok(mechdeflate_result_init_v1(&r));
            ok(mechdeflate_invoke_v1(ctx,in,pre,&r));
            Loan out=mechdeflate_result_view_v1(&r);
            if (!out.data || out.len<=pre.len || out.len>out.capacity) abort();
            total+=out.len;
            if (check) verify(in,pre,out,check==2);
            ok(mechdeflate_result_release_v1(&r));
            if (role==1) mechdeflate_context_destroy_v1(ctx);
        } else {
            C *ctx=role==2 ? c : libdeflate_alloc_compressor(level);
            unsigned char *dst=mi_malloc(cap);
            if (!dst || !ctx) abort();
            memcpy(dst,pre.data,pre.len);
            size_t bytes=libdeflate_deflate_compress(ctx,in.data,in.len,dst+pre.len,cap-pre.len);
            if (!bytes || bytes>cap-pre.len) abort();
            total+=bytes+pre.len;
            if (check) verify(in,pre,(Loan){dst,bytes+pre.len,cap},check==2);
            mi_free(dst);
            if (role==3) libdeflate_free_compressor(ctx);
        }
    }
    return total;
}
#ifndef PROFILE_DRIVER
// Same multiset and one-call batch overhead in both orders.
static void lengths(int level,Loan in,Loan pre,M *m,C *c,size_t cap,
                    size_t size[4],int offset,int rounds) {
    Loan short_in={in.data,in.len-1,in.len-1};
    size_t small_cap=libdeflate_deflate_compress_bound(NULL,short_in.len)+pre.len;
    if (small_cap<pre.capacity) small_cap=pre.capacity;
    size_t small[4];
    for (int k=0;k<4;k++) {
        printf("short %d",k);
        small[k]=batch(k,level,short_in,pre,m,c,small_cap,1,1);
    }
    if (small[0]!=small[1] || small[2]!=small[3]) abort();
    for (int r=0;r<rounds;r++) {
        for (int j=0;j<4;j++) {
            int k=(j+r+offset)%4;
            for (int z=0;z<2;z++) {
                int alternate=(z+r+offset)%2;
                size_t sum=0;
                uint64_t start=cpu(), t=now();
                for (int i=0;i<512;i++) {
                    int shorter=alternate ? i%2 : i>=256;
                    sum+=batch(k,level,shorter?short_in:in,pre,m,c,
                               shorter?small_cap:cap,1,0);
                }
                uint64_t elapsed=now()-t, cost=cpu()-start;
                if (!elapsed || sum!=256*(small[k]+size[k])) abort();
                printf("length %d %d %d %zu %llu %llu %d\n",
                       r,k,alternate,sum,elapsed,cost,threads());
            }
        }
    }
}
static void stamp(int id,int level,int offset,int rounds,Loan s,Loan p,size_t cap) {
    printf("case %d %d %d %d %zu %zu %zu %zu ",id,level,offset,rounds,s.len,p.len,p.capacity,cap);
    digest(s.data,s.len); putchar(' '); digest(p.data,p.len); putchar('\n');
}
int main(int argc,char **argv) {
    if (argc!=3) return 1;
    int emit=!strcmp(argv[1],"emit"), cold=!strcmp(argv[1],"cold");
    if (!cold && !emit && strcmp(argv[1],"paired")) return 2;
    if (strlen(argv[2])!=64) return 3;
    libdeflate_set_memory_allocator(mi_malloc,mi_free);
    if (!emit) printf("run %s %s\n",argv[2],argv[1]);
    uint32_t h[8];
    size_t got; int count=0;
    while ((got=fread(h,1,sizeof h,stdin))) {
        if (got!=sizeof h || h[0]>67108864 || h[1]>65536 || h[2]>134217728 || h[2]<h[1] ||
            !(h[3]==6 || h[3]==12) || h[4]>INT32_MAX || h[5]>=4 ||
            h[6]<4 || h[6]>1024 || h[6]%4 || h[7]>=4) abort();
        int level=h[3], id=h[4], offset=h[5], rounds=h[6], arm=h[7];
        unsigned char *p=malloc(h[0]+1), *q=malloc(h[2]+1);
        if (!p || !q || fread(p,1,h[0],stdin)!=h[0] || fread(q,1,h[1],stdin)!=h[1]) abort();
        Loan in={p,h[0],h[0]},pre={q,h[1],h[2]};
        size_t cap=libdeflate_deflate_compress_bound(NULL,in.len)+pre.len;
        if (cap<pre.capacity) cap=pre.capacity;
        if (!emit) stamp(id,level,offset,rounds,in,pre,cap);
        M *m=(!cold && !emit) || arm==0 ? create(level) : NULL;
        C *c=(!cold && !emit) || arm==2 ? libdeflate_alloc_compressor(level) : NULL;
        if (((!cold && !emit) || arm==2) && (!c || libdeflate_get_compression_level(c)!=level)) abort();
        if (emit) {
            batch(arm,level,in,pre,m,c,cap,1,2);
        } else if (cold) {
            if (count) abort();
            uint64_t start=cpu(), t=now();
            size_t size=batch(arm,level,in,pre,m,c,cap,1,0);
            uint64_t ns=now()-t, cost=cpu()-start;
            struct rusage usage;
            if (!ns || getrusage(RUSAGE_SELF,&usage)) abort();
            printf("first %d %zu %llu %ld %llu %d\n",arm,size,ns,usage.ru_maxrss,cost,threads());
            printf("post %d",arm);
            if (batch(arm,level,in,pre,m,c,cap,1,1)!=size) abort();
        } else {
            int n=32768/(in.len+1);
            if (n>512) n=512;
            if (n<1) n=1;
            size_t size[4];
            for (int i=0;i<4;i++) {
                printf("pre %d",i);
                size[i]=batch(i,level,in,pre,m,c,cap,1,1);
            }
            if (size[0]!=size[1] || size[2]!=size[3]) abort();
            const int rotation[]={0,1,3,2};
            for (int r=0;r<rounds;r++) {
                for (int j=0;j<4;j++) {
                    int role=(rotation[j]+r+offset)%4;
                    uint64_t start=cpu(), t=now();
                    size_t total=batch(role,level,in,pre,m,c,cap,n,0);
                    uint64_t ns=now()-t, cost=cpu()-start;
                    if (!ns || total!=size[role]*n) abort();
                    printf("batch %d %d %d %d %zu %llu %llu %d\n",r,j,role,n,total,ns,cost,threads());
                }
            }
            if (in.len && in.len<=8) lengths(level,in,pre,m,c,cap,size,offset,rounds);
            for (int i=0;i<4;i++) {
                printf("post %d",i);
                if (batch(i,level,in,pre,m,c,cap,1,1)!=size[i]) abort();
            }
        }
        if (!emit) stamp(id,level,offset,rounds,in,pre,cap);
        if (c) libdeflate_free_compressor(c);
        if (m) mechdeflate_context_destroy_v1(m);
        free(q); free(p); count++;
        if (fflush(stdout)) abort();
    }
    return !count || ferror(stdin) || ferror(stdout);
}
#endif
