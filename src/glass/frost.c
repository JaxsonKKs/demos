/* Grows window frost: curved ferns that branch, branch again and stop when they run into each other.
   gcc -O3 -march=native -ffast-math frost.c -o frost -lm && ./frost 4096 2368 7 frost.pgm grown.pgm
   frost.pgm = how thick the ice is     grown.pgm = when each spot froze (dark = first) */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct { float x, y, a, k, dk, left, speed, due, run; int lv, id, side; } Tip;
static unsigned long long s = 1; static float rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 40) / 16777216.f; }
static float gau(void) { return sqrtf(-2 * logf(rnd() + 1e-7f)) * cosf(6.2832f * rnd()); }
int W, H; float *D, *T; int *O; Tip *q; int n = 0, cap = 0;
static void push(Tip t) { if (n == cap) { cap = cap ? cap * 2 : 1 << 16; q = realloc(q, cap * sizeof(Tip)); } q[n++] = t; }
static void dab(float x, float y, float r, float v, float t) {
  int R = (int)ceilf(r * 2.2f); for (int j = (int)y - R; j <= (int)y + R; j++) for (int i = (int)x - R; i <= (int)x + R; i++) if (i >= 0 && j >= 0 && i < W && j < H) {
    float d = ((i - x) * (i - x) + (j - y) * (j - y)) / (r * r), w = v * expf(-d); int p = j * W + i; if (w > D[p]) D[p] = w; if (w > .05f && t < T[p]) T[p] = t; } }
int main(int c, char **v) {
  W = atoi(v[1]); H = atoi(v[2]); s = 88172645463325252ULL ^ (atoi(v[3]) * 2654435761ULL); for (int i = 0; i < 20; i++) rnd();
  D = calloc(W * H, 4); T = malloc(W * H * 4); O = calloc(W * H, 4); for (int i = 0; i < W * H; i++) T[i] = 1e9f; int id = 1; float u = W / 4096.f;
  int seeds = 60; for (int i = 0; i < seeds; i++) { float x = rnd() * W, y = rnd() * H, a = rnd() * 6.283f, born = rnd() * rnd() * 520 * u; int m = 1 + (int)(rnd() * 5);
    for (int j = 0; j < m; j++) { Tip t = {x, y, a + (j - m / 2) * (.42f + .3f * rnd()), gau() * .0007f / u, 0, (700 + 1900 * rnd()) * u, 1.f, born, 0, 0, id++, 0}; push(t); } }
  /* always advance whichever tip is due next, in slices of time */
  for (float now = 0; now < 5200 * u; now += 1) {
    if (rnd() < .11f / u) { int x = 8 + rnd() * (W - 16), y = 8 + rnd() * (H - 16), ok = 1; for (int j = -7; j <= 7 && ok; j += 2) for (int i = -7; i <= 7; i += 2) if (O[(y + j) * W + x + i]) { ok = 0; break; }   /* bare glass left: a new crystal starts there */
      if (ok) { float a = rnd() * 6.283f; int k = 1 + (int)(rnd() * 3); for (int j = 0; j < k; j++) { Tip t = {x, y, a + j * (1.f + rnd()), gau() * .0009f / u, 0, (200 + 900 * rnd()) * u, 1.f, now, 0, 0, id++, 0}; push(t); } } }
    int m = n; for (int i = 0; i < m; i++) { Tip *t = &q[i]; if (t->left <= 0 || t->due > now) continue; t->due += 1 / t->speed;
      float st = 1.f; t->dk += gau() * (t->lv ? .00002f : .000026f) / u; t->dk *= .985f; t->k += t->dk; t->k *= t->lv ? .99f : .9965f; t->a += t->k * st + gau() * (t->lv ? .012f : .006f); t->x += cosf(t->a) * st; t->y += sinf(t->a) * st; t->left -= st; t->run += st;
      if (t->x < -40 || t->y < -40 || t->x > W + 40 || t->y > H + 40) { t->left = 0; continue; }
      int ax = (int)(t->x + cosf(t->a) * 2.2f), ay = (int)(t->y + sinf(t->a) * 2.2f), px = (int)t->x, py = (int)t->y; float clr = t->lv == 0 ? 6 : t->lv == 1 ? 3 : 0;
      if (ax >= 0 && ay >= 0 && ax < W && ay < H) { int o = O[ay * W + ax]; if (o && o != t->id && t->run > (t->lv ? 3.5f : 8)) { t->left = 0; continue; } }
      if (clr && t->run > 12) { int bx = (int)(t->x + cosf(t->a) * clr), by = (int)(t->y + sinf(t->a) * clr); if (bx >= 0 && by >= 0 && bx < W && by < H) { int o = O[by * W + bx]; if (o && o != t->id) { t->left = 0; continue; } } }
      if (px >= 0 && py >= 0 && px < W && py < H) O[py * W + px] = t->id;
      float f = t->left < 60 ? t->left / 60 : 1; dab(t->x, t->y, (t->lv == 0 ? 2.1f : t->lv == 1 ? 1.25f : .85f) * u * (.55f + .45f * f), (t->lv == 0 ? 1.f : t->lv == 1 ? .8f : .56f) * (.72f + .28f * f) * (.86f + .14f * rnd()), now);
      Tip p = *t; float gap = (p.lv == 0 ? 7.5f : 5.2f) * u; if (p.lv < 3 && fmodf(p.run, gap) < st && p.run > 4 * u) for (int sd = -1; sd <= 1; sd += 2) { if (rnd() < (p.lv == 2 ? .55f : .06f)) continue;
          Tip b = p; b.lv++; b.id = id++; b.side = sd; b.run = 0; b.dk = 0; b.a = p.a + sd * (.98f + .10f * gau()); b.k = p.k * .5f - sd * (.0011f + .0010f * rnd()) / u; b.speed = p.speed * (p.lv == 0 ? .34f + .10f * rnd() : .42f); b.left = (p.lv == 0 ? 80 + 330 * rnd() * rnd() : p.lv == 1 ? 18 + 46 * rnd() : 5 + 6 * rnd()) * u; b.due = now + 1; push(b); } }
    if (((int)now & 63) == 0) { int k = 0; for (int i = 0; i < n; i++) if (q[i].left > 0) q[k++] = q[i]; n = k; } }
  float mx = 0; for (int i = 0; i < W * H; i++) if (T[i] < 1e8f && T[i] > mx) mx = T[i];
  unsigned char *b = malloc(W * H); FILE *f = fopen(v[4], "wb"); fprintf(f, "P5 %d %d 255\n", W, H); for (int i = 0; i < W * H; i++) b[i] = (unsigned char)(fminf(1, D[i]) * 255); fwrite(b, 1, W * H, f); fclose(f);
  f = fopen(v[5], "wb"); fprintf(f, "P5 %d %d 255\n", W, H); for (int i = 0; i < W * H; i++) b[i] = T[i] > 1e8f ? 255 : (unsigned char)(T[i] / mx * 254); fwrite(b, 1, W * H, f); fclose(f); return 0; }
