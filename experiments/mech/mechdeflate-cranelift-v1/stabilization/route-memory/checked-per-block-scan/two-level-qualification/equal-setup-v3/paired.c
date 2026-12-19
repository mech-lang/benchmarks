// v3 uses the existing four matched roles and the same ownership boundary.
// All printing, hashing and inflate checks are outside the timed intervals.
#define PROFILE_DRIVER
#include "../integrity-1217/matched/paired.c"
#include <pthread/introspection.h>
#include <stdatomic.h>

static pthread_introspection_hook_t previous;
static _Atomic unsigned starts;

static void count_start(unsigned event, pthread_t thread, void *address, size_t size) {
    if (event == PTHREAD_INTROSPECTION_THREAD_START)
        atomic_fetch_add_explicit(&starts, 1, memory_order_relaxed);
    if (previous) previous(event, thread, address, size);
}

static uint64_t cpu(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t)) abort();
    return t.tv_sec * 1000000000ull + t.tv_nsec;
}

int main(void) {
    previous = pthread_introspection_hook_install(count_start);
    libdeflate_set_memory_allocator(mi_malloc, mi_free);
    uint32_t h[7];
    size_t got;
    while ((got = fread(h, 1, sizeof h, stdin))) {
        if (got != sizeof h || h[0] > 67108864 || h[1] > 65536 || h[2] > 134217728 ||
            h[2] < h[1] || (h[3] != 6 && h[3] != 12) || h[4] > h[0] ||
            !h[5] || h[5] > 512 || h[5] % 4 || !h[6] || h[6] > 4096) abort();
        int level = h[3];
        unsigned char *p = malloc(h[0]+1), *q = malloc(h[2]+1);
        if (!p || !q || fread(p,1,h[0],stdin) != h[0] || fread(q,1,h[1],stdin) != h[1]) abort();
        Loan in[] = {{p,h[0],h[0]}, {p,h[4],h[4]}}, pre = {q,h[1],h[2]};
        size_t cap[2], sizes[2][4];
        M *m = create(level);
        C *c = libdeflate_alloc_compressor(level);
        if (!c || libdeflate_get_compression_level(c) != level) abort();
        printf("case %d %u %u %u %u ",level,h[0],h[4],h[1],h[2]);
        digest(p,h[0]); putchar(' '); digest(q,h[1]); putchar('\n');
        for (int pass = 0; pass < 2; ++pass) {
            for (int k = 0; k <= (h[0] != h[4]); ++k) {
                cap[k] = libdeflate_deflate_compress_bound(NULL,in[k].len) + pre.len;
                if (cap[k] < pre.capacity) cap[k] = pre.capacity;
                for (int role = 0; role < 4; ++role) {
                    printf("check %d %d %d",pass,k,role);
                    size_t size = batch(role,level,in[k],pre,m,c,cap[k],1,1);
                    if (pass && sizes[k][role] != size) abort();
                    sizes[k][role] = size;
                }
                if (sizes[k][0] != sizes[k][1] || sizes[k][2] != sizes[k][3]) abort();
            }
            if (pass) break;
            const int order[] = {0,1,3,2};
            for (unsigned r = 0; r < h[5]; ++r) {
                for (int j = 0; j < 4; ++j) {
                    int role = (order[j]+r)%4;
                    size_t total = 0;
                    unsigned alternate = h[0] != h[4];
                    atomic_store(&starts, 0);
                    uint64_t c0 = cpu(), t = now();
                    for (unsigned i = 0; i < h[6]; ++i) {
                        unsigned k = i & alternate;
                        total += batch(role,level,in[k],pre,m,c,cap[k],1,0);
                    }
                    uint64_t elapsed = now()-t, used = cpu()-c0;
                    unsigned workers = atomic_load(&starts);
                    if (!elapsed || total != sizes[0][role]*((h[6]+1)/2) +
                                             sizes[alternate][role]*(h[6]/2)) abort();
                    printf("batch %u %d %d %u %zu %llu %llu %u\n",
                           r,j,role,h[6],total,elapsed,used,workers);
                }
            }
        }
        libdeflate_free_compressor(c);
        mechdeflate_context_destroy_v1(m);
        free(p); free(q);
        if (fflush(stdout)) abort();
    }
    return ferror(stdin) || ferror(stdout);
}
