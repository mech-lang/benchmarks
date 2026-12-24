// macOS process counters for diagnostic runs, separate from qualification.
// Build with cc -O2 -Wall -Wextra -o counters counters.c
// Run as ./counters /absolute/path/to/app argument new-stdout-file
#include <err.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <libproc.h>
#include <mach/mach_time.h>
#include <spawn.h>
#include <stdio.h>
#include <sys/event.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void check(int e, const char *op) {
    if (e != 0) {
        errno = e;
        err(1, "%s", op);
    }
}

int main(int argc, char **argv) {
    if (argc != 4)
        errx(1, "usage: counters /path/to/program argument output");
    int fd = open(argv[3], O_WRONLY | O_CREAT | O_EXCL, 0600);
    if (fd < 0)
        err(1, "output");
    int queue = kqueue();
    if (queue < 0)
        err(1, "kqueue");
    if (fcntl(queue, F_SETFD, FD_CLOEXEC) < 0)
        err(1, "close-on-exec");
    posix_spawn_file_actions_t actions;
    check(posix_spawn_file_actions_init(&actions), "actions");
    check(posix_spawn_file_actions_adddup2(&actions, fd, STDOUT_FILENO), "stdout");
    check(posix_spawn_file_actions_addclose(&actions, fd), "close");
    char *args[] = {argv[1], argv[2], NULL};
    char *env[] = {"PATH=/usr/bin:/bin", "LC_ALL=C", "LANG=C", "TZ=UTC", NULL};
    mach_timebase_info_data_t timebase;
    if (mach_timebase_info(&timebase) != KERN_SUCCESS)
        errx(1, "mach_timebase_info failed");
    double scale = (double)timebase.numer / timebase.denom / 1e9;
    pid_t child;
    uint64_t start = clock_gettime_nsec_np(CLOCK_MONOTONIC);
    check(posix_spawn(&child, argv[1], &actions, NULL, args, env), "spawn");
    posix_spawn_file_actions_destroy(&actions);
    struct kevent change, event;
    EV_SET(&change, child, EVFILT_PROC, EV_ADD | EV_ENABLE | EV_ONESHOT, NOTE_EXIT, 0, NULL);
    int result;
    do {
        result = kevent(queue, &change, 1, &event, 1, NULL);
    } while (result == -1 && errno == EINTR);
    // Sample while the terminated child's process record is still available.
    struct rusage_info_v4 info = {0};
    int rc = proc_pid_rusage(child, RUSAGE_INFO_V4, (rusage_info_t *)&info);
    int status;
    pid_t waited;
    do {
        waited = waitpid(child, &status, 0);
    } while (waited == -1 && errno == EINTR);
    uint64_t elapsed = clock_gettime_nsec_np(CLOCK_MONOTONIC) - start;
    if (waited != child || !WIFEXITED(status) || WEXITSTATUS(status) != 0)
        errx(1, "child process failed");
    if (result != 1 || (event.flags & EV_ERROR) || !(event.fflags & NOTE_EXIT)
            || rc != 0 || !info.ri_instructions || !info.ri_cycles)
        errx(1, "process counters unavailable");
    struct stat st;
    if (fstat(fd, &st) < 0)
        err(1, "stdout size");
    close(fd);
    close(queue);
    // elapsed seconds, bytes, user and system seconds, instructions, cycles,
    // peak physical footprint in bytes.
    printf("%.9f,%" PRId64 ",%.9f,%.9f,%" PRIu64 ",%" PRIu64 ",%" PRIu64 "\n",
           elapsed / 1e9, (int64_t)st.st_size, info.ri_user_time * scale,
           info.ri_system_time * scale, (uint64_t)info.ri_instructions,
           (uint64_t)info.ri_cycles, (uint64_t)info.ri_lifetime_max_phys_footprint);
    return 0;
}
