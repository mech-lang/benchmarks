/* Count groups eligible for exact repeated-byte history insertion. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int count_file(const char *path)
{
    FILE *input = fopen(path, "rb");
    if (!input || fseek(input, 0, SEEK_END) != 0)
        return 1;
    long size = ftell(input);
    if (size < 16 || fseek(input, 0, SEEK_SET) != 0)
        return 1;
    unsigned char *data = malloc((size_t)size);
    if (!data || fread(data, 1, (size_t)size, input) != (size_t)size)
        return 1;
    fclose(input);
    const uint64_t end = (uint64_t)size - 4;
    uint64_t four_positions = 0;
    uint64_t constant = 0;
    for (uint64_t first = 0; first < end; first += 16384) {
        uint64_t stop = first + 16384 < end ? first + 16384 : end;
        uint64_t at = first == 0 ? 1 : first;
        while (at + 4 <= stop) {
            uint64_t word;
            memcpy(&word, data + at, sizeof(word));
            constant += ((word ^ (word >> 8)) & UINT64_C(0x0000ffffffffffff)) == 0;
            at += 4;
            four_positions++;
        }
    }
    printf("%s %llu %llu\n", path, (unsigned long long)four_positions,
           (unsigned long long)constant);
    free(data);
    return 0;
}

int main(int argc, char **argv)
{
    for (int arg = 1; arg < argc; arg++)
        if (count_file(argv[arg]))
            return 1;
    return 0;
}
