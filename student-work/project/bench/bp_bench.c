/* ECE 462/562 project - branch-behaviour microbenchmarks
 *
 * Each phase stresses one part of the predictor:
 *
 *   pattern   loop with a period-4 taken/not-taken pattern  -> BHT + history
 *   thr_br    data-dependent compare on random bytes (~50%) -> unpredictable
 *   thr_bl    same computation written branch-free          -> if-conversion
 *   bsearch   binary search, random keys                    -> unpredictable
 *   towers    recursive Towers of Hanoi                     -> calls / RAS
 *   qsort     recursive quicksort on random data            -> mixed
 *   interp    switch-based bytecode interpreter             -> indirect jumps
 *
 * Uses the course harness (metrics.h / hpm.h) so its output table has the
 * same columns as isp_bench.
 *
 * Build (inside the container, after `source env.sh`):
 *   riscv64-unknown-elf-gcc -std=gnu99 -O2 -fno-common -fno-builtin-printf \
 *     -march=rv64imafd -mabi=lp64d -mcmodel=medany -specs=htif_nano.specs \
 *     -I/workspace/course/benchmarks bp_bench.c -o bp_bench.riscv \
 *     -static -T htif.ld
 */

#include <stdint.h>
#include <stdio.h>

#include "metrics.h"

volatile uint64_t sink;

#define N_PAT    8192u
#define N_THR    8192u
#define N_SORTED 1024u
#define N_KEYS   2048u
#define HANOI_N  11
#define N_QS     1024u
#define N_INTERP 3000u

static volatile uint32_t opaque_seed = 12345u;
static volatile uint32_t opaque_thr  = 128u;

static uint32_t lcg_state;
static inline uint32_t lcg(void)
{
    lcg_state = lcg_state * 1664525u + 1013904223u;
    return lcg_state >> 8;
}

static uint8_t  bytes[N_THR];
static int32_t  pat_a[N_PAT], pat_b[N_PAT / 4], pat_c[N_PAT];
static uint32_t sorted[N_SORTED];
static uint32_t keys[N_KEYS];
static int32_t  qs[N_QS];
static uint8_t  prog[64];

/* ------------------------------------------------------------------ pattern */
/* Taken once every 4 iterations: a 1-bit counter mispredicts twice per
 * period, a 2-bit counter once, a history-indexed predictor ~never. Different
 * stores on each side keep gcc from if-converting the branch. */
static uint32_t __attribute__((noinline)) k_pattern(void)
{
    uint32_t i, nb = 0, nc = 0;
    for (i = 0; i < N_PAT; i++) {
        if ((i & 3u) == 0u)
            pat_b[nb++] = pat_a[i];
        else
            pat_c[nc++] = pat_a[i] + 1;
    }
    return nb * 3u + nc;
}

/* ---------------------------------------------------------- thr_br / thr_bl */
static uint64_t __attribute__((noinline)) k_thr_branchy(uint32_t t)
{
    uint64_t above = 0, below = 0;
    uint32_t i;
    for (i = 0; i < N_THR; i++) {
        uint32_t v = bytes[i];
        if (v > t)
            above += v;
        else
            below += v ^ 0x5au;
    }
    return above * 3u + below;
}

static uint64_t __attribute__((noinline)) k_thr_branchless(uint32_t t)
{
    uint64_t above = 0, below = 0;
    uint32_t i;
    for (i = 0; i < N_THR; i++) {
        uint64_t v = bytes[i];
        uint64_t m = -(uint64_t)(v > t);        /* all ones if v > t     */
        above += v & m;
        below += (v ^ 0x5au) & ~m;
    }
    return above * 3u + below;
}

/* ------------------------------------------------------------------ bsearch */
static uint64_t __attribute__((noinline)) k_bsearch(void)
{
    uint64_t found = 0;
    uint32_t k;
    for (k = 0; k < N_KEYS; k++) {
        uint32_t key = keys[k], lo = 0, hi = N_SORTED;
        while (lo < hi) {
            uint32_t mid = (lo + hi) >> 1;
            if (sorted[mid] < key)
                lo = mid + 1;
            else
                hi = mid;
        }
        found += lo;
    }
    return found;
}

