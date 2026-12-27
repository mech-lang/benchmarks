// The CFAL register kernel treats each vector as eight independent FP32 lanes.
// An M1 executes each operation as two four-lane NEON operations.
#pragma once
#include <arm_neon.h>
#include <stdlib.h>
typedef struct { float32x4_t lo, hi; } __m256;

static inline __m256 _mm256_loadu_ps(const float *p) {
    return (__m256){vld1q_f32(p), vld1q_f32(p+4)};
}
static inline void _mm256_storeu_ps(float *p, __m256 v) {
    vst1q_f32(p, v.lo);
    vst1q_f32(p+4, v.hi);
}
static inline __m256 _mm256_broadcast_ss(const float *p) {
    float32x4_t value = vdupq_n_f32(*p);
    return (__m256){value, value};
}
static inline __m256 _mm256_fmadd_ps(__m256 a, __m256 b, __m256 c) {
    return (__m256){vfmaq_f32(c.lo, a.lo, b.lo), vfmaq_f32(c.hi, a.hi, b.hi)};
}
