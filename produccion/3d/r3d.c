// El Valle de Wini - 3D renderer (SDF raymarching).
// usage: r3d scene.bin f0 f1  > raw rgb24 frames on stdout
// Scene file: int32 W, H, nframes, then nframes * FRAME_FLOATS floats (see tl.py).
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 mulv(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 nrm(v3 a) { return mul(a, 1.0f / len(a)); }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline v3 mixv(v3 a, v3 b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float smst(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float smin(float a, float b, float k) { float h = fmaxf(k - fabsf(a - b), 0) / k; return fminf(a, b) - h * h * k * 0.25f; }
static inline float smax(float a, float b, float k) { return -smin(-a, -b, k); }
static inline v3 srgb(float r, float g, float b) { return V(powf(r, 2.2f), powf(g, 2.2f), powf(b, 2.2f)); }
static inline v3 srgbv(v3 c) { return srgb(c.x, c.y, c.z); }
static inline v3 rotY(v3 p, float a) { float c = cosf(a), s = sinf(a); return V(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }
static inline v3 rotZ(v3 p, float a) { float c = cosf(a), s = sinf(a); return V(c * p.x - s * p.y, s * p.x + c * p.y, p.z); }
static inline v3 rotX(v3 p, float a) { float c = cosf(a), s = sinf(a); return V(p.x, c * p.y - s * p.z, s * p.y + c * p.z); }

static float sdEll(v3 p, v3 r) {
  float k0 = len(V(p.x / r.x, p.y / r.y, p.z / r.z));
  float k1 = len(V(p.x / (r.x * r.x), p.y / (r.y * r.y), p.z / (r.z * r.z)));
  return k0 * (k0 - 1) / (k1 + 1e-6f);
}
static float sdFoot(v3 q, v3 R) {
  // flat foot: elliptical footprint (R.x, R.z) with a rounded edge of radius R.y (well-behaved distance)
  float ax = fmaxf(R.x - R.y, 0.01f), az = fmaxf(R.z - R.y, 0.01f);
  float k0 = sqrtf((q.x / ax) * (q.x / ax) + (q.z / az) * (q.z / az));
  float k1 = sqrtf((q.x / (ax * ax)) * (q.x / (ax * ax)) + (q.z / (az * az)) * (q.z / (az * az)));
  float d2 = k0 * (k0 - 1) / (k1 + 1e-6f);
  float dx = fmaxf(d2, 0);
  return sqrtf(dx * dx + q.y * q.y) - R.y;
}
static float sdCap(v3 p, v3 a, v3 b, float r) {
  v3 pa = sub(p, a), ba = sub(b, a);
  float h = clampf(dot(pa, ba) / dot(ba, ba), 0, 1);
  return len(sub(pa, mul(ba, h))) - r;
}
static float sdTaper(v3 p, v3 a, v3 b, float r1, float r2) {
  // exact round cone (IQ)
  v3 ba = sub(b, a);
  float l2 = dot(ba, ba), rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1.0f / l2;
  v3 pa = sub(p, a);
  float y = dot(pa, ba), z = y - l2;
  v3 w = sub(mul(pa, l2), mul(ba, y));
  float x2 = dot(w, w), y2 = y * y * l2, z2 = z * z * l2;
  float k = (rr > 0 ? 1.f : -1.f) * rr * rr * x2;
  if ((z > 0 ? 1.f : -1.f) * a2 * z2 > k) return sqrtf(x2 + z2) * il2 - r2;
  if ((y > 0 ? 1.f : -1.f) * a2 * y2 < k) return sqrtf(x2 + y2) * il2 - r1;
  return (sqrtf(x2 * a2 * il2) + y * rr) * il2 - r1;
}
static float sdTri2(float px, float py, float ax, float ay, float bx, float by, float cx, float cy) {
  float e0x = bx - ax, e0y = by - ay, e1x = cx - bx, e1y = cy - by, e2x = ax - cx, e2y = ay - cy;
  float v0x = px - ax, v0y = py - ay, v1x = px - bx, v1y = py - by, v2x = px - cx, v2y = py - cy;
  float h0 = fminf(fmaxf((v0x * e0x + v0y * e0y) / (e0x * e0x + e0y * e0y), 0.f), 1.f);
  float h1 = fminf(fmaxf((v1x * e1x + v1y * e1y) / (e1x * e1x + e1y * e1y), 0.f), 1.f);
  float h2 = fminf(fmaxf((v2x * e2x + v2y * e2y) / (e2x * e2x + e2y * e2y), 0.f), 1.f);
  float q0x = v0x - e0x * h0, q0y = v0y - e0y * h0, q1x = v1x - e1x * h1, q1y = v1y - e1y * h1, q2x = v2x - e2x * h2, q2y = v2y - e2y * h2;
  float sg = (e0x * e2y - e0y * e2x) > 0 ? 1.f : -1.f;
  float dx = q0x * q0x + q0y * q0y, dy = sg * (v0x * e0y - v0y * e0x);
  float tx = q1x * q1x + q1y * q1y, ty = sg * (v1x * e1y - v1y * e1x);
  if (tx < dx) dx = tx; if (ty < dy) dy = ty;
  tx = q2x * q2x + q2y * q2y; ty = sg * (v2x * e2y - v2y * e2x);
  if (tx < dx) dx = tx; if (ty < dy) dy = ty;
  return -sqrtf(dx) * (dy > 0 ? 1.f : -1.f);
}
static float sdBox(v3 p, v3 b, float r) {
  v3 a = V(fabsf(p.x) - b.x, fabsf(p.y) - b.y, fabsf(p.z) - b.z);
  return len(V(fmaxf(a.x, 0), fmaxf(a.y, 0), fmaxf(a.z, 0))) + fminf(fmaxf(a.x, fmaxf(a.y, a.z)), 0) - r;
}
static float sdCylY(v3 p, float r, float y0, float y1) {
  float dx = sqrtf(p.x * p.x + p.z * p.z) - r;
  float dy = fabsf(p.y - (y0 + y1) * 0.5f) - (y1 - y0) * 0.5f;
  float ox = fmaxf(dx, 0), oy = fmaxf(dy, 0);
  return fminf(fmaxf(dx, dy), 0.0f) + sqrtf(ox * ox + oy * oy);
}
static float sdTorus(v3 p, float R, float r) { float q = sqrtf(p.x * p.x + p.y * p.y) - R; return sqrtf(q * q + p.z * p.z) - r; }
static float sdStar5(float px, float py, float r, float rf) {
  const float k1x = 0.809016994375f, k1y = -0.587785252292f;
  const float k2x = -k1x, k2y = k1y;
  px = fabsf(px);
  float d1 = fmaxf(k1x * px + k1y * py, 0); px -= 2 * d1 * k1x; py -= 2 * d1 * k1y;
  float d2 = fmaxf(k2x * px + k2y * py, 0); px -= 2 * d2 * k2x; py -= 2 * d2 * k2y;
  px = fabsf(px); py -= r;
  float bax = rf * (-k1y), bay = rf * k1x - 1;
  float h = clampf((px * bax + py * bay) / (bax * bax + bay * bay), 0, r);
  float dx = px - bax * h, dy = py - bay * h;
  float s = (py * bax - px * bay) > 0 ? 1.f : -1.f;
  return sqrtf(dx * dx + dy * dy) * s;
}
static float sdStar3(v3 s, float r, float th) {
  float d2 = sdStar5(s.x, s.y, r, 0.5f);
  float wz = fabsf(s.z) - th;
  float dx = fmaxf(d2, 0), dz = fmaxf(wz, 0);
  return fminf(fmaxf(d2, wz), 0) + sqrtf(dx * dx + dz * dz) - 0.03f;
}
static float hash2(float x, float y) { float h = sinf(x * 127.1f + y * 311.7f) * 43758.5453f; return h - floorf(h); }
static float hash3(float x, float y, float z) { float h = sinf(x * 127.1f + y * 311.7f + z * 74.7f) * 43758.5453f; return h - floorf(h); }
static float vnoise(float x, float y) {
  float ix = floorf(x), iy = floorf(y), fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  float a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}

// ---------------- scene data ----------------
#define MAXC 16
#define CF 24
#define MAXP 64
#define PF 12
static int FMAXC = 8, FMAXP = 32;
#define FRAME_FLOATS (26 + FMAXC * CF + FMAXP * PF)

typedef struct {
  int type; v3 pos; float rot, scale, hop, sy, sx, armL, armR, blink, mouth, happy, lookx, looky, wob, walk, ex1, ex2, tilt, sil, sad;
} Char;
typedef struct { int type; v3 pos; float rot, scale, p1, p2; v3 col; int dyn; } Prop;

static v3 CAM, TGT; static float FOV;
static v3 L, SKYT, SKYH, SUNC; static float AMB, FOGD; static int GROUND;
static float CACHEKEY;
static int NC, NP;
static Char CH[MAXC];
static Prop PR[MAXP];
static int g_dyn = 1;
static int NOAA=0, NOSH=0, NOAO=0;
static long long NMAP=0;

// ---------------- terrain ----------------
static float groundH(float x, float z) {
  float base = 0.16f * sinf(0.35f * x) * cosf(0.3f * z + 0.5f);
  float r2 = x * x + z * z;
  if (r2 < 81.f) return base;
  float r = sqrtf(r2);
  float a = atan2f(z, x);
  return base + smst(9.f, 26.f, r) * (1.5f + 1.1f * sinf(3.f * a + 0.7f) + 0.5f * sinf(7.f * a));
}

// ---------------- materials ----------------
enum {
  M_SKY, M_GROUND, M_BODY, M_ACC1, M_ACC2, M_ACC3, M_DARK, M_EYE, M_TONGUE, M_TOOTH, M_GLOW, M_WING, M_FEET,
  M_TRUNK, M_LEAF, M_CLOUD, M_PROP, M_PROP2, M_PROPGLOW, M_WATER, M_WHITE, M_RAINBOW, M_STEM, M_BOUND = 99
};
typedef struct { float d; int m; int id; } H;  // id: char index (0..7) or 100+prop index
static inline H hm(H a, H b) { return a.d < b.d ? a : b; }
static inline H mk(float d, int m, int id) { H h = {d, m, id}; return h; }

// ---------------- character definitions ----------------
typedef struct {
  v3 eye; float er; float lid0;
  v3 mouthC, mouthR; float mouthCut; int teeth; v3 toothC;
  v3 cheek; float cheekR;
  v3 shoulder; float armLen, armRad;
  v3 foot, footR; int hasFeet;
  v3 belly; v3 bellyR; int hasBelly;
  float bcy, brad;  // bounding sphere (local)
  v3 cBody, cBody2, cBelly, cAcc1, cAcc2, cAcc3, cDark, cFeet, cGlow;
} CDef;

#define NCT 10
static CDef CD[NCT];

static void initDefs(void) {
  CDef *d;
  // 0 Wini
  d = &CD[0];
  d->eye = V(0.31f, 1.27f, 0.73f); d->er = 0.31f; d->lid0 = 0;
  d->mouthC = V(0, 0.80f, 0.90f); d->mouthR = V(0.27f, 0.18f, 0.26f); d->mouthCut = 0.05f; d->teeth = 1; d->toothC = V(0.065f, 0.80f, 0.86f);
  d->cheek = V(0.58f, 0.92f, 0.74f); d->cheekR = 0.15f;
  d->shoulder = V(0.86f, 1.0f, 0.13f); d->armLen = 0.6f; d->armRad = 0.085f;
  d->foot = V(0.40f, 0.12f, 0.22f); d->footR = V(0.28f, 0.13f, 0.36f); d->hasFeet = 1;
  d->hasBelly = 0; d->bcy = 1.35f; d->brad = 1.95f;
  d->cBody = V(1.0f, 0.50f, 0.10f); d->cBody2 = V(1.0f, 0.66f, 0.22f); d->cDark = V(0.35f, 0.22f, 0.15f);
  d->cFeet = V(0.90f, 0.42f, 0.10f); d->cGlow = V(1.0f, 0.85f, 0.25f);
  // 1 Nubi (cloud)
  d = &CD[1];
  d->eye = V(0.27f, 1.27f, 0.72f); d->er = 0.21f; d->lid0 = 0;
  d->mouthC = V(0, 0.98f, 0.82f); d->mouthR = V(0.14f, 0.10f, 0.16f); d->mouthCut = 0.03f; d->teeth = 0;
  d->cheek = V(0.48f, 1.06f, 0.66f); d->cheekR = 0.12f;
  d->shoulder = V(0.80f, 1.0f, 0.25f); d->armLen = 0.32f; d->armRad = 0.11f;
  d->hasFeet = 0; d->hasBelly = 0; d->bcy = 1.25f; d->brad = 1.6f;
  d->cBody = V(0.84f, 0.88f, 0.97f); d->cBody2 = V(0.99f, 0.99f, 1.0f);
  // 2 Pipa (snail)
  d = &CD[2];
  d->eye = V(0.21f, 1.52f, 0.86f); d->er = 0.15f; d->lid0 = 0;
  d->mouthC = V(0, 0.74f, 1.0f); d->mouthR = V(0.12f, 0.08f, 0.10f); d->mouthCut = 0.02f; d->teeth = 0;
  d->cheek = V(0.18f, 0.84f, 0.95f); d->cheekR = 0.07f;
  d->armLen = 0; d->hasFeet = 0; d->hasBelly = 0; d->bcy = 0.8f; d->brad = 1.35f;
  d->cBody = V(1.0f, 0.86f, 0.52f); d->cBody2 = V(1.0f, 0.92f, 0.62f);
  d->cAcc1 = V(0.98f, 0.52f, 0.70f); d->cAcc2 = V(0.72f, 0.42f, 0.88f);
  // 3 Avellana (squirrel)
  d = &CD[3];
  d->eye = V(0.18f, 1.84f, 0.47f); d->er = 0.16f; d->lid0 = 0;
  d->mouthC = V(0, 1.57f, 0.55f); d->mouthR = V(0.10f, 0.07f, 0.09f); d->mouthCut = 0.02f; d->teeth = 1; d->toothC = V(0.03f, 1.585f, 0.56f);
  d->cheek = V(0.30f, 1.66f, 0.42f); d->cheekR = 0.08f;
  d->shoulder = V(0.42f, 1.15f, 0.25f); d->armLen = 0.36f; d->armRad = 0.07f;
  d->foot = V(0.24f, 0.08f, 0.15f); d->footR = V(0.16f, 0.08f, 0.25f); d->hasFeet = 1;
  d->belly = V(0, 0.85f, 0); d->bellyR = V(0.36f, 0.5f, 0); d->hasBelly = 1;
  d->bcy = 1.3f; d->brad = 1.85f;
  d->cBody = V(0.80f, 0.45f, 0.22f); d->cBody2 = V(0.88f, 0.55f, 0.28f); d->cBelly = V(1.0f, 0.90f, 0.72f);
  d->cAcc1 = V(0.70f, 0.38f, 0.20f); d->cAcc2 = V(1.0f, 0.88f, 0.70f); d->cDark = V(0.25f, 0.13f, 0.10f); d->cFeet = V(0.62f, 0.33f, 0.17f);
  // 4 Abuelo Musgo (turtle)
  d = &CD[4];
  d->eye = V(0.16f, 1.08f, 1.58f); d->er = 0.13f; d->lid0 = 0.42f;
  d->mouthC = V(0, 0.85f, 1.63f); d->mouthR = V(0.13f, 0.06f, 0.10f); d->mouthCut = 0.02f; d->teeth = 0;
  d->cheek = V(0.27f, 0.95f, 1.50f); d->cheekR = 0.07f;
  d->armLen = 0; d->hasFeet = 0; d->hasBelly = 0; d->bcy = 0.9f; d->brad = 2.0f;
  d->cBody = V(0.55f, 0.75f, 0.45f); d->cBody2 = V(0.62f, 0.80f, 0.50f);
  d->cAcc1 = V(0.50f, 0.42f, 0.25f); d->cAcc2 = V(0.42f, 0.70f, 0.30f); d->cAcc3 = V(0.88f, 0.82f, 0.58f);
  d->cDark = V(0.85f, 0.22f, 0.2f); d->cFeet = V(0.55f, 0.75f, 0.45f);
  // 5 Chispa (firefly)
  d = &CD[5];
  d->eye = V(0.11f, 1.56f, 0.37f); d->er = 0.10f; d->lid0 = 0;
  d->mouthC = V(0, 1.43f, 0.42f); d->mouthR = V(0.06f, 0.04f, 0.05f); d->mouthCut = 0.01f; d->teeth = 0;
  d->cheek = V(0.19f, 1.47f, 0.33f); d->cheekR = 0.045f;
  d->armLen = 0; d->hasFeet = 0; d->hasBelly = 0; d->bcy = 1.35f; d->brad = 0.9f;
  d->cBody = V(0.40f, 0.42f, 0.85f); d->cBody2 = V(0.52f, 0.55f, 0.95f); d->cGlow = V(1.0f, 0.92f, 0.35f);
  d->cDark = V(0.2f, 0.2f, 0.4f);
  // 6 Lola (bunny)
  d = &CD[6];
  d->eye = V(0.20f, 1.83f, 0.47f); d->er = 0.17f; d->lid0 = 0;
  d->mouthC = V(0, 1.56f, 0.53f); d->mouthR = V(0.10f, 0.07f, 0.09f); d->mouthCut = 0.02f; d->teeth = 1; d->toothC = V(0.03f, 1.575f, 0.55f);
  d->cheek = V(0.33f, 1.66f, 0.42f); d->cheekR = 0.09f;
  d->shoulder = V(0.48f, 1.2f, 0.2f); d->armLen = 0.36f; d->armRad = 0.08f;
  d->foot = V(0.28f, 0.08f, 0.22f); d->footR = V(0.18f, 0.09f, 0.32f); d->hasFeet = 1;
  d->belly = V(0, 0.85f, 0); d->bellyR = V(0.4f, 0.5f, 0); d->hasBelly = 1;
  d->bcy = 1.6f; d->brad = 2.0f;
  d->cBody = V(0.96f, 0.86f, 0.92f); d->cBody2 = V(1.0f, 0.95f, 0.98f); d->cBelly = V(1.0f, 1.0f, 1.0f);
  d->cAcc1 = V(1.0f, 0.62f, 0.75f); d->cFeet = V(0.98f, 0.90f, 0.95f);
  // 7 Tito (frog)
  d = &CD[7];
  d->eye = V(0.40f, 1.21f, 0.43f); d->er = 0.24f; d->lid0 = 0;
  d->mouthC = V(0, 0.64f, 0.72f); d->mouthR = V(0.48f, 0.13f, 0.20f); d->mouthCut = 0.03f; d->teeth = 0;
  d->cheek = V(0.58f, 0.74f, 0.55f); d->cheekR = 0.12f;
  d->shoulder = V(0.72f, 0.55f, 0.35f); d->armLen = 0.36f; d->armRad = 0.09f;
  d->foot = V(0.50f, 0.06f, 0.38f); d->footR = V(0.30f, 0.07f, 0.34f); d->hasFeet = 1;
  d->belly = V(0, 0.5f, 0); d->bellyR = V(0.55f, 0.3f, 0); d->hasBelly = 1;
  d->bcy = 0.8f; d->brad = 1.55f;
  d->cBody = V(0.38f, 0.75f, 0.25f); d->cBody2 = V(0.50f, 0.85f, 0.30f); d->cBelly = V(0.85f, 0.95f, 0.58f); d->cFeet = V(0.55f, 0.85f, 0.35f);
  // 8 Pio (chick)
  d = &CD[8];
  d->eye = V(0.25f, 1.10f, 0.60f); d->er = 0.17f; d->lid0 = 0;
  d->mouthR = V(0, 0, 0); d->teeth = 0;
  d->cheek = V(0.43f, 0.86f, 0.55f); d->cheekR = 0.10f;
  d->shoulder = V(0.70f, 0.85f, 0.0f); d->armLen = 0.32f; d->armRad = 0.13f;
  d->foot = V(0.22f, 0.05f, 0.16f); d->footR = V(0.12f, 0.05f, 0.20f); d->hasFeet = 1;
  d->hasBelly = 0; d->bcy = 1.0f; d->brad = 1.35f;
  d->cBody = V(1.0f, 0.80f, 0.20f); d->cBody2 = V(1.0f, 0.90f, 0.35f); d->cAcc1 = V(1.0f, 0.55f, 0.15f); d->cFeet = V(1.0f, 0.55f, 0.15f);
  // 9 Dino (little dragon)
  d = &CD[9];
  d->eye = V(0.22f, 1.93f, 0.60f); d->er = 0.17f; d->lid0 = 0;
  d->mouthC = V(0, 1.56f, 0.80f); d->mouthR = V(0.16f, 0.07f, 0.09f); d->mouthCut = 0.02f; d->teeth = 0;
  d->cheek = V(0.36f, 1.76f, 0.55f); d->cheekR = 0.08f;
  d->shoulder = V(0.55f, 1.1f, 0.25f); d->armLen = 0.36f; d->armRad = 0.09f;
  d->foot = V(0.30f, 0.10f, 0.15f); d->footR = V(0.20f, 0.10f, 0.28f); d->hasFeet = 1;
  d->belly = V(0, 0.85f, 0); d->bellyR = V(0.42f, 0.55f, 0); d->hasBelly = 1;
  d->bcy = 1.5f; d->brad = 2.1f;
  d->cBody = V(0.35f, 0.80f, 0.68f); d->cBody2 = V(0.45f, 0.88f, 0.75f); d->cBelly = V(1.0f, 0.93f, 0.70f);
  d->cAcc1 = V(0.70f, 0.50f, 0.90f); d->cAcc2 = V(1.0f, 0.93f, 0.70f); d->cFeet = V(0.30f, 0.72f, 0.60f);
}

static inline v3 charLocal(const Char *c, v3 p) {
  v3 q = mul(sub(p, c->pos), 1.0f / c->scale);
  q = rotY(q, -c->rot);
  q.y -= c->hop;
  if (c->tilt != 0) q = rotZ(q, -c->tilt);
  return V(q.x / c->sx, q.y / c->sy, q.z / c->sx);
}
static float mouthCarve(const CDef *d, const Char *c, v3 q) {
  if (d->mouthR.x == 0) return 1e9f;
  float op = c->mouth;
  v3 r = V(d->mouthR.x * (1 - 0.25f * op), d->mouthR.y * (1 + 1.3f * op), d->mouthR.z);
  v3 mc = V(d->mouthC.x, d->mouthC.y - d->mouthR.y * 0.6f * op, d->mouthC.z);
  if (c->sad > 0.5f) {
    v3 fc = V(d->mouthC.x, d->mouthC.y - d->mouthR.y * 0.9f, d->mouthC.z);
    float fm = sdEll(sub(q, fc), V(r.x * 0.8f, r.y * 0.9f, r.z));
    return fmaxf(fm, (fc.y + d->mouthR.y * 0.25f) - q.y);
  }
  float m = sdEll(sub(q, mc), r);
  float cut = d->mouthC.y + d->mouthCut + d->mouthR.y * 0.3f * op;
  return fmaxf(m, q.y - cut);
}
static void armEnds(const CDef *d, const Char *c, int side, v3 *s, v3 *e) {
  float el = (side < 0 ? c->armL : c->armR) * 0.0174533f;
  *s = V(side * d->shoulder.x, d->shoulder.y, d->shoulder.z);
  *e = add(*s, V(side * cosf(el) * d->armLen, sinf(el) * d->armLen, 0.12f));
}

static H charSDF(int ci, v3 p) {
  const Char *c = &CH[ci];
  const CDef *d = &CD[c->type];
  float ds = c->scale * fminf(c->sx, c->sy);
  v3 q = charLocal(c, p);
  float b0 = len(sub(q, V(0, d->bcy, 0))) - d->brad;
  if (b0 > 0.3f) return mk(b0 * ds, M_BOUND, ci);
  float body = 1e9f;
  H h = mk(1e9f, M_BODY, ci);
  int T = c->type;
  float w = c->wob;
  switch (T) {
    case 0: {
      body = sdEll(sub(q, V(0, 1.02f, 0)), V(1.0f, 0.94f, 0.96f));
      v3 tip = V(0.06f + w, 2.32f, 0.02f);
      h = hm(h, mk(sdCap(q, V(0, 1.85f, 0), tip, 0.035f), M_DARK, ci));
      v3 s = sub(q, V(0.07f + w * 1.25f, 2.46f, 0.03f));
      s = rotZ(s, -w * 2.5f);
      h = hm(h, mk(sdStar3(s, 0.19f, 0.035f), M_GLOW, ci));
    } break;
    case 1: {
      body = len(sub(q, V(0, 1.2f, 0))) - 0.85f;
      body = smin(body, len(sub(q, V(-0.72f, 1.0f, 0))) - 0.58f, 0.25f);
      body = smin(body, len(sub(q, V(0.72f, 1.0f, 0))) - 0.58f, 0.25f);
      body = smin(body, len(sub(q, V(-0.36f, 1.68f, -0.05f))) - 0.52f, 0.25f);
      body = smin(body, len(sub(q, V(0.38f, 1.72f, -0.08f))) - 0.55f, 0.25f);
      body = smin(body, len(sub(q, V(0, 0.82f, 0.05f))) - 0.58f, 0.25f);
      body = smin(body, len(sub(q, V(0, 1.2f, -0.45f))) - 0.7f, 0.25f);
    } break;
    case 2: {
      body = sdCap(q, V(0, 0.18f, -0.75f), V(0, 0.18f, 0.5f), 0.2f);
      body = smin(body, sdCap(q, V(0, 0.22f, 0.45f), V(0, 0.82f, 0.74f), 0.28f), 0.15f);
      for (int s = -1; s <= 1; s += 2) {
        v3 e = V(s * 0.21f + w * 0.3f, 1.52f, 0.86f);
        body = smin(body, sdCap(q, V(s * 0.11f, 0.95f, 0.80f), sub(e, V(0, 0.1f, 0)), 0.04f), 0.05f);
      }
      v3 sq = sub(q, V(0, 0.92f, -0.30f));
      float sh = sdEll(sq, V(0.50f, 0.74f, 0.74f));
      h = hm(h, mk(sh, M_ACC1, ci));
    } break;
    case 3: {
      body = sdEll(sub(q, V(0, 0.85f, 0)), V(0.58f, 0.74f, 0.54f));
      body = smin(body, len(sub(q, V(0, 1.75f, 0.1f))) - 0.5f, 0.18f);
      for (int s = -1; s <= 1; s += 2) {
        v3 eq = rotZ(sub(q, V(s * 0.30f, 2.18f, 0.05f)), s * 0.35f);
        body = smin(body, sdEll(eq, V(0.12f, 0.22f, 0.08f)), 0.05f);
      }
      h = hm(h, mk(len(sub(q, V(0, 1.69f, 0.61f))) - 0.055f, M_DARK, ci));
      float sw = c->ex1;
      v3 tq = rotY(sub(q, V(0, 0, -0.5f)), sw * 0.4f);
      tq = sub(tq, V(0, 0, 0.5f));
      float t = len(sub(tq, V(0, 0.5f, -0.62f))) - 0.3f;
      t = smin(t, len(sub(tq, V(0, 0.92f, -0.98f))) - 0.38f, 0.28f);
      t = smin(t, len(sub(tq, V(0, 1.48f, -1.08f))) - 0.42f, 0.28f);
      t = smin(t, len(sub(tq, V(0, 1.98f, -0.82f))) - 0.36f, 0.28f);
      t = smin(t, len(sub(tq, V(0, 2.2f, -0.45f))) - 0.24f, 0.25f);
      h = hm(h, mk(t, M_ACC1, ci));
    } break;
    case 4: {
      float shell = sdEll(sub(q, V(0, 0.72f, 0)), V(1.0f, 0.68f, 1.1f));
      shell = smax(shell, 0.40f - q.y, 0.05f);
      h = hm(h, mk(shell, M_ACC1, ci));
      h = hm(h, mk(sdFoot(sub(q, V(0, 0.42f, 0)), V(1.06f, 0.13f, 1.16f)), M_ACC3, ci));
      h = hm(h, mk(sdCap(q, V(0.3f, 1.3f, -0.1f), V(0.3f, 1.58f, -0.1f), 0.06f), M_WHITE, ci));
      h = hm(h, mk(sdEll(sub(q, V(0.3f, 1.62f, -0.1f)), V(0.2f, 0.11f, 0.2f)), M_DARK, ci));
      body = len(sub(q, V(0, 0.98f, 1.25f))) - 0.42f;
      body = smin(body, sdCap(q, V(0, 0.55f, 0.75f), V(0, 0.9f, 1.18f), 0.24f), 0.1f);
      for (int sx = -1; sx <= 1; sx += 2)
        for (int sz = -1; sz <= 1; sz += 2) {
          float ph = c->walk + (sx * sz > 0 ? 0 : 3.14159f);
          float lift = fmaxf(0, sinf(ph)) * 0.12f;
          float arm = (sz > 0) ? ((sx < 0 ? c->armL : c->armR) + 50.f) * 0.006f : 0;
          body = smin(body, sdEll(sub(q, V(sx * 0.68f, 0.22f + lift + arm, sz * 0.62f + cosf(ph) * 0.06f)), V(0.2f, 0.24f, 0.22f)), 0.06f);
        }
      for (int s = -1; s <= 1; s += 2)
        h = hm(h, mk(sdEll(sub(q, V(s * 0.17f, 1.26f, 1.56f)), V(0.11f, 0.045f, 0.06f)), M_WHITE, ci));
      body = smin(body, sdTaper(q, V(0, 0.45f, -1.0f), V(0, 0.35f, -1.35f), 0.12f, 0.04f), 0.05f);
    } break;
    case 5: {
      body = len(sub(q, V(0, 1.5f, 0.15f))) - 0.28f;
      body = smin(body, len(sub(q, V(0, 1.3f, -0.1f))) - 0.24f, 0.1f);
      h = hm(h, mk(sdEll(sub(q, V(0, 1.15f, -0.45f)), V(0.25f, 0.24f, 0.34f)), M_GLOW, ci));
      for (int s = -1; s <= 1; s += 2) {
        v3 wq = sub(q, V(s * 0.12f, 1.52f, -0.12f));
        wq = rotZ(wq, s * (0.35f + 0.6f * sinf(c->ex1)));
        h = hm(h, mk(sdFoot(sub(wq, V(s * 0.28f, 0.05f, 0)), V(0.30f, 0.035f, 0.17f)), M_WING, ci));
        v3 tip = V(s * 0.2f + w * 0.3f, 1.98f, 0.32f);
        h = hm(h, mk(sdCap(q, V(s * 0.07f, 1.72f, 0.2f), tip, 0.015f), M_DARK, ci));
        h = hm(h, mk(len(sub(q, tip)) - 0.045f, M_GLOW, ci));
      }
    } break;
    case 6: {
      body = sdEll(sub(q, V(0, 0.85f, 0)), V(0.66f, 0.78f, 0.6f));
      body = smin(body, len(sub(q, V(0, 1.75f, 0.05f))) - 0.55f, 0.18f);
      for (int s = -1; s <= 1; s += 2) {
        float droop = c->ex2;
        v3 b = V(s * 0.2f, 2.12f, 0);
        v3 tip = V(s * (0.34f + 0.35f * droop) + w * 0.4f, 2.95f - 0.45f * droop, -0.05f - 0.2f * droop);
        v3 eq = sub(q, b);
        float ear = sdTaper(q, b, tip, 0.11f, 0.13f);
        ear = smax(ear, fabsf(dot(eq, V(0, 0, 1))) - 0.07f, 0.03f);
        body = smin(body, ear, 0.06f);
      }
      h = hm(h, mk(len(sub(q, V(0, 1.68f, 0.58f))) - 0.055f, M_ACC1, ci));
      h = hm(h, mk(len(sub(q, V(0, 0.65f, -0.62f))) - 0.2f, M_WHITE, ci));
    } break;
    case 7: {
      body = sdEll(sub(q, V(0, 0.62f, 0)), V(0.9f, 0.6f, 0.8f));
      for (int s = -1; s <= 1; s += 2) body = smin(body, len(sub(q, V(s * 0.40f, 1.12f, 0.25f))) - 0.3f, 0.15f);
    } break;
    case 8: {
      body = sdEll(sub(q, V(0, 0.85f, 0)), V(0.75f, 0.78f, 0.72f));
      for (int k = -1; k <= 1; k++) {
        v3 tq = rotZ(sub(q, V(k * 0.07f, 1.6f, 0.0f)), -k * 0.5f + w);
        body = smin(body, sdEll(sub(tq, V(0, 0.12f, 0)), V(0.06f, 0.16f, 0.05f)), 0.05f);
      }
      float op = c->mouth;
      v3 bq = sub(q, V(0, 0.92f, 0.72f));
      v3 bu = rotX(bq, op * 0.35f);
      v3 bl = rotX(bq, -op * 0.45f);
      float up = smax(sdEll(bu, V(0.16f, 0.11f, 0.2f)), -bu.y, 0.01f);
      float lo = smax(sdEll(bl, V(0.14f, 0.09f, 0.17f)), bl.y, 0.01f);
      h = hm(h, mk(fminf(up, lo), M_ACC1, ci));
    } break;
    case 9: {
      body = sdEll(sub(q, V(0, 0.9f, 0)), V(0.72f, 0.84f, 0.68f));
      body = smin(body, len(sub(q, V(0, 1.82f, 0.15f))) - 0.56f, 0.2f);
      body = smin(body, sdEll(sub(q, V(0, 1.66f, 0.58f)), V(0.3f, 0.24f, 0.24f)), 0.12f);
      float tl = sdTaper(q, V(0, 0.55f, -0.5f), V(0.1f * c->ex1, 0.35f, -1.15f), 0.24f, 0.14f);
      tl = smin(tl, sdTaper(q, V(0.1f * c->ex1, 0.35f, -1.15f), V(0.35f + 0.25f * c->ex1, 0.3f, -1.5f), 0.14f, 0.06f), 0.1f);
      body = smin(body, tl, 0.15f);
      for (int s = -1; s <= 1; s += 2) {
        h = hm(h, mk(sdTaper(q, V(s * 0.24f, 2.25f, 0.05f), V(s * 0.32f, 2.55f, -0.08f), 0.08f, 0.02f), M_ACC2, ci));
        v3 wq = sub(q, V(s * 0.42f, 1.38f, -0.48f));
        wq = rotZ(rotY(wq, s * 0.5f), s * (0.3f + 0.5f * sinf(c->ex1 * 3.f)));
        { v3 ww2 = sub(wq, V(s * 0.3f, 0.1f, 0)); h = hm(h, mk(sdFoot(V(ww2.x, ww2.z, ww2.y), V(0.34f, 0.045f, 0.24f)), M_ACC1, ci)); }
        h = hm(h, mk(len(sub(q, V(s * 0.08f, 1.70f, 0.82f))) - 0.03f, M_DARK, ci));
      }
      const float sp[5][3] = {{0, 2.32f, -0.25f}, {0, 2.0f, -0.55f}, {0, 1.45f, -0.72f}, {0, 0.95f, -0.72f}, {0, 0.6f, -0.85f}};
      for (int k = 0; k < 5; k++) h = hm(h, mk(len(sub(q, V(sp[k][0], sp[k][1], sp[k][2]))) - 0.09f, M_ACC1, ci));
    } break;
  }
  // arms
  if (d->armLen > 0) {
    for (int s = -1; s <= 1; s += 2) {
      v3 a, e; armEnds(d, c, s, &a, &e);
      float arm = sdCap(q, a, e, d->armRad);
      if (T != 8) arm = fminf(arm, len(sub(q, add(e, mul(nrm(sub(e, a)), 0.04f)))) - d->armRad * 1.45f);
      body = smin(body, arm, 0.08f);
    }
  }
  if (d->mouthR.x > 0) body = smax(body, -mouthCarve(d, c, q), 0.03f);
  h = hm(h, mk(body, M_BODY, ci));
  if (d->mouthR.x > 0) {
    float tr = fminf(d->mouthR.x, d->mouthR.y * 1.6f) * 0.55f;
    v3 tc = V(d->mouthC.x, d->mouthC.y - d->mouthR.y * (0.75f + 0.9f * c->mouth), d->mouthC.z - d->mouthR.z * 0.85f);
    h = hm(h, mk(len(sub(q, tc)) - tr, M_TONGUE, ci));
    if (d->teeth) {
      for (int s = -1; s <= 1; s += 2) {
        float sz = d->mouthR.x / 0.27f;
        v3 t = sub(q, V(s * d->toothC.x, d->toothC.y, d->toothC.z));
        h = hm(h, mk(sdBox(t, V(0.045f * sz, 0.045f * sz, 0.03f * sz), 0.015f * sz), M_TOOTH, ci));
      }
    }
  }
  for (int s = -1; s <= 1; s += 2) h = hm(h, mk(len(sub(q, V(s * d->eye.x, d->eye.y, d->eye.z))) - d->er, M_EYE, ci));
  if (d->hasFeet) {
    for (int s = -1; s <= 1; s += 2) {
      float ph = c->walk + (s < 0 ? 0 : 3.14159f);
      float lift = c->walk != 0 ? fmaxf(0, sinf(ph)) * 0.16f : 0;
      float fz = c->walk != 0 ? cosf(ph) * 0.12f : 0;
      h = hm(h, mk(sdFoot(sub(q, V(s * d->foot.x, d->foot.y + lift, d->foot.z + fz)), d->footR), M_FEET, ci));
    }
  }
  h.d *= ds;
  return h;
}

// ---------------- props ----------------
enum { P_EGG, P_BALL, P_APPLE, P_BALLOON, P_GIFT, P_STAR, P_HOUSE, P_TREE, P_CLOUD, P_FLOWER, P_ROCK, P_MUSHROOM,
       P_PUDDLE, P_RAINBOW, P_CAKE, P_NUT, P_BUSH, P_NOTE, P_CARROT, P_MOON, P_SNOWMAN, P_HEART, P_DROP, P_CONFETTI, P_FLAKE, P_LEAFP, P_BUBBLE, P_CASTLE, P_WAVE, P_MOONREF, P_KITE, P_DOT, P_PINE, P_BLANKET, P_BOAT, P_BELL, P_COOKIE, P_DRUM, P_BLOCK, P_UMBRELLA, P_MAP, P_CHEST, P_BRUSH, P_HAT };
static float propRad(const Prop *p) {
  switch (p->type) {
    case P_TREE: return 2.7f; case P_CLOUD: return 3.5f; case P_HOUSE: return 1.7f; case P_RAINBOW: return 4.7f;
    case P_MOON: return 1.6f; case P_BALLOON: return 1.7f; case P_SNOWMAN: return 1.5f; case P_BUSH: return 1.15f;
    case P_PUDDLE: return 1.6f;
    case P_FLAKE: return 0.1f; case P_DROP: return 0.15f; case P_CONFETTI: return 0.15f; case P_LEAFP: return 0.42f;
    case P_NOTE: return 0.55f; case P_STAR: return 0.6f; case P_HEART: return 0.65f; case P_FLOWER: return 0.3f;
    case P_WAVE: return 1.75f;
    case P_MOONREF: return 0.6f;
    case P_KITE: return 1.05f; case P_DOT: return 0.05f;
    case P_PINE: return 1.75f; case P_BLANKET: return 0.95f;
    case P_BOAT: return 0.8f;
    case P_BELL: return 0.55f;
    case P_COOKIE: return 0.3f;
    case P_DRUM: return 0.55f;
    case P_BLOCK: return 0.32f;
    case P_UMBRELLA: return 0.8f;
    case P_MAP: return 0.35f;
    case P_CHEST: return 0.4f;
    case P_BRUSH: return 0.45f;
    case P_HAT: return 0.45f;
    case P_CARROT: return 0.55f; case P_BUBBLE: return p->p1 > 0.5f ? 1.1f : 0.3f;
    default: return 1.0f;
  }
}
static v3 propCenter(const Prop *p) {
  float yo = 0;
  switch (p->type) {
    case P_TREE: yo = 2.4f; break; case P_BALLOON: yo = 1.2f; break; case P_SNOWMAN: yo = 1.0f; break; case P_HOUSE: yo = 0.9f; break;
    case P_FLAKE: yo = 0.05f; break; case P_DROP: yo = 0.1f; break; case P_CONFETTI: yo = 0.1f; break; case P_LEAFP: yo = 0.05f; break;
    case P_KITE: yo = -0.3f; break; case P_DOT: yo = 0.0f; break; case P_PINE: yo = 1.4f; break; case P_BLANKET: yo = 0.03f; break; case P_BELL: yo = 0.35f; break; case P_COOKIE: yo = 0.05f; break; case P_DRUM: yo = 0.22f; break; case P_BLOCK: yo = 0.18f; break; case P_UMBRELLA: yo = 0.85f; break; case P_MAP: yo = 0.2f; break; case P_CHEST: yo = 0.18f; break; case P_BRUSH: yo = 0.0f; break; case P_HAT: yo = 0.22f; break; case P_NOTE: yo = 0.5f; break; case P_STAR: yo = 0.5f; break; case P_HEART: yo = 0.45f; break; case P_FLOWER: yo = 0.15f; break;
    case P_CARROT: yo = 0.2f; break; case P_BUBBLE: yo = p->p1 > 0.5f ? 1.0f : 0.25f; break;
    default: yo = 0.3f;
  }
  return add(p->pos, V(0, yo * p->scale, 0));
}
static H propSDF(int pi, v3 pw) {
  const Prop *P = &PR[pi];
  int id = 100 + pi;
  float sc = P->scale;
  v3 cen = propCenter(P);
  float b0 = len(sub(pw, cen)) - propRad(P) * sc;
  if (b0 > 0.3f) return mk(b0, M_BOUND, id);
  v3 q = rotY(mul(sub(pw, P->pos), 1.0f / sc), -P->rot);
  H h = mk(1e9f, M_PROP, id);
  switch (P->type) {
    case P_EGG: {
      v3 e = rotZ(q, -P->p2);
      float egg = sdEll(sub(e, V(0, 0.55f, 0)), V(0.42f, 0.56f, 0.42f));
      float crack = P->p1 < 0.05f ? 0.f : (P->p1 - 0.05f) / 0.95f;
      float cutY = 0.72f + 0.04f * sinf(atan2f(e.z, e.x) * 7.f);
      if (P->p1 > 0.0005f) {
        float bottom = smax(egg, e.y - cutY, 0.01f);
        float u = crack;
        v3 off = V(0.75f * u, (0.42f - 0.72f) * u + 1.4f * sinf(3.14159f * u), -0.8f * u);
        v3 tq = sub(e, add(off, V(0, 0.72f, 0)));
        tq = rotZ(tq, -3.14159f * u);
        tq = add(tq, V(0, 0.72f, 0));
        float top = smax(sdEll(sub(tq, V(0, 0.55f, 0)), V(0.42f, 0.56f, 0.42f)), cutY - tq.y, 0.01f);
        float inner = sdEll(sub(e, V(0, 0.55f, 0)), V(0.37f, 0.51f, 0.37f));
        bottom = smax(bottom, -inner, 0.01f);
        h = hm(h, mk(fminf(bottom, top), M_PROP, id));
      } else h = hm(h, mk(egg, M_PROP, id));
    } break;
    case P_BALL: h = hm(h, mk(len(sub(q, V(0, 0.45f, 0))) - 0.45f, M_PROP, id)); break;
    case P_APPLE: {
      float a = len(sub(q, V(0, 0.3f, 0))) - 0.3f;
      a = smax(a, -(len(sub(q, V(0, 0.62f, 0))) - 0.1f), 0.08f);
      h = hm(h, mk(a, M_PROP, id));
      h = hm(h, mk(sdCap(q, V(0, 0.5f, 0), V(0.03f, 0.68f, 0), 0.025f), M_TRUNK, id));
      h = hm(h, mk(sdEll(sub(q, V(0.1f, 0.64f, 0)), V(0.1f, 0.03f, 0.05f)), M_STEM, id));
    } break;
    case P_BALLOON: {
      float sw = P->p1;
      v3 bc = V(sw * 0.3f, 2.2f, 0);
      h = hm(h, mk(sdEll(sub(q, bc), V(0.42f, 0.52f, 0.42f)), M_PROP, id));
      h = hm(h, mk(sdCap(q, V(0, 0.0f, 0), sub(bc, V(0, 0.52f, 0)), 0.012f), M_WHITE, id));
    } break;
    case P_GIFT: {
      h = hm(h, mk(sdBox(sub(q, V(0, 0.3f, 0)), V(0.3f, 0.28f, 0.3f), 0.02f), M_PROP, id));
      v3 lq = rotZ(sub(q, V(-0.33f, 0.6f, 0)), -P->p1 * 1.9f);
      lq = sub(lq, V(0.33f, 0, 0));
      h = hm(h, mk(sdBox(sub(lq, V(0, 0.04f, 0)), V(0.34f, 0.05f, 0.34f), 0.02f), M_PROP, id));
      h = hm(h, mk(sdBox(sub(q, V(0, 0.3f, 0)), V(0.07f, 0.3f, 0.31f), 0.0f), M_PROP2, id));
      h = hm(h, mk(sdBox(sub(q, V(0, 0.3f, 0)), V(0.31f, 0.3f, 0.07f), 0.0f), M_PROP2, id));
      h = hm(h, mk(sdTorus(rotY(sub(lq, V(0, 0.16f, 0)), 0.6f), 0.1f, 0.035f), M_PROP2, id));
    } break;
    case P_STAR: {
      v3 s = rotY(sub(q, V(0, 0.5f, 0)), P->p1);
      h = hm(h, mk(sdStar3(s, 0.45f, 0.08f), M_PROPGLOW, id));
    } break;
    case P_HOUSE: {
      float R = 1.0f;
      v3 c = sub(q, V(0, 0.7f, 0));
      float ang = atan2f(c.z, c.x);
      float rib = 1.0f - 0.07f * powf(fabsf(cosf(4.0f * ang)), 0.5f);
      float d = sdEll(c, V(R * 1.15f * rib, R * 0.85f, R * 1.15f * rib)) * 0.8f;
      h = hm(h, mk(d, M_PROP, id));
      h = hm(h, mk(sdCap(c, V(0, R * 0.7f, 0), V(0.12f, R * 1.15f, 0), 0.09f), M_STEM, id));
      float door = sdBox(sub(c, V(0, -0.35f, 1.0f)), V(0.22f, 0.32f, 0.08f), 0.06f);
      h = hm(h, mk(door, M_TRUNK, id));
      h = hm(h, mk(len(sub(c, V(0.5f, 0.15f, 0.9f))) - 0.14f, M_PROPGLOW, id));
    } break;
    case P_TREE: {
      float hg = 2.0f, r = 1.3f;
      float cy = hg + r * 0.75f;
      h = hm(h, mk(sdCap(q, V(0, 0, 0), V(0, hg + 0.3f, 0), 0.13f + 0.05f * clampf(1 - q.y, 0, 1)), M_TRUNK, id));
      v3 c = sub(q, V(0, cy, 0));
      float f = len(c) - r * 0.78f;
      for (int k = 0; k < 6; k++) {
        float a = k * 1.0472f + 0.4f;
        v3 o = V(cosf(a) * r * 0.55f, (k & 1 ? 0.22f : -0.18f) * r, sinf(a) * r * 0.55f);
        f = smin(f, len(sub(c, o)) - r * 0.5f, 0.18f * r);
      }
      f = smin(f, len(sub(c, V(0, r * 0.55f, 0))) - r * 0.5f, 0.18f * r);
      h = hm(h, mk(f, M_LEAF, id));
    } break;
    case P_CLOUD: {
      float d = len(q) - 1.0f;
      d = smin(d, len(sub(q, V(-1.1f, -0.25f, 0))) - 0.75f, 0.4f);
      d = smin(d, len(sub(q, V(1.15f, -0.2f, 0))) - 0.8f, 0.4f);
      d = smin(d, len(sub(q, V(0.4f, 0.45f, 0.1f))) - 0.7f, 0.4f);
      d = smax(d, -(q.y + 0.45f), 0.3f);
      h = hm(h, mk(d, M_CLOUD, id));
    } break;
    case P_FLOWER: {
      v3 d = sub(q, V(0, 0.22f, 0));
      h = hm(h, mk(sdCap(d, V(0, -0.25f, 0), V(0, -0.02f, 0), 0.012f), M_STEM, id));
      float ang = atan2f(d.x, d.y), sec = 1.2566f;
      float a2 = fmodf(ang + 10 * sec + sec * 0.5f, sec) - sec * 0.5f;
      float rr = sqrtf(d.x * d.x + d.y * d.y);
      v3 pp = V(rr * sinf(a2), rr * cosf(a2), d.z);
      h = hm(h, mk(sdEll(sub(pp, V(0, 0.06f, 0)), V(0.04f, 0.055f, 0.015f)), M_PROP, id));
      h = hm(h, mk(len(sub(d, V(0, 0, 0.012f))) - 0.028f, M_PROP2, id));
    } break;
    case P_ROCK: h = hm(h, mk(sdEll(sub(q, V(0, 0.15f, 0)), V(0.4f, 0.28f, 0.34f)) - 0.02f * vnoise(q.x * 8, q.z * 8), M_PROP, id)); break;
    case P_MUSHROOM: {
      h = hm(h, mk(sdCap(q, V(0, 0, 0), V(0, 0.3f, 0), 0.08f), M_WHITE, id));
      h = hm(h, mk(smax(sdEll(sub(q, V(0, 0.32f, 0)), V(0.26f, 0.18f, 0.26f)), 0.3f - q.y, 0.02f), M_PROP, id));
    } break;
    case P_PUDDLE: h = hm(h, mk(sdEll(sub(q, V(0, -0.02f, 0)), V(1.2f, 0.05f + 0.04f * P->p2, 0.9f)), P->p2 > 0.5f ? M_PROP : M_WATER, id)); break;
    case P_RAINBOW: {
      float rev = P->p1;
      float ang = atan2f(q.y, q.x);
      float cut = 3.14159f * (1 - rev);
      float d = 1e9f;
      for (int k = 0; k < 6; k++) {
        float R = 4.2f - k * 0.22f;
        d = fminf(d, sdTorus(q, R, 0.11f));
      }
      d = fmaxf(d, -q.y);
      if (ang < cut) d = fmaxf(d, 0.25f);
      h = hm(h, mk(d, M_RAINBOW, id));
    } break;
    case P_CAKE: {
      h = hm(h, mk(sdCap(q, V(0, 0.0f, 0), V(0, 0.3f, 0), 0.4f) * 0.9f, M_PROP, id));
      h = hm(h, mk(smax(sdCap(q, V(0, 0.32f, 0), V(0, 0.36f, 0), 0.42f), -q.y + 0.3f, 0.02f), M_WHITE, id));
      h = hm(h, mk(sdCap(q, V(0, 0.4f, 0), V(0, 0.62f, 0), 0.035f), M_PROP2, id));
      if (P->p1 > 0.5f) h = hm(h, mk(sdEll(sub(q, V(0, 0.72f, 0)), V(0.045f, 0.08f, 0.045f)), M_PROPGLOW, id));
    } break;
    case P_NUT: {
      h = hm(h, mk(sdEll(sub(q, V(0, 0.16f, 0)), V(0.13f, 0.17f, 0.13f)), M_PROP, id));
      h = hm(h, mk(smax(sdEll(sub(q, V(0, 0.3f, 0)), V(0.15f, 0.08f, 0.15f)), 0.27f - q.y, 0.01f), M_TRUNK, id));
    } break;
    case P_BUSH: {
      float d = len(sub(q, V(0, 0.4f, 0))) - 0.55f;
      d = smin(d, len(sub(q, V(-0.5f, 0.3f, 0.1f))) - 0.42f, 0.2f);
      d = smin(d, len(sub(q, V(0.5f, 0.32f, -0.05f))) - 0.45f, 0.2f);
      h = hm(h, mk(d, M_LEAF, id));
    } break;
    case P_NOTE: {
      v3 nq = sub(q, V(0, 0.3f, 0));
      h = hm(h, mk(sdEll(sub(nq, V(0, 0, 0)), V(0.16f, 0.12f, 0.08f)), M_PROPGLOW, id));
      h = hm(h, mk(sdCap(nq, V(0.13f, 0, 0), V(0.13f, 0.5f, 0), 0.03f), M_PROPGLOW, id));
      h = hm(h, mk(sdCap(nq, V(0.13f, 0.5f, 0), V(0.3f, 0.38f, 0), 0.03f), M_PROPGLOW, id));
    } break;
    case P_CARROT: {
      v3 cq = q;
      if (P->p2 != 0) cq = add(rotZ(sub(q, V(0, 0.2f, 0)), -P->p2), V(0, 0.2f, 0));
      h = hm(h, mk(sdTaper(cq, V(0, 0.45f, 0), V(0, 0.0f, 0), 0.11f, 0.02f), M_PROP, id));
      for (int k = -1; k <= 1; k++) h = hm(h, mk(sdCap(cq, V(0, 0.45f, 0), V(k * 0.08f, 0.68f, 0), 0.025f), M_STEM, id));
    } break;
    case P_FLAKE: h = hm(h, mk(len(sub(q, V(0, 0.05f, 0))) - 0.05f, M_WHITE, id)); break;
    case P_KITE: {
      float cr = cosf(P->p1), sr = sinf(P->p1);
      v3 k = V(cr * q.x + sr * q.y, -sr * q.x + cr * q.y, q.z);
      float f = fabsf(k.x) / 0.36f + fabsf(k.y - 0.05f) / 0.52f - 1.0f;
      float d = fmaxf(f / 3.4f, fabsf(k.z) - 0.018f) - 0.006f;
      h = hm(h, mk(d, M_PROP, id));
      h = hm(h, mk(sdBox(sub(k, V(0, 0.05f, -0.03f)), V(0.012f, 0.5f, 0.012f), 0.004f), M_PROP2, id));
      h = hm(h, mk(sdBox(sub(k, V(0, 0.18f, -0.03f)), V(0.3f, 0.012f, 0.012f), 0.004f), M_PROP2, id));
      for (int b = 0; b < 4; b++) {
        float yy = -0.62f - 0.22f * b;
        float xx = 0.09f * sinf(b * 1.7f + P->p2);
        h = hm(h, mk(sdEll(sub(k, V(xx, yy, 0)), V(0.085f, 0.045f, 0.03f)), M_PROP2, id));
      }
    } break;
    case P_DOT: h = hm(h, mk(len(q) - 0.025f, M_PROP2, id)); break;
    case P_PINE: {
      h = hm(h, mk(sdCap(q, V(0, 0, 0), V(0, 0.45f, 0), 0.13f), M_TRUNK, id));
      float d = sdTaper(q, V(0, 0.32f, 0), V(0, 1.5f, 0), 1.1f, 0.06f);
      d = smin(d, sdTaper(q, V(0, 1.0f, 0), V(0, 2.15f, 0), 0.85f, 0.05f), 0.06f);
      d = smin(d, sdTaper(q, V(0, 1.7f, 0), V(0, 2.75f, 0), 0.6f, 0.03f), 0.06f);
      h = hm(h, mk(d, M_PROP, id));
    } break;
    case P_BOAT: {
      float hull = fmaxf(sdEll(sub(q, V(0, 0.16f, 0)), V(0.55f, 0.2f, 0.24f)), q.y - 0.2f);
      hull = fmaxf(hull, -sdEll(sub(q, V(0, 0.2f, 0)), V(0.47f, 0.08f, 0.17f)));
      h = hm(h, mk(hull, M_PROP, id));
      h = hm(h, mk(sdCap(q, V(-0.02f, 0.12f, 0), V(-0.02f, 0.95f, 0), 0.02f), M_TRUNK, id));
      float d2 = sdTri2(q.x, q.y, 0.02f, 0.28f, 0.02f, 0.9f, 0.42f, 0.3f);
      float wz = fabsf(q.z - 0.06f * sinf(3.14159f * fminf(fmaxf((q.y - 0.28f) / 0.62f, 0.f), 1.f)) * fminf(fmaxf(q.x / 0.4f, 0.f), 1.f)) - 0.01f;
      float ox = fmaxf(d2, 0.f), oz = fmaxf(wz, 0.f);
      h = hm(h, mk(fminf(fmaxf(d2, wz), 0.f) + sqrtf(ox * ox + oz * oz), M_PROP2, id));
    } break;
    case P_BELL: {
      /* swings around the top (y=0.62) by p1 radians, about the z axis */
      float cs = cosf(P->p1), sn = sinf(P->p1);
      v3 b = sub(q, V(0, 0.62f, 0));
      b = V(cs * b.x + sn * b.y, -sn * b.x + cs * b.y, b.z);
      b = add(b, V(0, 0.62f, 0));
      float d = sdTaper(b, V(0, 0.24f, 0), V(0, 0.5f, 0), 0.2f, 0.16f);
      { v3 r = sub(b, V(0, 0.13f, 0)); d = smin(d, sdTorus(V(r.x, r.z, r.y), 0.29f, 0.06f), 0.12f); }
      d = fmaxf(d, -sdEll(sub(b, V(0, 0.02f, 0)), V(0.27f, 0.22f, 0.27f)));
      h = hm(h, mk(d, M_PROP, id));
      h = hm(h, mk(len(sub(b, V(0, 0.07f, 0))) - 0.07f, M_PROP2, id));
      h = hm(h, mk(sdTorus(sub(b, V(0, 0.62f, 0)), 0.06f, 0.02f), M_PROP2, id));
    } break;
    case P_MAP: {                                            /* upright sheet facing +z, red X */
      h = hm(h, mk(sdBox(sub(q, V(0, 0.2f, 0)), V(0.26f, 0.19f, 0.006f), 0.006f), M_PROP, id));
      v3 x = sub(q, V(0.1f, 0.24f, 0.012f));
      v3 a1 = rotZ(x, 0.785f), a2 = rotZ(x, -0.785f);
      float dx = fminf(sdBox(a1, V(0.06f, 0.012f, 0.004f), 0.002f), sdBox(a2, V(0.06f, 0.012f, 0.004f), 0.002f));
      for (int k = 0; k < 4; k++) dx = fminf(dx, len(sub(q, V(-0.18f + 0.07f * k, 0.1f + 0.03f * (k % 2), 0.012f))) - 0.014f);
      h = hm(h, mk(dx, M_PROP2, id));
    } break;
    case P_CHEST: {                                          /* p1: lid open */
      v3 b = sub(q, V(0, 0.13f, 0));
      h = hm(h, mk(sdBox(b, V(0.19f, 0.12f, 0.13f), 0.015f), M_PROP, id));
      float band = fminf(sdBox(sub(b, V(0.12f, 0, 0)), V(0.02f, 0.125f, 0.135f), 0.004f), sdBox(sub(b, V(-0.12f, 0, 0)), V(0.02f, 0.125f, 0.135f), 0.004f));
      band = fminf(band, sdBox(sub(b, V(0, 0.06f, 0.135f)), V(0.035f, 0.045f, 0.012f), 0.004f));
      h = hm(h, mk(band, M_PROP2, id));
      v3 l = rotX(sub(q, V(0, 0.25f, -0.13f)), P->p1 * 1.9f);
      l = sub(l, V(0, 0, 0.13f));
      float lid = fmaxf(fmaxf(sqrtf(l.y * l.y + l.z * l.z) - 0.13f, fabsf(l.x) - 0.19f), -l.y);
      h = hm(h, mk(lid - 0.01f, M_PROP, id));
      float lb = fmaxf(fmaxf(fabsf(sqrtf(l.y * l.y + l.z * l.z) - 0.13f) - 0.012f, fabsf(fabsf(l.x) - 0.12f) - 0.02f), -l.y);
      h = hm(h, mk(lb, M_PROP2, id));
    } break;
    case P_BRUSH: {                                          /* toothbrush, origin at the handle end; p1: roll */
      v3 r = rotZ(q, P->p1);
      h = hm(h, mk(sdCap(r, V(0, 0, 0), V(0, 0.34f, 0), 0.022f), M_PROP, id));
      h = hm(h, mk(sdBox(sub(r, V(0, 0.38f, 0.035f)), V(0.018f, 0.05f, 0.022f), 0.006f), M_WHITE, id));
    } break;
    case P_HAT: {                                            /* party hat, origin at the base; p1: tilt (rotZ) */
      v3 r = rotZ(q, P->p1);
      float d = sdTaper(r, V(0, 0.0f, 0), V(0, 0.42f, 0), 0.17f, 0.012f);
      d = fmaxf(d, -r.y - 0.01f);
      float ang = atan2f(r.z, r.x);
      h = hm(h, mk(d, sinf(r.y * 28.0f + ang * 2.0f) > 0.35f ? M_PROP2 : M_PROP, id));
      h = hm(h, mk(len(sub(r, V(0, 0.46f, 0))) - 0.065f, M_PROP2, id));
      { v3 b = sub(r, V(0, 0.015f, 0)); h = hm(h, mk(sdTorus(V(b.x, b.z, b.y), 0.165f, 0.024f), M_PROP2, id)); }
    } break;
    case P_UMBRELLA: {                                       /* origin at the handle */
      v3 c = sub(q, V(0, 1.05f, 0));
      float e = sdEll(c, V(0.62f, 0.34f, 0.62f));
      float shell = fmaxf(fabsf(e) - 0.018f, -c.y);
      float ang = atan2f(c.z, c.x);
      h = hm(h, mk(shell, cosf(ang * 4.0f) > 0 ? M_PROP : M_PROP2, id));
      h = hm(h, mk(sdCylY(q, 0.022f, 0.12f, 1.42f), M_TRUNK, id));
      h = hm(h, mk(fmaxf(sdTorus(sub(q, V(0.07f, 0.12f, 0)), 0.07f, 0.022f), q.y - 0.12f), M_TRUNK, id));
      h = hm(h, mk(len(sub(q, V(0, 1.43f, 0))) - 0.035f, M_PROP2, id));
    } break;
    case P_BLOCK: {                                          /* p1: roll (tumbling) */
      v3 b = rotZ(sub(q, V(0, 0.18f, 0)), P->p1);
      h = hm(h, mk(sdBox(b, V(0.15f, 0.15f, 0.15f), 0.03f), M_PROP, id));
      v3 a = V(fabsf(b.x), fabsf(b.y), fabsf(b.z));
      float dz = sdBox(sub(a, V(0, 0, 0.18f)), V(0.09f, 0.09f, 0.004f), 0.004f);
      float dx = sdBox(sub(a, V(0.18f, 0, 0)), V(0.004f, 0.09f, 0.09f), 0.004f);
      float dy = sdBox(sub(a, V(0, 0.18f, 0)), V(0.09f, 0.004f, 0.09f), 0.004f);
      h = hm(h, mk(fminf(dz, fminf(dx, dy)), M_PROP2, id));
    } break;
    case P_DRUM: {
      float sq = 1.0f - 0.06f * P->p1;                       /* p1: hit squash */
      v3 b = V(q.x, q.y / sq, q.z);
      h = hm(h, mk(sdCylY(b, 0.33f, 0.02f, 0.42f) - 0.01f, M_PROP, id));
      h = hm(h, mk(sdCylY(b, 0.315f, 0.42f, 0.45f), M_WHITE, id));
      v3 r1 = sub(b, V(0, 0.05f, 0)), r2 = sub(b, V(0, 0.42f, 0));
      h = hm(h, mk(sdTorus(V(r1.x, r1.z, r1.y), 0.335f, 0.03f), M_PROP2, id));
      h = hm(h, mk(sdTorus(V(r2.x, r2.z, r2.y), 0.335f, 0.03f), M_PROP2, id));
    } break;
    case P_COOKIE: {
      float d = sdCylY(q, 0.2f, 0.02f, 0.06f) - 0.02f;
      h = hm(h, mk(d, M_PROP, id));
      const float cx[6] = {0.08f, -0.1f, 0.02f, -0.05f, 0.12f, -0.13f}, cz[6] = {0.05f, 0.08f, -0.1f, -0.02f, -0.07f, -0.06f};
      for (int k = 0; k < 6; k++)
        h = hm(h, mk(len(sub(q, V(cx[k], 0.08f, cz[k]))) - 0.03f, M_PROP2, id));
    } break;
    case P_BLANKET: {
      float d = sdBox(sub(q, V(0, 0.025f, 0)), V(0.64f, 0.02f, 0.64f), 0.012f);
      int ix = (int)floorf((q.x + 0.64f) / 0.32f), iz = (int)floorf((q.z + 0.64f) / 0.32f);
      h = hm(h, mk(d, ((ix + iz) & 1) ? M_PROP2 : M_PROP, id));
    } break;
    case P_MOONREF: {
      float d = sdEll(sub(q, V(0, 0.015f, 0)), V(0.5f, 0.015f, 0.42f));
      d = smax(d, -sdEll(sub(q, V(0.22f, 0.015f, -0.12f)), V(0.43f, 0.05f, 0.37f)), 0.03f);
      h = hm(h, mk(d, M_PROPGLOW, id));
    } break;
    case P_WAVE: {
      h = hm(h, mk(sdEll(sub(q, V(0, 0.2f, 0)), V(1.5f, 0.75f, 0.6f)), M_WATER, id));
      h = hm(h, mk(sdEll(sub(q, V(0, 0.82f, 0.2f)), V(1.3f, 0.16f, 0.3f)), M_WHITE, id));
    } break;
    case P_CASTLE: {
      float d = sdCylY(q, 0.55f, 0.0f, 0.3f) - 0.02f;
      d = fminf(d, sdCylY(q, 0.38f, 0.0f, 0.58f) - 0.015f);
      d = fminf(d, sdCylY(q, 0.22f, 0.0f, 0.84f) - 0.01f);
      for (int k = 0; k < 6; k++) {
        float a = k * 1.0472f;
        d = fminf(d, sdBox(sub(q, V(cosf(a) * 0.17f, 0.9f, sinf(a) * 0.17f)), V(0.045f, 0.06f, 0.045f), 0.008f));
      }
      for (int sg = -1; sg <= 1; sg += 2) {
        v3 tq = sub(q, V(sg * 0.47f, 0, 0.12f));
        d = fminf(d, sdCylY(tq, 0.1f, 0.0f, 0.5f) - 0.01f);
        h = hm(h, mk(sdTaper(tq, V(0, 0.5f, 0), V(0, 0.72f, 0), 0.13f, 0.015f), M_PROP2, id));
      }
      d = fmaxf(d, -sdBox(sub(q, V(0, 0.12f, 0.55f)), V(0.09f, 0.14f, 0.12f), 0.03f));
      h = hm(h, mk(d, M_PROP, id));
    } break;
    case P_BUBBLE:
      if (P->p1 > 0.5f) {   // big see-through bubble: a shiny rim facing the camera + a glint
        v3 bq = sub(q, V(0, 1.0f, 0));
        h = hm(h, mk(sdTorus(bq, 1.0f, 0.028f), M_WING, id));
        h = hm(h, mk(sdTorus(bq, 0.93f, 0.012f), M_WING, id));
        h = hm(h, mk(len(sub(bq, V(-0.45f, 0.5f, 0.2f))) - 0.09f, M_WING, id));
      } else h = hm(h, mk(len(sub(q, V(0, 0.25f, 0))) - 0.25f, M_WING, id));
      break;
    case P_LEAFP: {
      v3 lq = rotX(rotZ(sub(q, V(0, 0.05f, 0)), P->p1), P->p1 * 0.6f + P->p2);
      float d = sdFoot(lq, V(0.26f, 0.02f, 0.15f));
      d = fminf(d, sdCap(lq, V(0.24f, 0, 0), V(0.36f, 0, 0), 0.015f));
      h = hm(h, mk(d, M_PROP, id));
    } break;
    case P_MOON: {
      float d = len(q) - 1.0f;
      d = smax(d, -(len(sub(q, V(0.45f, 0.25f, 0.5f))) - 0.85f), 0.05f);
      h = hm(h, mk(d, M_PROPGLOW, id));
    } break;
    case P_SNOWMAN: {
      float d = len(sub(q, V(0, 0.55f, 0))) - 0.6f;
      d = smin(d, len(sub(q, V(0, 1.35f, 0))) - 0.42f, 0.08f);
      d = smin(d, len(sub(q, V(0, 1.95f, 0))) - 0.3f, 0.06f);
      h = hm(h, mk(d, M_WHITE, id));
      h = hm(h, mk(sdTaper(q, V(0, 1.95f, 0.25f), V(0, 1.93f, 0.55f), 0.06f, 0.01f), M_PROP2, id));
      for (int s = -1; s <= 1; s += 2) h = hm(h, mk(len(sub(q, V(s * 0.11f, 2.03f, 0.26f))) - 0.04f, M_DARK, id));
    } break;
    case P_DROP: h = hm(h, mk(sdEll(sub(q, V(0, 0.1f, 0)), V(0.08f, 0.1f, 0.08f)), P->p2 > 0.5f ? M_PROP : M_WATER, id)); break;
    case P_CONFETTI: { v3 c = rotX(rotZ(sub(q, V(0, 0.1f, 0)), P->p1), P->p1 * 0.7f); h = hm(h, mk(sdBox(c, V(0.09f, 0.05f, 0.01f), 0.005f), M_PROPGLOW, id)); } break;
    case P_HEART: {
      v3 s3 = rotY(sub(q, V(0, 0.1f, 0)), P->p1);
      float x = fabsf(s3.x) / 0.7f, y = s3.y / 0.7f, d2;
      if (y + x > 1.0f) d2 = sqrtf((x - 0.25f) * (x - 0.25f) + (y - 0.75f) * (y - 0.75f)) - 0.35355f;
      else {
        float a1 = x * x + (y - 1.0f) * (y - 1.0f);
        float m = 0.5f * fmaxf(x + y, 0.0f);
        float a2 = (x - m) * (x - m) + (y - m) * (y - m);
        d2 = sqrtf(fminf(a1, a2)) * (x - y > 0 ? 1.f : -1.f);
      }
      d2 *= 0.7f;
      float wz = fabsf(s3.z) - 0.05f;
      float dx = fmaxf(d2, 0), dz = fmaxf(wz, 0);
      h = hm(h, mk(fminf(fmaxf(d2, wz), 0) + sqrtf(dx * dx + dz * dz) - 0.05f, M_PROPGLOW, id));
    } break;
  }
  h.d *= sc;
  return h;
}

// ---------------- scene map ----------------
static __thread int g_list[MAXC + MAXP], g_nl = 0, g_use = 0, g_noground = 0, g_onlydyn = 0;
static inline void objSphere(int o, v3 *c, float *r) {
  if (o >= 100) {
    const Char *ch = &CH[o - 100]; const CDef *d = &CD[ch->type];
    *c = add(ch->pos, V(0, (d->bcy + ch->hop) * ch->scale, 0)); *r = d->brad * ch->scale * 1.3f;
  } else { *c = propCenter(&PR[o]); *r = propRad(&PR[o]) * PR[o].scale; }
}
// build list of objects whose bounding sphere the ray (ro,rd) passes within margin
static void buildList(v3 ro, v3 rd, float margin, int skipSky) {
  g_nl = 0;
  for (int i = 0; i < NP; i++) {
    if (PR[i].dyn && !g_dyn) continue;
    if (g_onlydyn && !PR[i].dyn) continue;
    if (skipSky && (PR[i].type == P_CLOUD || PR[i].type == P_MOON || PR[i].type == P_FLOWER || PR[i].type == P_NOTE || PR[i].type == P_RAINBOW || PR[i].type == P_DROP || PR[i].type == P_CONFETTI || PR[i].type == P_FLAKE || PR[i].type == P_LEAFP || PR[i].type == P_BUBBLE || PR[i].type == P_MOONREF || PR[i].type == P_DOT)) continue;
    v3 c; float r; objSphere(i, &c, &r); r += margin;
    v3 oc = sub(c, ro); float b = dot(oc, rd);
    float d2 = dot(oc, oc) - (b > 0 ? b * b : 0);
    if (d2 < r * r) g_list[g_nl++] = i;
  }
  if (g_dyn)
    for (int i = 0; i < NC; i++) {
      if (skipSky && CH[i].type == 5) continue;
      v3 c; float r; objSphere(100 + i, &c, &r); r += margin;
      v3 oc = sub(c, ro); float b = dot(oc, rd);
      float d2 = dot(oc, oc) - (b > 0 ? b * b : 0);
      if (d2 < r * r) g_list[g_nl++] = 100 + i;
    }
}
static H map(v3 p) {
  H h;
  if (g_noground) h = mk(1e9f, M_GROUND, -1);
  else { float gh = groundH(p.x, p.z); h = mk((p.y - gh) * 0.75f, M_GROUND, -1); }
  if (g_use) {
    for (int k = 0; k < g_nl; k++) {
      int o = g_list[k];
      v3 c; float r; objSphere(o, &c, &r);
      if (len(sub(p, c)) - r > h.d) continue;
      h = hm(h, o >= 100 ? charSDF(o - 100, p) : propSDF(o, p));
    }
    return h;
  }
  for (int i = 0; i < NP; i++) {
    if (PR[i].dyn && !g_dyn) continue;
    float b0 = len(sub(p, propCenter(&PR[i]))) - propRad(&PR[i]) * PR[i].scale;
    if (b0 > h.d) continue;
    h = hm(h, propSDF(i, p));
  }
  if (g_dyn)
    for (int i = 0; i < NC; i++) {
      const CDef *d = &CD[CH[i].type];
      v3 c = add(CH[i].pos, V(0, (d->bcy + CH[i].hop) * CH[i].scale, 0));
      float b0 = len(sub(p, c)) - d->brad * CH[i].scale * 1.3f;
      if (b0 > h.d) continue;
      h = hm(h, charSDF(i, p));
    }
  return h;
}

static v3 calcN(v3 p, float t) {
  const float e = 0.0005f + 0.0002f * t;
  v3 k1 = V(1, -1, -1), k2 = V(-1, -1, 1), k3 = V(-1, 1, -1), k4 = V(1, 1, 1);
  v3 n = add(add(mul(k1, map(add(p, mul(k1, e))).d), mul(k2, map(add(p, mul(k2, e))).d)),
             add(mul(k3, map(add(p, mul(k3, e))).d), mul(k4, map(add(p, mul(k4, e))).d)));
  return nrm(n);
}
static float softShadow(v3 ro, v3 rd, float k) {
  int sv[MAXC + MAXP], sn = g_nl, su = g_use;
  memcpy(sv, g_list, sizeof(int) * sn);
  buildList(ro, rd, 0.25f, 1);
  if (g_nl == 0) { memcpy(g_list, sv, sizeof(int) * sn); g_nl = sn; return 1.f; }
  g_use = 1; g_noground = 1;
  float res = 1, t = 0.02f, ph = 1e20f;
  for (int i = 0; i < 64 && t < 14; i++) {
    v3 pp = add(ro, mul(rd, t));
    if (pp.y > 9.f) break;
    H hh = map(pp);
    float h = hh.d;
    if (h > 1e8f) break;
    if (hh.m == M_BOUND) { ph = 1e20f; t += h; continue; }
    float y = h * h / (2.0f * ph);
    float dd = sqrtf(fmaxf(h * h - y * y, 0));
    res = fminf(res, k * dd / fmaxf(0.0001f, t - y));
    if (res < 0.002f) break;
    ph = h;
    t += clampf(h, 0.02f, 0.5f);
  }
  memcpy(g_list, sv, sizeof(int) * sn); g_nl = sn; g_use = su; g_noground = 0;
  return clampf(res, 0, 1);
}
static float calcAO(v3 p, v3 n) {
  float occ = 0, sca = 1;
  for (int i = 0; i < 3; i++) {
    float hr = 0.03f + 0.18f * i;
    float d = map(add(p, mul(n, hr))).d;
    occ += (hr - d) * sca; sca *= 0.75f;
  }
  return clampf(1 - 1.5f * occ, 0, 1);
}
static int isNight(void) { return (SKYT.x + SKYT.y + SKYT.z) < 0.15f; }
static v3 skyCol(v3 rd) {
  float t = clampf(rd.y * 1.6f + 0.1f, 0, 1);
  v3 c = mixv(SKYH, SKYT, t);
  float sd = clampf(dot(rd, L), 0, 1);
  c = add(c, mul(SUNC, 0.12f * powf(sd, 8.f) + 0.6f * powf(sd, 300.f) * (isNight() ? 0 : 1)));
  if (isNight() && rd.y > 0) {
    float u = atan2f(rd.x, rd.z) * 60.f, v = rd.y * 60.f;
    float iu = floorf(u), iv = floorf(v);
    float hsh = hash2(iu, iv);
    if (hsh > 0.96f) {
      float fu = u - iu - 0.5f, fv = v - iv - 0.5f;
      float s = expf(-(fu * fu + fv * fv) * 40.f) * (hsh - 0.96f) * 25.f;
      c = add(c, V(s, s, s * 0.9f));
    }
  }
  return c;
}

static v3 charColor(int ci, v3 p, int m, v3 n, float *ks, float *shin, float *wrap, float *emis) {
  const Char *c = &CH[ci];
  const CDef *d = &CD[c->type];
  v3 q = charLocal(c, p);
  v3 alb = V(0.5f, 0.5f, 0.5f);
  int T = c->type;
  *ks = 0.3f; *shin = 35; *wrap = 0.3f; *emis = 0;
  switch (m) {
    case M_BODY: {
      alb = mixv(srgbv(d->cBody), srgbv(d->cBody2), smst(d->bcy - 0.6f, d->bcy + 0.8f, q.y));
      if (T == 1) {
        alb = mixv(srgbv(d->cBody), srgbv(d->cBody2), smst(0.6f, 1.6f, q.y));
        alb = mixv(alb, srgb(0.55f, 0.6f, 0.7f), c->ex2 * 0.8f);
        *ks = 0.05f; *wrap = 0.6f;
      }
      if (d->hasBelly && q.z > 0.1f) {
        float bx = q.x / d->bellyR.x, by = (q.y - d->belly.y) / d->bellyR.y;
        float bb = bx * bx + by * by;
        alb = mixv(alb, srgbv(d->cBelly), 1 - smst(0.85f, 1.0f, bb));
      }
      if (T == 4 && q.z < 0.9f && q.y < 0.5f) alb = srgbv(d->cFeet);
      if (T == 6 && q.y > 2.1f) {
        v3 eq = q;
        float inner = smst(0.0f, 0.04f, eq.z) * (1 - smst(0.05f, 0.1f, fabsf(fabsf(eq.x) - 0.3f - 0.2f * c->ex2) - 0.0f));
        alb = mixv(alb, srgbv(d->cAcc1), inner * 0.9f);
      }
      if (d->mouthR.x > 0) {
        float mc = mouthCarve(d, c, q);
        if (mc < 0.02f && q.z > d->mouthC.z - d->mouthR.z * 1.5f) alb = srgb(0.45f, 0.10f, 0.12f);
      }
      if (d->cheekR > 0)
        for (int s = -1; s <= 1; s += 2) {
          float dc = len(sub(q, V(s * d->cheek.x, d->cheek.y, d->cheek.z)));
          alb = mixv(alb, srgb(1.0f, 0.50f, 0.52f), 0.7f * (1 - smst(d->cheekR * 0.6f, d->cheekR * 1.3f, dc)));
        }
      if (T == 0) { *ks = 0.35f; *shin = 40; *wrap = 0.35f; }
    } break;
    case M_ACC1:
      alb = srgbv(d->cAcc1);
      if (T == 2) {
        v3 s = sub(q, V(0, 0.92f, -0.30f));
        float a = atan2f(s.y, s.z), r = sqrtf(s.y * s.y + s.z * s.z);
        float st = sinf(a + r * 16.f);
        alb = mixv(srgbv(d->cAcc1), srgbv(d->cAcc2), smst(-0.2f, 0.2f, st));
        *ks = 0.45f; *shin = 50;
      }
      if (T == 3) { alb = mixv(srgbv(d->cAcc1), srgbv(d->cAcc2), smst(1.9f, 2.3f, q.y) * 0.8f); *ks = 0.05f; *wrap = 0.5f; }
      if (T == 4) {
        float cell = vnoise(q.x * 3.5f, q.z * 3.5f);
        alb = mixv(srgbv(d->cAcc1), srgb(0.40f, 0.33f, 0.20f), smst(0.45f, 0.55f, cell));
        alb = mixv(alb, srgbv(d->cAcc2), smst(1.05f, 1.25f, q.y + 0.08f * vnoise(q.x * 5, q.z * 5)));
        *ks = 0.15f;
      }
      if (T == 8) { *ks = 0.4f; *shin = 50; }
      break;
    case M_ACC2: alb = srgbv(d->cAcc2); break;
    case M_ACC3: alb = srgbv(d->cAcc3); break;
    case M_DARK:
      alb = srgbv(d->cDark);
      if (T == 4) {
        float dots = vnoise(q.x * 18.f, q.z * 18.f);
        if (dots > 0.7f) alb = srgb(1, 1, 1);
      }
      *ks = 0.3f; break;
    case M_WHITE: alb = srgb(0.98f, 0.97f, 0.95f); *ks = 0.1f; break;
    case M_TONGUE: alb = srgb(0.95f, 0.45f, 0.5f); *ks = 0.3f; *shin = 30; break;
    case M_TOOTH: alb = srgb(1, 1, 0.97f); *ks = 0.4f; *shin = 50; break;
    case M_GLOW: alb = srgbv(d->cGlow); *ks = 0.6f; *shin = 60; *emis = (T == 5) ? 0.6f + 0.6f * c->ex2 : 0.35f; break;
    case M_WING: alb = srgb(0.85f, 0.93f, 1.0f); *ks = 0.8f; *shin = 80; *emis = 0.25f; break;
    case M_FEET: alb = srgbv(d->cFeet); break;
    case M_EYE: {
      v3 ec = V(q.x < 0 ? -d->eye.x : d->eye.x, d->eye.y, d->eye.z);
      v3 dn = nrm(sub(q, ec));
      v3 pd = nrm(add(sub(charLocal(c, CAM), ec), V(0, -0.3f, 0)));
      pd = nrm(add(pd, V(c->lookx * 0.6f, c->looky * 0.6f, 0)));
      float cth = dot(dn, pd);
      alb = srgb(1, 1, 1);
      if (cth > 0.74f) alb = mixv(srgb(0.32f, 0.20f, 0.13f), srgb(0.05f, 0.035f, 0.035f), smst(0.82f, 0.86f, cth));
      v3 hl = nrm(add(pd, V(-0.25f, 0.3f, 0)));
      if (dot(dn, hl) > 0.982f) { alb = srgb(1, 1, 1); *emis = 0.6f; }
      v3 hl2 = nrm(add(pd, V(0.16f, -0.14f, 0)));
      if (dot(dn, hl2) > 0.995f) { alb = srgb(1, 1, 1); *emis = 0.4f; }
      *ks = 0.9f; *shin = 120; *wrap = 0;
      float lid = fmaxf(d->lid0, c->blink);
      float hap = c->happy;
      v3 lidc = (T == 1) ? srgb(0.95f, 0.96f, 1.0f) : (T == 4 ? srgbv(d->cBody) : srgbv(d->cBody));
      float outw = (q.x < 0 ? -dn.x : dn.x);
      int sadlid = c->sad > 0.01f && dn.y > 1.0f - c->sad * (0.5f + 0.75f * outw);
      if (sadlid || dn.y > 1.0f - 2.05f * lid || (hap > 0.01f && dn.y < -1.0f + 1.45f * hap - 0.9f * hap * dn.x * dn.x)) {
        alb = lidc; *ks = 0.3f; *shin = 40; *emis = 0;
      }
    } break;
  }
  return alb;
}

static v3 propColor(int pi, v3 p, int m, float *ks, float *shin, float *wrap, float *emis) {
  const Prop *P = &PR[pi];
  v3 col = srgbv(P->col);
  v3 q = rotY(mul(sub(p, P->pos), 1.0f / P->scale), -P->rot);
  *ks = 0.2f; *shin = 30; *wrap = 0.2f; *emis = 0;
  switch (m) {
    case M_PROP:
      switch (P->type) {
        case P_EGG: {
          v3 e = rotZ(q, -P->p2);
          float sp = vnoise(e.x * 7 + 10, e.y * 7) * vnoise(e.z * 7, e.y * 7 + 3);
          v3 base = srgb(0.98f, 0.95f, 0.88f);
          float inner = sdEll(sub(e, V(0, 0.55f, 0)), V(0.385f, 0.525f, 0.385f));
          if (inner < 0.0f) base = srgb(0.95f, 0.92f, 0.85f);
          v3 cc = mixv(base, col, smst(0.18f, 0.22f, sp));
          if (P->p1 > 0.0005f && P->p1 < 0.05f) {
            float cutY = 0.72f + 0.04f * sinf(atan2f(e.z, e.x) * 7.f);
            if (fabsf(e.y - cutY) < 0.012f) cc = srgb(0.35f, 0.28f, 0.22f);
          }
          *ks = 0.35f; *shin = 40;
          return cc;
        }
        case P_BALL: {
          v3 b = rotX(sub(q, V(0, 0.45f, 0)), P->p1);
          float a = atan2f(b.z, b.x);
          int seg = (int)floorf((a + 3.14159f) / 1.0472f) % 3;
          *ks = 0.5f; *shin = 60;
          if (P->p2 > 0.5f) { *ks = 0.9f; *shin = 140; return col; }
          if (fabsf(b.y) > 0.38f) return srgb(1, 1, 1);
          return seg == 0 ? col : (seg == 1 ? srgb(1, 1, 1) : srgb(0.3f, 0.6f, 1.0f));
        }
        case P_BALLOON: *ks = 0.7f; *shin = 90; return col;
        case P_GIFT: *ks = 0.3f; return col;
        case P_HOUSE: *ks = 0.3f; return srgb(1.0f, 0.60f, 0.18f);
        case P_ROCK: if (P->p1 > 0.5f) return col; return mixv(srgb(0.6f, 0.6f, 0.62f), srgb(0.72f, 0.72f, 0.7f), vnoise(q.x * 5, q.y * 5));
        case P_MUSHROOM: { float dots = vnoise(q.x * 14.f + 5, q.z * 14.f); return dots > 0.68f ? srgb(1, 1, 1) : col; }
        case P_CAKE: return col;
        case P_NUT: return srgb(0.75f, 0.5f, 0.28f);
        case P_CARROT: return srgb(1.0f, 0.5f, 0.1f);
        default: return col;
      }
    case M_PROP2:
      if (P->type == P_FLOWER) return srgb(1.0f, 0.85f, 0.25f);
      if (P->type == P_SNOWMAN) return srgb(1.0f, 0.5f, 0.1f);
      if (P->type == P_CAKE) return srgb(0.6f, 0.8f, 1.0f);
      if (P->type == P_CASTLE) return srgb(0.95f, 0.45f, 0.4f);
      if (P->type == P_KITE) return srgb(1.0f, 0.85f, 0.2f);
      if (P->type == P_BLANKET) return srgb(0.98f, 0.97f, 0.93f);
      if (P->type == P_BOAT) return srgb(0.98f, 0.97f, 0.93f);
      if (P->type == P_BELL) return srgb(0.95f, 0.8f, 0.3f);
      if (P->type == P_COOKIE) return srgb(0.32f, 0.17f, 0.1f);
      if (P->type == P_DRUM) return srgb(0.95f, 0.78f, 0.3f);
      if (P->type == P_BLOCK) return srgb(0.98f, 0.97f, 0.92f);
      if (P->type == P_UMBRELLA) return srgb(0.98f, 0.97f, 0.95f);
      if (P->type == P_MAP) return srgb(0.85f, 0.15f, 0.15f);
      if (P->type == P_CHEST) return srgb(0.98f, 0.8f, 0.25f);
      if (P->type == P_HAT) return srgb(0.98f, 0.97f, 0.93f);
      if (P->type == P_DOT) return srgb(0.35f, 0.3f, 0.28f);
      return srgb(1.0f, 0.95f, 0.5f);
    case M_PROPGLOW:
      *ks = 0.5f; *shin = 60;
      if (P->type == P_MOON) { *emis = 1.6f; return srgb(1.0f, 0.95f, 0.75f); }
      if (P->type == P_MOONREF) { *emis = 1.3f; return srgb(1.0f, 0.95f, 0.7f); }
      if (P->type == P_HOUSE) { *emis = 0.8f; return srgb(1.0f, 0.9f, 0.5f); }
      if (P->type == P_CAKE) { *emis = 2.0f; return srgb(1.0f, 0.75f, 0.3f); }
      if (P->type == P_CONFETTI) { *emis = 0.25f; return col; }
      *emis = 0.35f + P->p2; return col;
    case M_TRUNK: return srgb(0.48f, 0.32f, 0.20f);
    case M_STEM: return srgb(0.35f, 0.62f, 0.25f);
    case M_WHITE: return srgb(0.98f, 0.98f, 0.98f);
    case M_DARK: return srgb(0.1f, 0.1f, 0.1f);
    case M_LEAF: {
      *ks = 0.06f; *wrap = 0.35f;
      int v = (int)P->p1;
      float nz = vnoise(p.x * 2.f + pi, p.y * 2.f);
      if (P->type == P_BUSH) return mixv(srgb(0.30f, 0.58f, 0.25f), srgb(0.45f, 0.70f, 0.30f), nz);
      switch (v) {
        case 0: return mixv(srgb(0.98f, 0.55f, 0.15f), srgb(0.95f, 0.45f, 0.12f), nz);
        case 1: return mixv(srgb(0.98f, 0.80f, 0.25f), srgb(0.95f, 0.62f, 0.2f), nz);
        case 2: return mixv(srgb(0.35f, 0.62f, 0.25f), srgb(0.5f, 0.72f, 0.3f), nz);
        case 3: return mixv(srgb(1.0f, 0.75f, 0.85f), srgb(0.98f, 0.62f, 0.78f), nz);
        default: return mixv(srgb(0.95f, 0.97f, 1.0f), srgb(0.85f, 0.9f, 0.98f), nz);
      }
    }
    case M_CLOUD: *ks = 0; *wrap = 0.6f; return mixv(srgb(1, 1, 1), srgb(0.6f, 0.64f, 0.72f), P->p1);
    case M_WATER: *ks = 1.0f; *shin = 200; return srgb(0.45f, 0.65f, 0.9f);
    case M_WING: {
      // soap bubble: pale with a rainbow tint around the rim
      float a = atan2f(q.y - 0.25f, q.x) + q.z * 3.f;
      *ks = 1.0f; *shin = 160; *emis = 0.35f; *wrap = 0.4f;
      return mixv(srgb(0.85f, 0.93f, 1.0f), srgb(0.5f + 0.5f * sinf(a * 2.f), 0.5f + 0.5f * sinf(a * 2.f + 2.1f), 0.5f + 0.5f * sinf(a * 2.f + 4.2f)), 0.35f);
    }
    case M_RAINBOW: {
      float r = sqrtf(q.x * q.x + q.y * q.y);
      int k = (int)clampf(floorf((4.31f - r) / 0.22f), 0, 5);
      const float rc[6][3] = {{1, 0.3f, 0.3f}, {1, 0.6f, 0.2f}, {1, 0.9f, 0.3f}, {0.4f, 0.85f, 0.4f}, {0.35f, 0.6f, 1}, {0.65f, 0.4f, 0.9f}};
      *emis = 0.3f; *ks = 0.3f;
      return srgb(rc[k][0], rc[k][1], rc[k][2]);
    }
  }
  return col;
}

static __thread int g_lastKey; static __thread float g_lastT;
static __thread v3 g_amb, g_dir, g_hp; static __thread float g_sh;
static v3 render(v3 ro, v3 rd) {
  float t = 0.05f; H h = mk(1e9f, M_SKY, -1);
  int hit = 0;
  buildList(ro, rd, 0.05f, 0);
  g_use = 1;
  for (int i = 0; i < 180 && t < 90; i++) {
    v3 pp = add(ro, mul(rd, t));
    if (pp.y > 18.f && rd.y > 0) break;
    h = map(pp);
    if (h.d < 0.0009f * t) { hit = 1; break; }
    t += h.d;
  }
  v3 sky = skyCol(rd);
  g_lastKey = hit ? (h.id + 2) * 32 + h.m : 0; g_lastT = hit ? t : 1e4f;
  if (!hit) { g_amb = sky; g_dir = V(0, 0, 0); g_sh = 1; return sky; }
  v3 p = add(ro, mul(rd, t));
  // local object list around the hit point for normal + AO
  {
    int nl = 0;
    for (int i = 0; i < NP; i++) {
      if (PR[i].dyn && !g_dyn) continue;
      v3 c; float r; objSphere(i, &c, &r);
      if (len(sub(p, c)) - r < 0.7f) g_list[nl++] = i;
    }
    if (g_dyn)
      for (int i = 0; i < NC; i++) {
        v3 c; float r; objSphere(100 + i, &c, &r);
        if (len(sub(p, c)) - r < 0.7f) g_list[nl++] = 100 + i;
      }
    g_nl = nl; g_use = 1;
  }
  v3 n;
  if (h.id == -1) {
    p.y = groundH(p.x, p.z) + 0.0005f;
    const float e = 0.01f;
    float hx = groundH(p.x + e, p.z) - groundH(p.x - e, p.z), hz = groundH(p.x, p.z + e) - groundH(p.x, p.z - e);
    n = nrm(V(-hx, 2 * e, -hz));
  } else n = calcN(p, t);
  float ks = 0.1f, shin = 16, wrap = 0, emis = 0;
  v3 alb;
  if (h.id >= 0 && h.id < 100) {
    alb = charColor(h.id, p, h.m, n, &ks, &shin, &wrap, &emis);
    float sl = CH[h.id].sil;
    if (sl > 0) { alb = mixv(alb, srgb(0.10f, 0.08f, 0.16f), sl); ks *= 1 - sl * 0.92f; emis *= 1 - sl; }
  }
  else if (h.id >= 100) alb = propColor(h.id - 100, p, h.m, &ks, &shin, &wrap, &emis);
  else {
    float nz = vnoise(p.x * 1.3f, p.z * 1.3f) * 0.6f + vnoise(p.x * 5.f, p.z * 5.f) * 0.4f;
    if (GROUND == 1) { alb = mixv(srgb(0.88f, 0.92f, 0.98f), srgb(0.98f, 0.99f, 1.0f), nz); ks = 0.3f; shin = 20; }
    else if (GROUND == 2) { alb = mixv(srgb(0.93f, 0.82f, 0.6f), srgb(0.98f, 0.9f, 0.7f), nz); ks = 0.05f; }
    else { alb = mixv(srgb(0.36f, 0.66f, 0.27f), srgb(0.55f, 0.78f, 0.33f), nz); ks = 0.02f; }
  }
  float occ = NOAO ? 1.f : calcAO(p, n);
  g_use = 0;
  float ndl = dot(n, L);
  float dif = clampf((ndl + wrap) / (1 + wrap), 0, 1);
  float sh = NOSH ? 1.f : dif > 0.001f ? softShadow(add(p, mul(n, 0.004f + 0.0015f * t)), L, 10) : 0;
  v3 hv = nrm(sub(L, rd));
  float spe = powf(clampf(dot(n, hv), 0, 1), shin) * ks * (shin + 8) / 24.f;
  float skyd = clampf(0.5f + 0.5f * n.y, 0, 1);
  float bnc = clampf(0.5f - 0.5f * n.y, 0, 1);
  float fre = powf(clampf(1 + dot(n, rd), 0, 1), 3);
  v3 skyc = mul(mixv(SKYH, SKYT, 0.5f), AMB);
  v3 bncc = GROUND == 1 ? V(0.3f, 0.32f, 0.36f) : (GROUND == 2 ? V(0.3f, 0.25f, 0.15f) : V(0.20f, 0.28f, 0.10f));
  bncc = mul(bncc, AMB);
  v3 dir = add(mulv(alb, mul(SUNC, dif)), mul(SUNC, spe));
  v3 amb = mulv(alb, add(mul(skyc, skyd * occ), mul(bncc, bnc * occ)));
  amb = add(amb, mul(skyc, fre * occ * 0.35f * (h.id < 0 ? 0.2f : 1.f)));
  amb = add(amb, mul(alb, emis));
  float fog = clampf(1 - expf(-FOGD * t * t), 0, 0.9f);
  g_dir = mul(dir, 1 - fog);
  g_amb = add(mul(amb, 1 - fog), mul(sky, fog));
  g_sh = sh; g_hp = add(p, mul(n, 0.004f + 0.0015f * t));
  return add(g_amb, mul(g_dir, sh));
}

static float aces(float x) { return clampf((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0, 1); }

static void loadFrame(const float *F) {
  CAM = V(F[0], F[1], F[2]); TGT = V(F[3], F[4], F[5]); FOV = F[6];
  L = nrm(V(F[8], F[9], F[10]));
  SKYT = srgb(F[11], F[12], F[13]); SKYH = srgb(F[14], F[15], F[16]);
  SUNC = V(F[17], F[18], F[19]); AMB = F[20]; FOGD = F[21]; GROUND = (int)F[22];
  CACHEKEY = F[23]; NC = (int)F[24]; NP = (int)F[25];
  const float *C = F + 26;
  for (int i = 0; i < NC; i++, C += CF) {
    Char *c = &CH[i];
    c->type = (int)C[0]; c->pos = V(C[1], C[2], C[3]); c->rot = C[4]; c->scale = C[5]; c->hop = C[6];
    c->sy = C[7]; c->sx = 1.0f / sqrtf(C[7]); c->armL = C[8]; c->armR = C[9]; c->blink = C[10]; c->mouth = C[11];
    c->happy = C[12]; c->lookx = C[13]; c->looky = C[14]; c->wob = C[15]; c->walk = C[16]; c->ex1 = C[17]; c->ex2 = C[18]; c->tilt = C[19]; c->sil = C[20]; c->sad = C[21];
  }
  const float *P = F + 26 + FMAXC * CF;
  for (int i = 0; i < NP; i++, P += PF) {
    Prop *p = &PR[i];
    p->type = (int)P[0]; p->pos = V(P[1], P[2], P[3]); p->rot = P[4]; p->scale = P[5]; p->p1 = P[6]; p->p2 = P[7];
    p->col = V(P[8], P[9], P[10]); p->dyn = P[11] > 0.5f;
  }
}

static int Wd, Ht;
static v3 uu, vv, ww; static float fl;

static v3 primaryRay(float fi, float fj) {
  float px = (2 * fi - Wd) / Ht, py = -(2 * fj - Ht) / (float)Ht;
  return nrm(add(add(mul(uu, px), mul(vv, py)), mul(ww, fl)));
}

static void markSphere(unsigned char *mask, v3 c, float r) {
  v3 d = sub(c, CAM);
  float z = dot(d, ww);
  if (z < r + 0.2f) { memset(mask, 1, (size_t)Wd * Ht); return; }
  float x = dot(d, uu) / z * fl, y = dot(d, vv) / z * fl;
  float ci = (x * Ht + Wd) * 0.5f, cj = (Ht - y * Ht) * 0.5f;
  float rp = r * fl / sqrtf(z * z - r * r) * Ht * 0.5f * 1.15f + 4;
  int i0 = (int)fmaxf(0, ci - rp), i1 = (int)fminf(Wd - 1, ci + rp);
  int j0 = (int)fmaxf(0, cj - rp), j1 = (int)fminf(Ht - 1, cj + rp);
  for (int j = j0; j <= j1; j++) memset(mask + (size_t)j * Wd + i0, 1, i1 >= i0 ? i1 - i0 + 1 : 0);
}
static void markObject(unsigned char *mask, v3 c, float r) {
  markSphere(mask, c, r);
  float g = groundH(c.x, c.z);
  float tt = (c.y - g + r) / fmaxf(L.y, 0.2f);
  for (int k = 1; k <= 3; k++) {
    v3 s = sub(c, mul(L, tt * k / 3.0f));
    markSphere(mask, s, r * 1.15f);
  }
}

static void toBytes(const float *buf, unsigned char *img, size_t n) {
  for (size_t i = 0; i < n; i++) img[i] = (unsigned char)(powf(aces(buf[i] * 0.95f), 1 / 2.2f) * 255.f + 0.5f);
}

// render pixels where mask (or all if mask NULL) into buf, with adaptive AA on geometric edges
static int *KEYB; static float *TB;
static void renderInto(float *buf, const unsigned char *mask, unsigned char *edge) {
#pragma omp parallel for schedule(dynamic, 2)
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      if (mask && !mask[k]) continue;
      v3 c = render(CAM, primaryRay(i + 0.5f, j + 0.5f));
      buf[k * 3] = c.x; buf[k * 3 + 1] = c.y; buf[k * 3 + 2] = c.z;
      KEYB[k] = g_lastKey; TB[k] = g_lastT;
    }
#pragma omp parallel for
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      edge[k] = 0;
      if (mask && !mask[k]) continue;
      const int nb[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
      for (int a = 0; a < 4; a++) {
        int ii = i + nb[a][0], jj = j + nb[a][1];
        if (ii < 0 || jj < 0 || ii >= Wd || jj >= Ht) continue;
        size_t kk = (size_t)jj * Wd + ii;
        if (KEYB[kk] != KEYB[k] || fabsf(TB[kk] - TB[k]) > 0.04f * TB[k]) { edge[k] = 1; break; }
      }
    }
#pragma omp parallel for schedule(dynamic, 2)
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      if (!edge[k] || NOAA) continue;
      const float off[3][2] = {{0.33f, 0.33f}, {-0.33f, 0.0f}, {0.0f, -0.33f}};
      float *o = buf + k * 3;
      v3 acc = V(o[0], o[1], o[2]);
      for (int a = 0; a < 3; a++) acc = add(acc, render(CAM, primaryRay(i + 0.5f + off[a][0], j + 0.5f + off[a][1])));
      acc = mul(acc, 0.25f);
      o[0] = acc.x; o[1] = acc.y; o[2] = acc.z;
    }
}

static float *CAMB, *CDIR, *CSH, *CHP, *BGT; static int *BGK;
// store per-pixel components of the static background (center sample)
static void cacheComponents(void) {
#pragma omp parallel for schedule(dynamic, 2)
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      render(CAM, primaryRay(i + 0.5f, j + 0.5f));
      CAMB[k * 3] = g_amb.x; CAMB[k * 3 + 1] = g_amb.y; CAMB[k * 3 + 2] = g_amb.z;
      CDIR[k * 3] = g_dir.x; CDIR[k * 3 + 1] = g_dir.y; CDIR[k * 3 + 2] = g_dir.z;
      CSH[k] = g_sh; CHP[k * 3] = g_hp.x; CHP[k * 3 + 1] = g_hp.y; CHP[k * 3 + 2] = g_hp.z;
      BGK[k] = g_lastKey; BGT[k] = g_lastT;
    }
}
static int rayHitsDyn(v3 ro, v3 rd, float tmax, float grow) {
  for (int i = 0; i < NC; i++) {
    const CDef *d = &CD[CH[i].type];
    v3 c = add(CH[i].pos, V(0, (d->bcy + CH[i].hop) * CH[i].scale, 0));
    float r = d->brad * CH[i].scale * grow;
    v3 oc = sub(c, ro); float b = dot(oc, rd);
    float d2 = dot(oc, oc) - b * b;
    if (d2 < r * r) { float th = sqrtf(r * r - d2); if (b + th > 0 && b - th < tmax) return 1; }
  }
  for (int i = 0; i < NP; i++) {
    if (!PR[i].dyn) continue;
    v3 c = propCenter(&PR[i]); float r = propRad(&PR[i]) * PR[i].scale * grow;
    v3 oc = sub(c, ro); float b = dot(oc, rd);
    float d2 = dot(oc, oc) - b * b;
    if (d2 < r * r) { float th = sqrtf(r * r - d2); if (b + th > 0 && b - th < tmax) return 1; }
  }
  return 0;
}
static void renderDynamic(float *buf, const float *bg, unsigned char *edge, long *nfull) {
  long cnt = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+:cnt)
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      v3 rd = primaryRay(i + 0.5f, j + 0.5f);
      v3 c;
      if (rayHitsDyn(CAM, rd, BGT[k] + 0.5f, 1.05f)) {
        c = render(CAM, rd); cnt++;
        edge[k] = 2;
        KEYB[k] = g_lastKey; TB[k] = g_lastT;
      } else {
        edge[k] = 0; KEYB[k] = BGK[k]; TB[k] = BGT[k];
        v3 hp = V(CHP[k * 3], CHP[k * 3 + 1], CHP[k * 3 + 2]);
        float dl = CDIR[k * 3] + CDIR[k * 3 + 1] + CDIR[k * 3 + 2];
        if (BGT[k] < 1e3f && dl > 1e-4f && CSH[k] > 0.002f && rayHitsDyn(hp, L, 30.f, 1.0f)) {
          g_onlydyn = 1; g_noground = 1;
          float shd = softShadow(hp, L, 10);
          g_onlydyn = 0; g_noground = 0;
          float sh = fminf(CSH[k], shd);
          c = V(CAMB[k * 3] + CDIR[k * 3] * sh, CAMB[k * 3 + 1] + CDIR[k * 3 + 1] * sh, CAMB[k * 3 + 2] + CDIR[k * 3 + 2] * sh);
        } else c = V(bg[k * 3], bg[k * 3 + 1], bg[k * 3 + 2]);
      }
      buf[k * 3] = c.x; buf[k * 3 + 1] = c.y; buf[k * 3 + 2] = c.z;
    }
  *nfull = cnt;
  // edges among freshly rendered pixels
#pragma omp parallel for
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      if (edge[k] != 2) continue;
      int e = 0;
      const int nb[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
      for (int a = 0; a < 4; a++) {
        int ii = i + nb[a][0], jj = j + nb[a][1];
        if (ii < 0 || jj < 0 || ii >= Wd || jj >= Ht) continue;
        size_t kk = (size_t)jj * Wd + ii;
        if (KEYB[kk] != KEYB[k] || fabsf(TB[kk] - TB[k]) > 0.04f * TB[k]) { e = 1; break; }
      }
      edge[k] = e ? 3 : 2;
    }
#pragma omp parallel for schedule(dynamic, 2)
  for (int j = 0; j < Ht; j++)
    for (int i = 0; i < Wd; i++) {
      size_t k = (size_t)j * Wd + i;
      if (edge[k] != 3 || NOAA) continue;
      const float off[3][2] = {{0.33f, 0.33f}, {-0.33f, 0.0f}, {0.0f, -0.33f}};
      float *o = buf + k * 3;
      v3 acc = V(o[0], o[1], o[2]);
      for (int a = 0; a < 3; a++) acc = add(acc, render(CAM, primaryRay(i + 0.5f + off[a][0], j + 0.5f + off[a][1])));
      acc = mul(acc, 0.25f);
      o[0] = acc.x; o[1] = acc.y; o[2] = acc.z;
    }
}