/* ------------------------------------------------------------------- towers */
static uint32_t moves;
static void __attribute__((noinline)) hanoi(int n, int from, int to, int via)
{
    if (n == 0)
        return;
    hanoi(n - 1, from, via, to);
    moves += (uint32_t)(from * 3 + to);
    hanoi(n - 1, via, to, from);
}

/* -------------------------------------------------------------------- qsort */
static void __attribute__((noinline)) quicksort(int32_t *a, int lo, int hi)
{
    while (lo < hi) {
        int32_t p = a[(lo + hi) >> 1];
        int i = lo, j = hi;
        while (i <= j) {
            while (a[i] < p) i++;
            while (a[j] > p) j--;
            if (i <= j) {
                int32_t t = a[i]; a[i] = a[j]; a[j] = t;
                i++; j--;
            }
        }
        if (j - lo < hi - i) {            /* recurse on the smaller side */
            quicksort(a, lo, j);
            lo = i;
        } else {
            quicksort(a, i, hi);
            hi = j;
        }
    }
}

/* ------------------------------------------------------------------- interp */
/* Dense switch -> gcc emits a jump table, i.e. one jalr whose target changes
 * every bytecode. A BTB holds one target per jalr, so it mispredicts whenever
 * consecutive opcodes differ. */
enum { OP_ADD, OP_SUB, OP_XOR, OP_SHL, OP_SHR, OP_MUL3, OP_INC, OP_DEC };

static uint64_t __attribute__((noinline)) k_interp(void)
{
    uint64_t acc = 1;
    uint32_t r, pc;
    for (r = 0; r < N_INTERP / 64u; r++) {
        for (pc = 0; pc < 64u; pc++) {
            switch (prog[pc]) {
            case OP_ADD:  acc += pc;            break;
            case OP_SUB:  acc -= r;             break;
            case OP_XOR:  acc ^= 0x9e3779b9u;   break;
            case OP_SHL:  acc <<= 1;            break;
            case OP_SHR:  acc >>= 1;            break;
            case OP_MUL3: acc = acc + (acc << 1); break;
            case OP_INC:  acc++;                break;
            case OP_DEC:  acc--;                break;
            default:      acc = 0;              break;
            }
        }
    }
    return acc;
}

/* --------------------------------------------------------------------- init */
static void init(void)
{
    uint32_t i;
    lcg_state = opaque_seed;
    for (i = 0; i < N_PAT; i++) pat_a[i] = (int32_t)(lcg() & 0xffffu);
    for (i = 0; i < N_THR; i++) bytes[i] = (uint8_t)lcg();
    sorted[0] = lcg() & 7u;
    for (i = 1; i < N_SORTED; i++) sorted[i] = sorted[i - 1] + 1u + (lcg() & 15u);
    for (i = 0; i < N_KEYS; i++) keys[i] = lcg() % (sorted[N_SORTED - 1] + 8u);
    for (i = 0; i < N_QS; i++) qs[i] = (int32_t)(lcg() & 0xfffffu);
    for (i = 0; i < 64u; i++) prog[i] = (uint8_t)(lcg() & 7u);
}

int main(void)
{
    uint64_t ck = 0;
    uint32_t i;

    printf("bp_bench\n");
    hpm_setup();
    init();

    { BENCH_BEGIN(); sink = k_pattern();             BENCH_END("pattern"); }
    ck += sink;
    { BENCH_BEGIN(); sink = k_thr_branchy(opaque_thr);    BENCH_END("thr_br"); }
    ck += sink;
    { BENCH_BEGIN(); sink = k_thr_branchless(opaque_thr); BENCH_END("thr_bl"); }
    ck += sink;
    { BENCH_BEGIN(); sink = k_bsearch();             BENCH_END("bsearch"); }
    ck += sink;
    { BENCH_BEGIN(); hanoi(HANOI_N, 0, 2, 1); sink = moves; BENCH_END("towers"); }
    ck += sink;
    { BENCH_BEGIN(); quicksort(qs, 0, (int)N_QS - 1); sink = (uint64_t)qs[N_QS / 2];
      BENCH_END("qsort"); }
    ck += sink;
    for (i = 1; i < N_QS; i++)
        if (qs[i - 1] > qs[i]) { printf("QSORT FAILED\n"); return 1; }
    { BENCH_BEGIN(); sink = k_interp();              BENCH_END("interp"); }
    ck += sink;

    printf("CHECKSUM,%lu\n", (unsigned long)ck);
    return 0;
}
