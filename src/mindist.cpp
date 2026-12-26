// mindist: weight distribution of a linear code over GF(q) by listing every codeword.
// independent of the search code: it only reads a generator matrix.
//
// input file: first line "q n k", then k rows of n field elements.
// elements of GF(4), GF(8), GF(9) are integers whose base p digits are the coefficients of a
// polynomial in w, with w^2+w+1=0, w^3+w+1=0, w^2+2w+2=0 (the conway polynomials).
//
// usage: mindist file [threads]

#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <thread>

typedef unsigned char u8;
typedef uint64_t u64;

static int q, p, e, n, k;
static u8 addt[32][32], mult[32][32];

static void init_field() {
  for (int x = 2; x <= q; x++) if (q % x == 0) { p = x; break; }
  int t = 1; e = 0;
  while (t < q) { t *= p; e++; }
  if (t != q) { fprintf(stderr, "q is not a prime power\n"); exit(1); }
  int irr[5] = {0, 0, 0, 0, 0};
  if (q == 4) { irr[0] = 1; irr[1] = 1; }
  else if (q == 8) { irr[0] = 1; irr[1] = 1; irr[2] = 0; }
  else if (q == 9) { irr[0] = 2; irr[1] = 2; }
  else if (q == 16) { irr[0] = 1; irr[1] = 1; }
  else if (e > 1) { fprintf(stderr, "unsupported field\n"); exit(1); }
  for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
    if (e == 1) { addt[a][b] = (a + b) % p; mult[a][b] = (a * b) % p; continue; }
    int da[4], db[4], pr[8] = {0}, x = a, y = b, s = 0, pw = 1;
    for (int i = 0; i < e; i++) { da[i] = x % p; x /= p; db[i] = y % p; y /= p; }
    for (int i = 0; i < e; i++) { s += ((da[i] + db[i]) % p) * pw; pw *= p; }
    addt[a][b] = s;
    for (int i = 0; i < e; i++) for (int j = 0; j < e; j++) pr[i + j] = (pr[i + j] + da[i] * db[j]) % p;
    for (int dg = 2 * e - 2; dg >= e; dg--) {
      int c = pr[dg]; pr[dg] = 0;
      for (int i = 0; i < e; i++) pr[dg - e + i] = ((pr[dg - e + i] - c * irr[i]) % p + p) % p;
    }
    s = 0; pw = 1;
    for (int i = 0; i < e; i++) { s += pr[i] * pw; pw *= p; }
    mult[a][b] = s;
  }
}

static std::vector<std::vector<u8>> G;

// codewords with leading coefficient 1 at row `lead`, and the coefficient of row lead+1 fixed to c1
static void work(int lead, int c1, std::vector<u64>* dist) {
  int rest = k - lead - 2; // free rows after lead+1
  std::vector<u8> cw(n), tmp(n);
  for (int j = 0; j < n; j++) cw[j] = G[lead][j];
  if (lead + 1 < k) for (int j = 0; j < n; j++) cw[j] = addt[cw[j]][mult[c1][G[lead + 1][j]]];
  if (rest <= 0) {
    int wt = 0;
    for (int j = 0; j < n; j++) wt += cw[j] != 0;
    (*dist)[wt] += q - 1;
    return;
  }
  // odometer over the remaining coefficients, adding one row per step
  std::vector<int> digit(rest, 0);
  // row multiples: rm[i][c] = c * row
  std::vector<std::vector<std::vector<u8>>> rm(rest, std::vector<std::vector<u8>>(q, std::vector<u8>(n)));
  for (int i = 0; i < rest; i++) for (int c = 0; c < q; c++) for (int j = 0; j < n; j++) rm[i][c][j] = mult[c][G[lead + 2 + i][j]];
  // prefix sums: base[i] = contribution of digits i..rest-1
  std::vector<std::vector<u8>> base(rest + 1, std::vector<u8>(n));
  base[rest] = cw;
  for (int i = rest - 1; i >= 0; i--) base[i] = base[i + 1];
  while (true) {
    const u8* b = base[0].data();
    int wt = 0;
    for (int j = 0; j < n; j++) wt += b[j] != 0;
    (*dist)[wt] += q - 1;
    int i = 0;
    while (i < rest && digit[i] == q - 1) { digit[i] = 0; i++; }
    if (i == rest) break;
    digit[i]++;
    const u8* src = base[i + 1].data();
    const u8* r = rm[i][digit[i]].data();
    u8* dst = base[i].data();
    for (int j = 0; j < n; j++) dst[j] = addt[src[j]][r[j]];
    for (int t = i - 1; t >= 0; t--) base[t] = base[t + 1];
  }
}

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: mindist file [threads]\n"); return 1; }
  int threads = argc > 2 ? atoi(argv[2]) : 1;
  FILE* fp = fopen(argv[1], "r");
  if (!fp || fscanf(fp, "%d %d %d", &q, &n, &k) != 3) { fprintf(stderr, "bad file\n"); return 1; }
  init_field();
  G.assign(k, std::vector<u8>(n));
  for (int i = 0; i < k; i++) for (int j = 0; j < n; j++) {
    int x;
    if (fscanf(fp, "%d", &x) != 1 || x < 0 || x >= q) { fprintf(stderr, "bad entry\n"); return 1; }
    G[i][j] = x;
  }
  fclose(fp);
  // rank check by elimination
  {
    std::vector<std::vector<u8>> M = G;
    u8 inv[32];
    for (int a = 1; a < q; a++) for (int b = 1; b < q; b++) if (mult[a][b] == 1) inv[a] = b;
    u8 neg[32];
    for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) if (addt[a][b] == 0) neg[a] = b;
    int rank = 0;
    for (int col = 0; col < n && rank < k; col++) {
      int piv = -1;
      for (int i = rank; i < k; i++) if (M[i][col]) { piv = i; break; }
      if (piv < 0) continue;
      std::swap(M[rank], M[piv]);
      u8 iv = inv[M[rank][col]];
      for (int j = 0; j < n; j++) M[rank][j] = mult[M[rank][j]][iv];
      for (int i = 0; i < k; i++) if (i != rank && M[i][col]) {
        u8 c = neg[M[i][col]];
        for (int j = 0; j < n; j++) M[i][j] = addt[M[i][j]][mult[c][M[rank][j]]];
      }
      rank++;
    }
    if (rank != k) { printf("rank %d < k = %d\n", rank, k); return 2; }
  }
  std::vector<std::pair<int, int>> jobs;
  for (int lead = 0; lead < k; lead++) {
    if (lead + 1 < k) for (int c = 0; c < q; c++) jobs.push_back({lead, c});
    else jobs.push_back({lead, 0});
  }
  std::vector<std::vector<u64>> dists(threads, std::vector<u64>(n + 1, 0));
  std::vector<std::thread> th;
  for (int t = 0; t < threads; t++) th.emplace_back([&, t]() {
    for (size_t i = t; i < jobs.size(); i += threads) work(jobs[i].first, jobs[i].second, &dists[t]);
  });
  for (auto& x : th) x.join();
  std::vector<u64> dist(n + 1, 0);
  for (auto& d : dists) for (int i = 0; i <= n; i++) dist[i] += d[i];
  int dmin = 1;
  while (dmin <= n && !dist[dmin]) dmin++;
  printf("q=%d n=%d k=%d d=%d\n", q, n, k, dmin);
  printf("weights:");
  for (int i = 1; i <= n; i++) if (dist[i]) printf(" %d:%llu", i, (unsigned long long)dist[i]);
  printf("\n");
  return 0;
}
