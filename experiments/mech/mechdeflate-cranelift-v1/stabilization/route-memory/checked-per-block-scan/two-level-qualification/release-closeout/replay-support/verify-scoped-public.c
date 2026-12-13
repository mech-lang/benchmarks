
#include <mechdeflate.h>
#include <assert.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

struct job {
    const char *input;
    const char *output;
    uint64_t budget;
};

static void *encode(void *argument) {
    const struct job *job = argument;
    FILE *file = fopen(job->input, "rb");
    assert(file && fseek(file, 0, SEEK_END) == 0);
    const long size = ftell(file);
    assert(size > 1024L * 1024L && fseek(file, 0, SEEK_SET) == 0);
    uint8_t *data = malloc((size_t) size);
    assert(data && fread(data, 1, (size_t) size, file) == (size_t) size);
    assert(fclose(file) == 0);
    const mechdeflate_loan_v1 input = {data, (size_t) size, (size_t) size};
    const mechdeflate_loan_v1 prefix = {NULL, 0, 0};
    mechdeflate_context_v1 *context = NULL;
    assert(mechdeflate_context_create_level_v1(6, UINT64_MAX, job->budget, 65536, &context).class_code == MECHDEFLATE_OK);
    mechdeflate_result_v1 result;
    assert(mechdeflate_result_init_v1(&result).class_code == MECHDEFLATE_OK);
    assert(mechdeflate_invoke_v1(context, input, prefix, &result).class_code == MECHDEFLATE_OK);
    mechdeflate_loan_v1 view = mechdeflate_result_view_v1(&result);
    assert(view.data && view.data != data && view.len && view.len <= view.capacity);
    file = fopen(job->output, "wb");
    assert(file && fwrite(view.data, 1, view.len, file) == view.len);
    assert(fclose(file) == 0);
    mechdeflate_context_destroy_v1(context);
    assert(mechdeflate_result_release_v1(&result).class_code == MECHDEFLATE_OK);
    free(data);
    return NULL;
}

int main(int argc, char **argv) {
    assert(argc == 3);
    struct job jobs[] = {
        {argv[1], "large-one.deflate", 1ULL << 30},
        {argv[2], "large-two.deflate", 1ULL << 30},
        {argv[2], "tight-budget.deflate", 8ULL << 20},
    };
    pthread_t threads[2];
    for (size_t i = 0; i < 2; ++i) {
        assert(pthread_create(&threads[i], NULL, encode, &jobs[i]) == 0);
    }
    for (size_t i = 0; i < 2; ++i) {
        assert(pthread_join(threads[i], NULL) == 0);
    }
    encode(&jobs[2]);
    return 0;
}
