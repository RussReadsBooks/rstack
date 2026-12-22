/* Sanitized C99 kernel template: Structure-of-Arrays (SoA) inner loop with zero
 * heap allocation, hardware FMA enabled, and NaN/Inf guards kept intact.
 *
 * Compile locally (FMA on, NaN-safe; never blanket -ffast-math):
 *   cc -O3 -march=native -fno-math-errno -fno-trapping-math -shared -fPIC kernel.c -o libkernel.so -lm
 *
 * Cross-arch check before Linux cloud deploy (on macOS):
 *   clang -O3 -arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror -fsyntax-only kernel.c
 */
#include <math.h>
#include <stddef.h>

void integrate_soa(
    const double * __restrict__ x0,
    const double * __restrict__ v0,
    const double * __restrict__ k,
    const double * __restrict__ c,
    double * __restrict__ x_out,
    double * __restrict__ v_out,
    size_t n,
    int steps,
    double dt
) {
    for (size_t i = 0; i < n; ++i) {
        double x = x0[i];
        double v = v0[i];
        const double ki = k[i];
        const double ci = c[i];
        for (int s = 0; s < steps; ++s) {
            /* Semi-implicit Euler step: no trig, no allocations, auto-vectorizable. */
            double a = -ki * x - ci * v;
            v += a * dt;
            x += v * dt;
        }
        x_out[i] = x;
        v_out[i] = v;
    }
}
