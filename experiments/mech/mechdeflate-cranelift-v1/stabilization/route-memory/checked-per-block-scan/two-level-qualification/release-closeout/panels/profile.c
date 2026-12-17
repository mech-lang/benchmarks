// macOS arm64 development sampler. Never link this object into a timed worker.
#include <signal.h>
#include <sys/time.h>
#include <sys/ucontext.h>
#include <mach-o/dyld.h>
#ifdef PROFILE_CPU
#define CLOCK_SIGNAL SIGPROF
#define TIMER_KIND ITIMER_PROF
#define PERIOD_US 1000
#else
#define CLOCK_SIGNAL SIGALRM
#define TIMER_KIND ITIMER_REAL
#define PERIOD_US 250
#endif
#define main matched_entry
#include "matched.c"
#undef main

static uintptr_t pcs[65536];
static volatile sig_atomic_t samples;
static void tick(int sig,siginfo_t *info,void *frame) {
    (void)sig;
    (void)info;
    if (samples < (sig_atomic_t)(sizeof pcs/sizeof pcs[0])) {
        ucontext_t *u = (ucontext_t *)frame;
        pcs[samples] = (uintptr_t)u->uc_mcontext->__ss.__pc;
        samples++;
    }
}

int main(int argc,char **argv) {
    assert(argc==6);
    unsigned level=atoi(argv[1]),len=atoi(argv[2]),cap=atoi(argv[3]),calls=atoi(argv[4]),mode=atoi(argv[5]);
    assert(len<=67108864 && cap<=134217728 && calls>0 && mode<3);
    uint8_t *src=malloc(len+1),*pre=malloc(cap+1);
    assert(src && pre && fread(src,1,len,stdin)==len && getc(stdin)==EOF);
    libdeflate_set_memory_allocator(mi_malloc,mi_free);
    Case x={context(level),NULL,{src,len,len},{pre,0,cap},level,cap};
    printf("check ");
    size_t size=run(&x,0,1,1);
    putchar('\n');
    struct sigaction action={0};
    action.sa_flags=SA_SIGINFO|SA_RESTART;
    action.sa_sigaction=tick;
    assert(!sigemptyset(&action.sa_mask) && !sigaction(CLOCK_SIGNAL,&action,NULL));
    intptr_t slide=_dyld_get_image_vmaddr_slide(0);
    struct itimerval period={{0,PERIOD_US},{0,PERIOD_US}},off={{0,0},{0,0}};
    struct rusage before,after;
    assert(!getrusage(RUSAGE_SELF,&before));
    assert(!setitimer(TIMER_KIND,&period,NULL));
    if (mode<2) {
        size_t total=run(&x,mode,calls,0);
        assert(total==size*calls);
    } else {
        for (unsigned i=0;i<calls;i++) mechdeflate_context_destroy_v1(context(level));
    }
    assert(!setitimer(TIMER_KIND,&off,NULL));
    assert(!getrusage(RUSAGE_SELF,&after));
    printf("end ");
    assert(run(&x,0,1,1)==size);
    printf("\nprofile %u %u %d %ld %ld\n",level,calls,samples,after.ru_minflt-before.ru_minflt,after.ru_maxrss);
    for (sig_atomic_t j=0;j<samples;j++) printf("%" PRIxPTR "\n",pcs[j]-slide);
    mechdeflate_context_destroy_v1(x.m);
    free(pre);
    free(src);
    return samples==0;
}
