/* Exact constant-weight Ulam codes A_U(n, d, ell) by maximum clique.
 *
 * Vertices are the permutations of [n] with LIS exactly n - ell (weight ell).
 * Two vertices are adjacent when LCS <= n - d, equivalently when the
 * scale-two Ulam distance is at least 2d.  The parameter d is therefore the
 * LCS-gap, half the minimum Ulam distance of the code.
 *
 * Usage:
 *   ./ulam_clique n ell d [print_code] [node_limit]
 *
 * n must lie in 1..8.  A trailing '+' on A_U means the node limit was hit
 * and the reported size is only a lower bound.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 8
#define MAXV 12000
#define MAXC 256

static int N;
static uint8_t perms[40320][MAXN];
static uint8_t inv_perms[40320][MAXN];
static int n_perms = 0;

static int lis_len(const uint8_t *p, int n) {
    uint8_t tail[MAXN];
    int len = 0;
    for (int i = 0; i < n; i++) {
        uint8_t x = p[i];
        int j = 0;
        while (j < len && tail[j] < x) j++;
        tail[j] = x;
        if (j == len) len++;
    }
    return len;
}

static int lcs_pair(int a, int b) {
    /* LCS(p_a, p_b) = LIS(inv_a composed with p_b). */
    uint8_t tail[MAXN];
    int len = 0;
    const uint8_t *ia = inv_perms[a];
    const uint8_t *pb = perms[b];
    for (int i = 0; i < N; i++) {
        uint8_t x = ia[pb[i]];
        int j = 0;
        while (j < len && tail[j] < x) j++;
        tail[j] = x;
        if (j == len) len++;
    }
    return len;
}

static void gen_perms(int target_lis) {
    uint8_t p[MAXN];
    for (int i = 0; i < N; i++) p[i] = (uint8_t)i;
    n_perms = 0;
    while (1) {
        if (lis_len(p, N) == target_lis) {
            for (int i = 0; i < N; i++) {
                perms[n_perms][i] = p[i];
                inv_perms[n_perms][p[i]] = (uint8_t)i;
            }
            n_perms++;
        }
        int i = N - 2;
        while (i >= 0 && p[i] >= p[i + 1]) i--;
        if (i < 0) break;
        int j = N - 1;
        while (p[j] <= p[i]) j--;
        uint8_t tmp = p[i];
        p[i] = p[j];
        p[j] = tmp;
        for (int l = i + 1, r = N - 1; l < r; l++, r--) {
            tmp = p[l];
            p[l] = p[r];
            p[r] = tmp;
        }
    }
}

/* Tomita MCQ maximum clique with bitset adjacency.  Scratch arrays are
 * static so that recursive calls do not overflow the process stack. */
static int V;
static int W;
static uint64_t *adj;

static int best_sz;
static int best_clique[MAXC];
static int cur_clique[MAXC];
static long long nodes_visited;
static long long node_limit = 50000000LL;
static int timed_out = 0;

/* Per-depth scratch so recursive calls do not clobber a parent frame. */
static int order_pool[MAXC][MAXV];
static int color_pool[MAXC][MAXV];
static int rem_pool[MAXC][MAXV];
static int next_pool[MAXC][MAXV];
static int cls_pool[MAXC][MAXV];

static void expand(int *cand, int n_cand, int depth) {
    if (timed_out) return;
    if (depth >= MAXC) {
        timed_out = 1;
        return;
    }
    nodes_visited++;
    if (nodes_visited > node_limit) {
        timed_out = 1;
        return;
    }
    if (n_cand == 0) {
        if (depth > best_sz) {
            best_sz = depth;
            memcpy(best_clique, cur_clique, (size_t)depth * sizeof(int));
        }
        return;
    }

    int *order_buf = order_pool[depth];
    int *color_buf = color_pool[depth];
    int *rem_buf = rem_pool[depth];
    int *next_cand_buf = next_pool[depth];
    int *cls_buf = cls_pool[depth];

    int n_ord = 0;
    memcpy(rem_buf, cand, (size_t)n_cand * sizeof(int));
    int n_rem = n_cand;
    int c = 0;
    while (n_rem > 0) {
        c++;
        int next_rem_cnt = 0;
        int cls_cnt = 0;
        for (int i = 0; i < n_rem; i++) {
            int v = rem_buf[i];
            const uint64_t *av = adj + (size_t)v * W;
            int conflict = 0;
            for (int k = 0; k < cls_cnt; k++) {
                int u = cls_buf[k];
                if (av[u >> 6] & (1ULL << (u & 63))) {
                    conflict = 1;
                    break;
                }
            }
            if (!conflict) {
                cls_buf[cls_cnt++] = v;
                order_buf[n_ord] = v;
                color_buf[n_ord] = c;
                n_ord++;
            } else {
                rem_buf[next_rem_cnt++] = v;
            }
        }
        n_rem = next_rem_cnt;
    }

    for (int i = n_ord - 1; i >= 0; i--) {
        if (depth + color_buf[i] <= best_sz) return;
        int v = order_buf[i];
        cur_clique[depth] = v;
        const uint64_t *av = adj + (size_t)v * W;
        int nc = 0;
        for (int j = 0; j < i; j++) {
            int u = order_buf[j];
            if (av[u >> 6] & (1ULL << (u & 63))) {
                next_cand_buf[nc++] = u;
            }
        }
        expand(next_cand_buf, nc, depth + 1);
        if (timed_out) return;
    }
}

