/* evolve_sym.c  N KIND K GATES SECONDS SEED
 *
 * A search by small random changes for a circuit of at most GATES two-input gates that computes a symmetric function of
 * N inputs: KIND 0 is "at least K inputs are true", KIND 1 is "exactly K", and KIND 2 is any function of the number of true
 * inputs, K then being its values as bits (bit j for j true inputs). It keeps one circuit, changes one to three of
 * its numbers at random (a gate's first wire, its second wire, its table, or the wire the circuit is read at), and keeps
 * the changed circuit when it is right on at least as many inputs as before. Gates that the output does not rest on are
 * free to drift, which is what lets such a search move. It starts again from a random circuit after a long time without
 * gain. A circuit is evaluated on all inputs at once, one bit of a machine word for each input.
 *
 * It proves nothing when it finds nothing. When it finds a circuit that is right on every input it prints it as
 * (table, first wire, second wire), wires 0..N-1 being the inputs and bit 2a+b of the table the value for (a, b),
 * with only the gates the output rests on, renumbered. Whoever uses that circuit must check it again by other means.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define MAXW 8
#define MAXG 40
static int N, KIND, K, G, W, ROWS;
static uint64_t in_[16][MAXW], target[MAXW], rng_state;

static uint64_t rnd(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }

typedef struct { int a[MAXG], b[MAXG], t[MAXG], out; } circ;

static int score(const circ *c) {
    static uint64_t v[16 + MAXG][MAXW];
    for (int i = 0; i < N; i++) memcpy(v[i], in_[i], sizeof(uint64_t) * W);
    for (int g = 0; g < G; g++) {
        const uint64_t *x = v[c->a[g]], *y = v[c->b[g]]; int t = c->t[g];
        for (int w = 0; w < W; w++) {
            uint64_t r = 0;
            if (t & 1) r |= ~x[w] & ~y[w];
            if (t & 2) r |= ~x[w] & y[w];
            if (t & 4) r |= x[w] & ~y[w];
            if (t & 8) r |= x[w] & y[w];
            v[N + g][w] = r;
        }
    }
    int good = 0;
    for (int w = 0; w < W; w++) good += __builtin_popcountll(~(v[c->out][w] ^ target[w]));
    return good - (64 * W - ROWS);   /* the unused high bits of the last word always agree: both are kept at zero below */
}

static void random_circ(circ *c) {
    for (int g = 0; g < G; g++) { c->a[g] = rnd() % (N + g); c->b[g] = rnd() % (N + g); c->t[g] = rnd() % 16; }
    c->out = N + G - 1;
}

static void mutate(circ *c) {
    int k = 1 + rnd() % 3;
    while (k--) {
        int g = rnd() % G, what = rnd() % 10;
        if (what < 3) c->a[g] = rnd() % (N + g);
        else if (what < 6) c->b[g] = rnd() % (N + g);
        else if (what < 9) c->t[g] = rnd() % 16;
        else c->out = N + rnd() % G;
    }
}

static int cone(const circ *c, int *used) {
    memset(used, 0, sizeof(int) * (N + G)); used[c->out] = 1; int n = 0;
    for (int g = G - 1; g >= 0; g--) if (used[N + g]) { n++; used[c->a[g]] = 1; used[c->b[g]] = 1; }
    return n;
}

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "evolve N KIND K GATES SECONDS SEED\n"); return 2; }
    N = atoi(argv[1]); KIND = atoi(argv[2]); K = atoi(argv[3]); G = atoi(argv[4]); int seconds = atoi(argv[5]); rng_state = 0x9E3779B97F4A7C15ULL ^ (uint64_t) atoll(argv[6]) * 0xD1B54A32D192ED03ULL;
    if (N < 2 || N > 9 || G < 1 || G > MAXG) return 2;
    ROWS = 1 << N; W = (ROWS + 63) / 64;
    for (int x = 0; x < ROWS; x++) {
        int ones = __builtin_popcount(x), f = KIND == 0 ? ones >= K : KIND == 1 ? ones == K : (K >> ones) & 1;
        if (f) target[x / 64] |= 1ULL << (x % 64);
        for (int i = 0; i < N; i++) if ((x >> i) & 1) in_[i][x / 64] |= 1ULL << (x % 64);
    }
    /* In a last word that is not full, the high bits of every wire can become 1 through a table. Count only real rows: */
    uint64_t mask_last = ROWS % 64 ? (1ULL << (ROWS % 64)) - 1 : ~0ULL; (void) mask_last;
    if (ROWS % 64) { fprintf(stderr, "fewer than 64 rows: not supported\n"); return 2; }
    time_t t0 = time(NULL); circ cur, cand; int best_ever = 0, found = 0; unsigned long long evals = 0, restarts = 0;
    while (time(NULL) - t0 < seconds && !found) {
        random_circ(&cur); int s = score(&cur); unsigned long long since = 0; restarts++;
        while (since < 30000000ULL) {
            cand = cur; mutate(&cand); int sc = score(&cand); evals++; since++;
            if (sc >= s) { if (sc > s) since = 0; cur = cand; s = sc; }
            if (s > best_ever) best_ever = s;
            if (s == ROWS) { found = 1; break; }
            if ((evals & 0xFFFFF) == 0 && time(NULL) - t0 >= seconds) break;
        }
    }
    printf("N %d kind %d k %d gates %d: %llu circuits tried in %ld s, %llu starts, best was right on %d of %d inputs\n", N, KIND, K, G, evals, (long) (time(NULL) - t0), restarts, best_ever, ROWS);
    if (found) {
        int used[16 + MAXG], place[16 + MAXG], n = cone(&cur, used), next = N;
        for (int i = 0; i < N; i++) place[i] = i;
        printf("FOUND %d gates: [", n);
        for (int g = 0, first = 1; g < G; g++) if (used[N + g]) {
            place[N + g] = next++;
            printf("%s[%d, %d, %d]", first ? "" : ", ", cur.t[g], place[cur.a[g]], place[cur.b[g]]); first = 0;
        }
        printf("] read at wire %d\n", place[cur.out]);
    }
    return 0;
}
