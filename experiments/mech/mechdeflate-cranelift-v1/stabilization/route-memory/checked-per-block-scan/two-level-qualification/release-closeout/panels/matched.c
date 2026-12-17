// Diagnostic only. Rotate the four lifetime policies in one process.
// Output allocation, prefix copy, compression and release stay inside every arm.
#include "mechdeflate.h"
#include "libdeflate.h"
#include <CommonCrypto/CommonDigest.h>
#include <assert.h>
#include <inttypes.h>
#include <mach/mach_time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <zlib.h>
#ifdef NDEBUG
#error "Checks required"
#endif

extern void *mi_malloc(size_t);
extern void mi_free(void *);
typedef mechdeflate_context_v1 Mech;
typedef struct libdeflate_compressor Peer;
extern int libdeflate_get_compression_level(Peer *);
typedef mechdeflate_loan_v1 Loan;
typedef struct {
    Mech *m;
    Peer *c;
    Loan input, prefix;
    unsigned level;
    size_t capacity;
} Case;

static void check(mechdeflate_status_v1 s) {
    if (s.class_code != MECHDEFLATE_OK) {
        fprintf(stderr,"Mech error %" PRIu64 "\n",(uint64_t)s.class_code);
        abort();
    }
}

static Mech *context(unsigned level) {
    Mech *ctx = NULL;
    check(mechdeflate_context_create_level_v1(level,UINT64_MAX,UINT64_C(1)<<30,UINT64_C(1)<<20,&ctx));
    return ctx;
}

static void digest(const uint8_t *bytes,size_t n) {
    unsigned char hash[CC_SHA256_DIGEST_LENGTH];
    assert(n < UINT32_MAX && CC_SHA256(bytes,(CC_LONG)n,hash));
    for (int i=0;i<CC_SHA256_DIGEST_LENGTH;i++) printf("%02x",hash[i]);
}

static void validate(Case *x,Loan out) {
    Loan src=x->input, pre=x->prefix;
    assert(out.data && out.data!=src.data && out.data!=pre.data);
    assert(out.len>pre.len && out.len<=out.capacity && !memcmp(pre.data,out.data,pre.len));
    uint8_t *raw=malloc(src.len+1);
    assert(raw);
    z_stream s={0};
    s.next_in=(Bytef *)out.data+pre.len;
    s.avail_in=(uInt)(out.len-pre.len);
    s.next_out=raw;
    s.avail_out=(uInt)(src.len+1);
    assert(inflateInit2(&s,-MAX_WBITS)==Z_OK && inflate(&s,Z_FINISH)==Z_STREAM_END);
    assert(!s.avail_in && s.total_out==src.len && !memcmp(raw,src.data,src.len));
    assert(inflateEnd(&s)==Z_OK);
    free(raw);
    digest(out.data+pre.len,out.len-pre.len);
    putchar(' ');
    digest(src.data,src.len);
    putchar(' ');
    digest(pre.data,pre.len);
}

static size_t run(Case *x,unsigned role,unsigned count,int verify) {
    size_t total=0;
    for(unsigned i=0;i<count;i++) {
        if(role<2) {
            Mech *m=role?context(x->level):x->m;
            mechdeflate_result_v1 r;
            check(mechdeflate_result_init_v1(&r));
            check(mechdeflate_invoke_v1(m,x->input,x->prefix,&r));
            Loan v=mechdeflate_result_view_v1(&r);
            assert(v.data && v.len>x->prefix.len && v.len<=v.capacity);
            if(verify) validate(x,v);
            total+=v.len;
            check(mechdeflate_result_release_v1(&r));
            if(role==1) mechdeflate_context_destroy_v1(m);
        } else {
            Peer *c=role==3?libdeflate_alloc_compressor(x->level):x->c;
            uint8_t *buffer=mi_malloc(x->capacity);
            assert(c && buffer);
            memcpy(buffer,x->prefix.data,x->prefix.len);
            size_t n=libdeflate_deflate_compress(c,x->input.data,x->input.len,
                         buffer+x->prefix.len,x->capacity-x->prefix.len);
            assert(n && n<=x->capacity-x->prefix.len);
            total+=n+x->prefix.len;
            if(verify) validate(x,(Loan){buffer,n+x->prefix.len,x->capacity});
            mi_free(buffer);
            if(role==3) libdeflate_free_compressor(c);
        }
    }
    return total;
}

int main(int argc,char **argv) {
    assert(argc==7);
    unsigned level=atoi(argv[1]),len=atoi(argv[2]),prefix=atoi(argv[3]);
    unsigned cap=atoi(argv[4]),rounds=atoi(argv[5]),offset=atoi(argv[6]);
    assert((level==6||level==12) && len<=67108864 && prefix<=65536 && cap>=prefix && cap<=134217728);
    assert(rounds>=4 && !(rounds%4));
    mach_timebase_info_data_t scale;
    assert(mach_timebase_info(&scale)==KERN_SUCCESS);
    uint8_t *src=malloc(len+1),*pre=malloc(cap+1);
    assert(src && pre && fread(src,1,len,stdin)==len && fread(pre,1,prefix,stdin)==prefix && getc(stdin)==EOF);
    libdeflate_set_memory_allocator(mi_malloc,mi_free);
    size_t capacity=libdeflate_deflate_compress_bound(NULL,len)+prefix;
    if (capacity<cap) capacity=cap;
    Case x={NULL,NULL,{src,len,len},{pre,prefix,cap},level,capacity};
    printf("clock %u %u\n",scale.numer,scale.denom);
    unsigned order[]={0,1,3,2}, count=32768/(len+1);
    if (count<1) count=1;
    if (count>512) count=512;
    size_t sizes[4]={0};
    for (unsigned j=0;j<4;j++) {
        unsigned a=(order[j]+offset)%4;
        uint64_t start=mach_absolute_time();
        // Even the very first direct compression can finish inside one tick.
        // Time initialization through first answer. Do not subtract setup.
        if (a==0) x.m=context(level);
        if (a==2) x.c=libdeflate_alloc_compressor(level);
        sizes[a]=run(&x,a,1,0);
        uint64_t stop=mach_absolute_time();
        printf("context-to-answer %u %" PRIu64 " %zu\n",a,stop-start,sizes[a]-prefix);
    }
    assert(x.c && libdeflate_get_compression_level(x.c)==(int)level);
    assert(sizes[0]==sizes[1] && sizes[2]==sizes[3]);
    for (int pass=0;pass<2;pass++) {
        for (unsigned j=0;j<4;j++) {
            unsigned a=(order[j]+offset)%4;
            printf("verify %d %u ",pass,a);
            assert(run(&x,a,1,1)==sizes[a]);
            putchar('\n');
        }
        fflush(stdout);
        if (pass) break;
        for (unsigned r=0;r<rounds;r++) {
            for (unsigned j=0;j<4;j++) {
                unsigned a=(order[j]+r+offset)%4;
                uint64_t start=mach_absolute_time();
                size_t n=run(&x,a,count,0);
                uint64_t elapsed=mach_absolute_time()-start;
                printf("batch %u %u %u %u %zu %" PRIu64 "\n",r,j,a,count,n,elapsed);
                assert(elapsed && n==count*sizes[a]);
            }
        }
    }
    libdeflate_free_compressor(x.c);
    mechdeflate_context_destroy_v1(x.m);
    free(pre);
    free(src);
    struct rusage usage;
    assert(getrusage(RUSAGE_SELF,&usage)==0);
    printf("peak %ld\n",usage.ru_maxrss);
    return 0;
}
