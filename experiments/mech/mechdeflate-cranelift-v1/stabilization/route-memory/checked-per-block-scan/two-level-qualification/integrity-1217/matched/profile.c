// Diagnostic binary only. Collect instruction locations without changing either codec.
#define PROFILE_DRIVER 1
#include "paired.c"
#include <pthread.h>
#include <signal.h>
#include <mach-o/dyld.h>
#include <dlfcn.h>
#include <stdatomic.h>
#include <unistd.h>
#include <sys/ucontext.h>
static pthread_t main_thread;
static volatile sig_atomic_t index_pc, active;
static _Atomic(uintptr_t) pc[40000];
static atomic_int done;
static void sample(int sig, siginfo_t *info, void *p) {
    (void)sig; (void)info;
    if (active && index_pc<40000) {
        ucontext_t *uc=p;
        pc[index_pc++]=(uintptr_t)uc->uc_mcontext->__ss.__pc;
    }
}
static void *tick(void *arg) {
    unsigned rng=471;
    while (!done) {
        rng=1664525*rng+1013904223;
        usleep(85+(rng>>25));
        pthread_kill(main_thread,SIGUSR1);
    }
    return arg;
}
int main(int argc, char **argv) {
    if (argc!=3) return 1;
    int role=atoi(argv[1]), target=atoi(argv[2]);
    if (role<0 || role>3 || target<200 || target>39000) return 2;
    uint32_t h[8];
    if (fread(h,sizeof h,1,stdin)!=1 || h[0]>67108864 || h[2]>134217728 || h[1]>h[2]) abort();
    int level=h[3];
    unsigned char *p=malloc(h[0]+1), *q=malloc(h[2]+1);
    if (!p || !q || fread(p,1,h[0],stdin)!=h[0] || fread(q,1,h[1],stdin)!=h[1]) abort();
    Loan in={p,h[0],h[0]}, pre={q,h[1],h[2]};
    libdeflate_set_memory_allocator(mi_malloc,mi_free);
    size_t cap=libdeflate_deflate_compress_bound(NULL,in.len)+pre.len;
    if (cap<pre.capacity) cap=pre.capacity;
    M *m=create(level);
    C *c=libdeflate_alloc_compressor(level);
    if (!c || libdeflate_get_compression_level(c)!=level) abort();
    struct sigaction sa={0};
    sa.sa_sigaction=sample;
    sa.sa_flags=SA_SIGINFO|SA_RESTART;
    sigemptyset(&sa.sa_mask);
    if (sigaction(SIGUSR1,&sa,NULL)) abort();
    size_t bytes=batch(role,level,in,pre,m,c,cap,1,1);
    pthread_t timer; main_thread=pthread_self();
    if (pthread_create(&timer,NULL,tick,NULL)) abort();
    unsigned calls=0;
    uint64_t start=now();
    while (index_pc<target) {
        active=1;
        size_t received=batch(role,level,in,pre,m,c,cap,1,0);
        active=0;
        if (bytes!=received || now()-start>120000000000ull) abort();
        ++calls;
    }
    done=1;
    pthread_join(timer,NULL);
    if (batch(role,level,in,pre,m,c,cap,1,1)!=bytes) abort();
    printf("%u %d\n",calls,index_pc);
    const uintptr_t base=(uintptr_t)_dyld_get_image_header(0);
    for (int i=0;i<index_pc;i++) {
        Dl_info info={0};
        if (!dladdr((void*)pc[i],&info)) {puts("external"); continue;}
        if ((uintptr_t)info.dli_fbase==base) printf("%lx\n",(unsigned long)(pc[i]-_dyld_get_image_vmaddr_slide(0)));
        else puts(info.dli_sname ? info.dli_sname : info.dli_fname);
    }
    libdeflate_free_compressor(c); mechdeflate_context_destroy_v1(m);
    free(q); free(p);
}