static void usage(const char *prog) {
    fprintf(stderr, "Usage: %s n ell d [print_code] [node_limit]\n", prog);
    fprintf(stderr, "  n in 1..8, ell = weight, d = minimum LCS-gap (Ulam distance >= 2d)\n");
}

int main(int argc, char **argv) {
    if (argc < 4) {
        usage(argv[0]);
        return 1;
    }
    N = atoi(argv[1]);
    int ell = atoi(argv[2]);
    int d = atoi(argv[3]);
    int print_code = (argc >= 5) ? atoi(argv[4]) : 0;
    if (argc >= 6) node_limit = atoll(argv[5]);

    if (N < 1 || N > MAXN) {
        fprintf(stderr, "n must be in 1..%d\n", MAXN);
        return 1;
    }
    if (ell < 0 || ell > N || d < 1 || d > N) {
        fprintf(stderr, "need 0 <= ell <= n and 1 <= d <= n\n");
        return 1;
    }

    int target_lis = N - ell;
    int max_lcs = N - d;

    gen_perms(target_lis);
    V = n_perms;
    if (V > MAXV) {
        printf("n=%d ell=%d d=%d V=%d (too many vertices > %d)\n", N, ell, d, V, MAXV);
        return 0;
    }
    W = (V + 63) / 64;
    adj = (uint64_t *)calloc((size_t)V * (size_t)W, sizeof(uint64_t));
    int *deg = (int *)calloc((size_t)V, sizeof(int));
    if ((V > 0 && adj == NULL) || (V > 0 && deg == NULL)) {
        fprintf(stderr, "out of memory\n");
        return 1;
    }

    for (int i = 0; i < V; i++) {
        uint64_t *ai = adj + (size_t)i * W;
        for (int j = i + 1; j < V; j++) {
            if (lcs_pair(i, j) <= max_lcs) {
                ai[j >> 6] |= (1ULL << (j & 63));
                adj[(size_t)j * W + (i >> 6)] |= (1ULL << (i & 63));
                deg[i]++;
                deg[j]++;
            }
        }
    }

    int *cand = (int *)malloc((size_t)V * sizeof(int));
    if (V > 0 && cand == NULL) {
        fprintf(stderr, "out of memory\n");
        return 1;
    }
    for (int i = 0; i < V; i++) cand[i] = i;
    for (int i = 1; i < V; i++) {
        int key = cand[i], j = i - 1;
        while (j >= 0 && deg[cand[j]] < deg[key]) {
            cand[j + 1] = cand[j];
            j--;
        }
        cand[j + 1] = key;
    }

    best_sz = 0;
    nodes_visited = 0;
    timed_out = 0;
    expand(cand, V, 0);

    printf("n=%d ell=%d d=%d (r=%d) |S_U|=%d A_U=%d%s nodes=%lld\n",
           N, ell, d, 2 * ell - d, V, best_sz, timed_out ? "+" : "", nodes_visited);

    if (print_code) {
        for (int i = 0; i < best_sz; i++) {
            int idx = best_clique[i];
            printf("  [");
            for (int k = 0; k < N; k++)
                printf("%d%s", perms[idx][k] + 1, k + 1 == N ? "" : ",");
            printf("]\n");
        }
    }

    free(adj);
    free(deg);
    free(cand);
    return timed_out ? 2 : 0;
}