int main(int argc, char **argv) {
  initDefs();
  NOAA = getenv("NOAA") != 0; NOSH = getenv("NOSH") != 0; NOAO = getenv("NOAO") != 0;
  FILE *f = fopen(argv[1], "rb");
  if (!f) { fprintf(stderr, "no scene\n"); return 1; }
  int hdr[5];
  if (fread(hdr, 4, 5, f) != 5) return 1;
  Wd = hdr[0]; Ht = hdr[1];
  int nf = hdr[2];
  FMAXC = hdr[3]; FMAXP = hdr[4];
  if (FMAXC > MAXC || FMAXP > MAXP) { fprintf(stderr, "scene too big\n"); return 1; }
  int f0 = argc > 2 ? atoi(argv[2]) : 0, f1 = argc > 3 ? atoi(argv[3]) : nf;
  if (f1 > nf) f1 = nf;
  float *F = malloc(sizeof(float) * FRAME_FLOATS);
  size_t npx = (size_t)Wd * Ht;
  float *bg = malloc(npx * 3 * sizeof(float)), *buf = malloc(npx * 3 * sizeof(float));
  unsigned char *img = malloc(npx * 3), *mask = malloc(npx), *edge = malloc(npx);
  KEYB = malloc(npx * sizeof(int)); TB = malloc(npx * sizeof(float));
  CAMB = malloc(npx * 3 * sizeof(float)); CDIR = malloc(npx * 3 * sizeof(float)); CSH = malloc(npx * sizeof(float));
  CHP = malloc(npx * 3 * sizeof(float)); BGT = malloc(npx * sizeof(float)); BGK = malloc(npx * sizeof(int));
  float lastKey = -1e9f;
  int stats_full = 0, stats_part = 0; double frac = 0;
  for (int fr = f0; fr < f1; fr++) {
    fseek(f, 20 + (long)fr * FRAME_FLOATS * 4, SEEK_SET);
    if (fread(F, 4, FRAME_FLOATS, f) != FRAME_FLOATS) break;
    loadFrame(F);
    ww = nrm(sub(TGT, CAM)); uu = nrm(cross(ww, V(0, 1, 0))); vv = cross(uu, ww);
    fl = 1.0f / tanf(FOV * 0.5f * 3.14159265f / 180.f);
    if (CACHEKEY < 0 || getenv("R3D_NOCACHE")) {
      g_dyn = 1; renderInto(buf, NULL, edge); stats_full++;
    } else {
      if (CACHEKEY != lastKey) { g_dyn = 0; renderInto(bg, NULL, edge); cacheComponents(); lastKey = CACHEKEY; }
      g_dyn = 1;
      if (!getenv("R3D_RECT")) {
        long nf = 0; renderDynamic(buf, bg, edge, &nf);
        frac += (double)nf / npx; stats_part++;
        toBytes(buf, img, npx * 3);
        fwrite(img, 1, npx * 3, stdout);
        fflush(stdout);
        continue;
      }
      memset(mask, 0, npx);
      for (int i = 0; i < NC; i++) {
        const CDef *d = &CD[CH[i].type];
        v3 c = add(CH[i].pos, V(0, (d->bcy + CH[i].hop) * CH[i].scale, 0));
        markObject(mask, c, d->brad * CH[i].scale * 1.15f);
      }
      for (int i = 0; i < NP; i++) if (PR[i].dyn) markObject(mask, propCenter(&PR[i]), propRad(&PR[i]) * PR[i].scale);
      size_t cnt = 0;
      for (size_t k = 0; k < npx; k++) cnt += mask[k];
      frac += (double)cnt / npx;
      memcpy(buf, bg, npx * 3 * sizeof(float));
      g_dyn = 1; renderInto(buf, mask, edge); stats_part++;
    }
    toBytes(buf, img, npx * 3);
    fwrite(img, 1, npx * 3, stdout);
    fflush(stdout);
  }
  fprintf(stderr, "frames full=%d partial=%d avgmask=%.2f\n", stats_full, stats_part, stats_part ? frac / stats_part : 0);
  return 0;
}
