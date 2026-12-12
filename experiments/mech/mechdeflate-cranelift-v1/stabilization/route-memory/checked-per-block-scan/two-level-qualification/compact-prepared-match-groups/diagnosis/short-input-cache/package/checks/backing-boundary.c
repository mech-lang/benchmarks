#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main production_consumer_main
#include "production-consumer.c"
#undef main
#pragma clang diagnostic pop

int main(void) {
    uint8_t input[515];
    for (size_t i = 0; i < sizeof input; i++) {
        input[i] = (uint8_t)((i * 21 + i / 37) % 73);
    }
    const size_t lengths[] = {7, 8, 128, 256, 320, 512, 514, 515};
    for (size_t i = 0; i < sizeof lengths / sizeof lengths[0]; i++) {
        const size_t length = lengths[i];
        const mechdeflate_loan_v1 data = {input, length, sizeof input};
        check_limits(12, data);
    }
    return 0;
}
