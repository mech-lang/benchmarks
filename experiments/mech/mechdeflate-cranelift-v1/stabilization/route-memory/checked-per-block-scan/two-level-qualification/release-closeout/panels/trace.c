// Diagnostic single invocation. The runtime writes allocation counters before transfer.
#define main matched_entry
#include "matched.c"
#undef main

int main(int argc,char **argv) {
    assert(argc==5);
    unsigned level=atoi(argv[1]),len=atoi(argv[2]),prefix=atoi(argv[3]),cap=atoi(argv[4]);
    assert((level==6||level==12) && len<=67108864 && prefix<=65536 && cap>=prefix && cap<=134217728);
    uint8_t *src=malloc(len+1),*pre=malloc(cap+1);
    assert(src && pre && fread(src,1,len,stdin)==len && fread(pre,1,prefix,stdin)==prefix && getc(stdin)==EOF);
    Case x={context(level),NULL,{src,len,len},{pre,prefix,cap},level,cap};
    size_t n=run(&x,0,1,1);
    mechdeflate_context_destroy_v1(x.m);
    free(src);
    free(pre);
    struct rusage usage;
    assert(getrusage(RUSAGE_SELF,&usage)==0);
    printf(" %zu %ld %ld\n",n-prefix,usage.ru_minflt,usage.ru_maxrss);
    return 0;
}
