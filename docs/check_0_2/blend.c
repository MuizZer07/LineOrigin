/* 0.2 mixtures: which read positions of a blend come from the MC38 sample.
 *
 * Position i (0, 1, 2 ...) of a FASTQ file gets a number u in [0,1) from the seed and i alone. At share p the blend takes read i of the
 * MC38 file if u < p, otherwise read i of the background file. So both mates of a pair stay together, a blend has as many reads as each
 * source, and a smaller share is part of every larger one. Nothing is put one behind the other.
 *
 *   blend bins SEED FIRST2 EDGE1 ... EDGEn FD ... < reads.fastq    sequence lines, each to the descriptor of its bin of u. There are n+1
 *                                                                  bins and 2(n+1) descriptors: all reads, then only positions < FIRST2
 *   blend check RUN FIRST LAST ONE.fastq [TWO.fastq]              every record whole and of RUN, spot numbers rising within FIRST..LAST; prints the
 *                                                                  reads of each file, and the spots in one or both files
 *   blend mix SEED SHARE N MC38.fastq BACKGROUND.fastq             a real blend of the first N positions, as FASTQ
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static double number(uint64_t seed, uint64_t i) {                 /* splitmix64 */
    uint64_t z = seed * 0xD1342543DE82EF95ULL + i * 0x9E3779B97F4A7C15ULL + 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return (double)((z ^ (z >> 31)) >> 11) / 9007199254740992.0;
}
static void stop(const char *why) { fprintf(stderr, "blend: %s\n", why); exit(1); }

typedef struct { char *s[4]; size_t cap[4]; ssize_t len[4]; } rec;
static int next(rec *r, FILE *f) {
    for (int j = 0; j < 4; j++)
        if ((r->len[j] = getline(&r->s[j], &r->cap[j], f)) < 0) { if (j) stop("a FASTQ record is cut off"); return 0; }
    if (r->s[0][0] != '@' || r->s[2][0] != '+') stop("not FASTQ");
    return 1;
}

static uint64_t spot(rec *r, const char *run) {                   /* "@RUN.25 25 length=150" -> 25 */
    size_t k = strlen(run); char *p = r->s[0] + 1, *end;
    if (strncmp(p, run, k) || p[k] != '.' || p[k + 1] < '0' || p[k + 1] > '9') stop("a read name is not RUN.NUMBER");
    uint64_t v = strtoull(p + k + 1, &end, 10);
    if (*end != ' ') stop("a read name is not RUN.NUMBER");
    if (r->len[1] < 2 || r->len[1] != r->len[3]) stop("sequence and quality do not have the same length");
    return v;
}

int main(int n, char **a) {
    rec x = {0}, y = {0};
    if ((n == 6 || n == 7) && !strcmp(a[1], "check")) {
        uint64_t lo = strtoull(a[3], 0, 10), hi = strtoull(a[4], 0, 10), v[2] = {0, 0}, last[2] = {0, 0}, seen[2] = {0, 0}, spots = 0;
        FILE *f[2] = {0}; rec *r[2] = {&x, &y}; int files = n - 5, go[2] = {0, 0};
        for (int j = 0; j < files; j++) if (!(f[j] = fopen(a[5 + j], "r"))) stop("cannot open a file");
        int want[2] = {1, files == 2};
        for (;;) {
            for (int j = 0; j < files; j++) if (want[j]) {
                go[j] = next(r[j], f[j]);
                if (go[j]) { v[j] = spot(r[j], a[2]); if (v[j] <= last[j] || v[j] < lo || v[j] > hi) stop("spot numbers are out of order"); last[j] = v[j]; seen[j]++; }
            }
            if (!go[0] && !go[1]) break;
            spots++;
            want[0] = go[0] && (!go[1] || v[0] <= v[1]); want[1] = go[1] && (!go[0] || v[1] <= v[0]);
        }
        printf("%llu %llu %llu\n", (unsigned long long)seen[0], (unsigned long long)seen[1], (unsigned long long)spots);
        return 0;
    }
    if (n > 5 && !strcmp(a[1], "bins")) {
        uint64_t seed = strtoull(a[2], 0, 10), first = strtoull(a[3], 0, 10), i = 0;
        int e = 0; double edge[32]; FILE *out[66];
        while (4 + e < n && strchr(a[4 + e], '.')) { if (e == 32) stop("too many edges"); edge[e] = atof(a[4 + e]); e++; }
        if (n - 4 - e != 2 * (e + 1)) stop("wrong number of descriptors");
        for (int j = 0; j < 2 * (e + 1); j++) if (!(out[j] = fdopen(atoi(a[4 + e + j]), "w"))) stop("cannot open a descriptor");
        for (; next(&x, stdin); i++) {
            int b = 0; double u = number(seed, i);
            while (b < e && u >= edge[b]) b++;
            fwrite(x.s[1], 1, (size_t)x.len[1], out[b]);
            if (i < first) fwrite(x.s[1], 1, (size_t)x.len[1], out[e + 1 + b]);
        }
        for (int j = 0; j < 2 * (e + 1); j++) if (fclose(out[j])) stop("write failed");
        fprintf(stderr, "blend: %llu reads\n", (unsigned long long)i);
        return 0;
    }
    if (n == 7 && !strcmp(a[1], "mix")) {
        uint64_t seed = strtoull(a[2], 0, 10), want = strtoull(a[4], 0, 10), taken = 0; double p = atof(a[3]);
        FILE *f = fopen(a[5], "r"), *g = fopen(a[6], "r");
        if (!f || !g) stop("cannot open the sources");
        for (uint64_t i = 0; i < want; i++) {
            if (!next(&x, f) || !next(&y, g)) stop("a source is too short");
            int m = number(seed, i) < p; rec *r = m ? &x : &y; taken += (uint64_t)m;
            for (int j = 0; j < 4; j++) fwrite(r->s[j], 1, (size_t)r->len[j], stdout);
        }
        if (fflush(stdout)) stop("write failed");
        fprintf(stderr, "blend: %llu of %llu from MC38\n", (unsigned long long)taken, (unsigned long long)want);
        return 0;
    }
    stop("see the top of blend.c for the arguments");
}
