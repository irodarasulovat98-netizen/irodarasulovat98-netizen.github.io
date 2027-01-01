// Our series hero (design 4) as a thumbprint-clay toy, raymarched in C++.
// White/orange shell, black glass face screen with glowing eyes, heart core.
// usage: robot W H from to outdir [heartR heartG heartB]
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <filesystem>
#include "../04_toad/math.hpp"

inline V rotX(V p, float a) { float c = std::cos(a), s = std::sin(a); return {p.x, c * p.y - s * p.z, s * p.y + c * p.z}; }
inline float sdRoundBox(V p, V b, float r) {
    V q(std::fabs(p.x) - b.x + r, std::fabs(p.y) - b.y + r, std::fabs(p.z) - b.z + r);
    V m(std::max(q.x, 0.f), std::max(q.y, 0.f), std::max(q.z, 0.f));
    return len(m) + std::min(std::max(q.x, std::max(q.y, q.z)), 0.f) - r;
}
inline float sdHeart2(float x, float y) {  // iq heart, tip at (0,0), top ~ y=1
    x = std::fabs(x);
    auto d2 = [](float a, float b) { return a * a + b * b; };
    if (y + x > 1) return std::sqrt(d2(x - 0.25f, y - 0.75f)) - 0.35355f;
    float m = 0.5f * std::max(x + y, 0.f);
    return std::sqrt(std::min(d2(x, y - 1), d2(x - m, y - m))) * (x - y > 0 ? 1.f : -1.f);
}

// ---- performance (frames, 24 fps; on twos except the hop) -----------------
constexpr int LAST = 131;
inline int stepped(int f) { return f; }   // every frame exposed: smooth, clear motion
struct Track {
    std::vector<std::pair<float, float>> k;
    Track(std::initializer_list<std::pair<float, float>> l) : k(l) {}
    float operator()(float f) const {
        if (f <= k.front().first) return k.front().second;
        for (size_t i = 1; i < k.size(); ++i)
            if (f <= k[i].first) { float t = (f - k[i - 1].first) / (k[i].first - k[i - 1].first); t = t * t * (3 - 2 * t); return mixf(k[i - 1].second, k[i].second, t); }
        return k.back().second;
    }
};
const Track tTilt{{0, 0}, {16, 0.05f}, {26, -0.12f}, {34, 0.2f}, {44, 0.15f}, {52, -0.15f}, {60, 0.15f}, {68, -0.15f}, {76, 0.12f}, {82, 0}, {131, 0.06f}};
const Track tNod{{0, 0.05f}, {16, 0.05f}, {20, 0.18f}, {25, -0.2f}, {32, -0.12f}, {40, 0.15f}, {46, 0.0f}, {80, 0.0f}, {84, 0.15f}, {92, -0.15f}, {104, 0.18f}, {112, -0.05f}, {131, 0}};
const Track tYaw{{0, -0.55f}, {16, -0.55f}, {23, 0.08f}, {27, -0.04f}, {32, 0}, {131, 0}};
const Track tBlink{{0, 1}, {8, 1}, {10, 0.06f}, {12, 1}, {64, 1}, {66, 0.06f}, {68, 1}, {126, 1}, {128, 0.06f}, {130, 1}, {131, 1}};
const Track tEye{{0, 0.9f}, {20, 0.9f}, {24, 1.45f}, {36, 1.35f}, {44, 1.0f}, {131, 1.0f}};
const Track tWow{{0, 0}, {21, 0}, {24, 1}, {36, 1}, {42, 0}, {131, 0}};
const Track tHappy{{0, 0}, {44, 0}, {48, 1}, {78, 1}, {82, 0}, {100, 0}, {104, 1}, {131, 1}};
const Track tArmA{{0, 0.2f}, {20, 0.2f}, {24, 0.9f}, {34, 0.4f}, {42, 0.2f}, {48, 2.0f}, {78, 2.0f}, {84, 0.35f}, {88, 0.0f}, {94, 2.6f}, {104, 2.4f}, {110, 2.55f}, {131, 2.55f}};
const Track tArmL{{0, 0.2f}, {20, 0.2f}, {24, 0.9f}, {34, 0.4f}, {42, 0.2f}, {84, 0.35f}, {88, 0.0f}, {94, 2.6f}, {104, 2.4f}, {110, 2.55f}, {131, 2.55f}};
const Track tWaveAmp{{0, 0}, {48, 0}, {52, 1}, {74, 1}, {78, 0}, {131, 0}};
const Track tHop{{0, 0}, {18, 0}, {21, -0.05f}, {25, 0.12f}, {28, 0.0f}, {30, -0.03f}, {33, 0}, {80, 0}, {85, -0.09f}, {87, -0.1f}, {92, 0.38f}, {95, 0.42f}, {98, 0.3f}, {101, -0.08f}, {104, 0.01f}, {107, 0}, {131, 0}};
const Track tSpin{{0, 0}, {87, 0}, {100, 6.2832f}, {131, 6.2832f}};
const Track tLean{{0, 0}, {20, 0}, {25, -0.12f}, {32, 0.04f}, {40, 0}, {131, 0}};
const Track tHeart{{0, 0.7f}, {20, 0.7f}, {24, 1.6f}, {34, 1.0f}, {86, 1.0f}, {95, 1.8f}, {108, 1.2f}, {131, 1.2f}};

enum { M_SKY, M_FLOOR, M_WALL, M_WHITE, M_ORANGE, M_DARK, M_GREY, M_SCREEN, M_HEART, M_STAR };

struct Print { V c, t1, t2; float rho, depth, amp, lambda; };
static float prints(V p, const std::vector<Print> &ps, float &ridge) {
    float d = 0;
    ridge = 0;
    for (const Print &pr : ps) {
        V q = p - pr.c; float r2 = dot(q, q) / (pr.rho * pr.rho);
        if (r2 >= 1) continue;
        float fall = (1 - r2) * (1 - r2), u = dot(q, pr.t1), v = dot(q, pr.t2);
        float s = std::sin((std::sqrt(u * u + v * v * 1.4f) + 0.008f * vnoise(p * 40.f)) * 6.2831853f / pr.lambda);
        d += -pr.depth * fall + pr.amp * fall * s; ridge += fall * s;
    }
    return d;
}

struct Hit { int mat = M_SKY; V local; float ridge = 0; V col; };

struct Robot {
    float f, tilt, nod, yaw, blink, eye, wow, happy, armA, armL, wave, hop, heart, squash, spin, lean, sway;
    V heartCol;
    std::vector<Print> ps, floorPs;
    V headPivot;

    void pose(float fr) {
        f = fr; tilt = tTilt(fr); nod = tNod(fr); yaw = tYaw(fr); blink = tBlink(fr); eye = tEye(fr);
        wow = tWow(fr); happy = tHappy(fr); armA = tArmA(fr); armL = tArmL(fr); wave = tWaveAmp(fr) * std::sin((fr - 48) * 0.6f);
        spin = tSpin(fr); lean = tLean(fr); sway = 0.07f * tWaveAmp(fr) * std::sin((fr - 48) * 0.3f);
        hop = tHop(fr) + 0.012f * std::sin(fr * 0.2f);
        squash = hop < 0 ? 1 + hop * 1.8f : 1 + std::min(0.08f, hop * 0.25f);   // squash and stretch
        heart = tHeart(fr) * (0.9f + 0.1f * std::sin(fr * 0.5f));
        headPivot = V(0, 1.0f, 0);
        auto mk = [&](V c, V n, float roll, float rho) { Frame F = frameFrom(n, roll); ps.push_back({c, F.u, F.w, rho, 0.006f, 0.0011f, 0.02f}); };
        ps.clear(); if (true) { floorPs.clear(); return; }
        mk(V(-0.3f, 1.78f, 0.35f), V(-0.4f, 0.7f, 0.5f), 0.3f, 0.17f);
        mk(V(0.42f, 1.6f, 0.2f), V(0.8f, 0.3f, 0.4f), 1.4f, 0.15f);
        mk(V(0.2f, 0.72f, 0.28f), V(0.3f, 0, 1), 2.1f, 0.13f);
        mk(V(-0.28f, 0.6f, 0.2f), V(-0.6f, -0.2f, 0.7f), 0.8f, 0.13f);
        floorPs.clear();
        for (int i = 0; i < 5; ++i) { Frame F = frameFrom(V(0, 1, 0), i * 1.3f); floorPs.push_back({V(-1.6f + i * 0.9f, 0, 0.6f + 0.5f * hash1(i)), F.u, F.w, 0.3f, 0.012f, 0.002f, 0.03f}); }
    }
    // body space: hop + squash around the floor
    V bodyP(V p) const { V q = p - V(0, std::max(0.f, hop), 0); q = rotY(q, -spin); q = rotZ(q, -sway); q = rotX(q, -lean); q.y /= squash; return q; }
    V headLocal(V q) const {  // from body space
        V r = q - headPivot;
        r = rotY(r, -yaw); r = rotX(r, -nod); r = rotZ(r, -tilt);
        return r - V(0, 0.52f, 0);   // head centre 0.52 above the neck pivot
    }

    float head(V h, Hit *hit, float best) const {
        if (len(h) - 0.9f > best) return 1e9f;
        float shell = sdEllipsoid(h, V(0.66f, 0.6f, 0.6f));
        float rid = 0;
        if (shell < 0.05f) shell -= prints(h + V(0, 1.52f, 0), ps, rid);
        V sc = h - V(0, -0.02f, 0.3f);
        float frame = std::max(std::max(sdRoundBox(sc, V(0.5f, 0.37f, 0.4f), 0.2f), -sdRoundBox(sc, V(0.445f, 0.325f, 0.6f), 0.17f)), sdEllipsoid(h, V(0.675f, 0.615f, 0.615f)));
        float screen = std::max(sdRoundBox(sc, V(0.44f, 0.32f, 0.4f), 0.17f), sdEllipsoid(h, V(0.655f, 0.6f, 0.612f)));
        float recess = sdRoundBox(sc, V(0.44f, 0.32f, 0.6f), 0.17f);
        float body = smax(shell, -recess, 0.01f);
        float top = std::max(sdRoundBox(h - V(0, 0.52f, 0.12f), V(0.3f, 0.2f, 0.24f), 0.06f), sdEllipsoid(h, V(0.685f, 0.625f, 0.625f)));
        float d = body; int m = M_WHITE;
        if (frame < d) { d = frame; m = M_GREY; }
        if (screen < d) { d = screen; m = M_SCREEN; }
        if (top < d) { d = top; m = M_ORANGE; }
        for (int s = -1; s <= 1; s += 2) {   // ear discs
            V e = h - V(0.63f * s, -0.02f, -0.02f);
            float rr = std::sqrt(e.y * e.y + e.z * e.z);
            float disc = std::max(rr - 0.19f, std::fabs(e.x) - 0.06f) - 0.02f;
            float cap = std::max(rr - 0.11f, std::fabs(e.x - 0.03f * s) - 0.06f) - 0.015f;
            if (disc < d) { d = disc; m = M_ORANGE; }
            if (cap < d) { d = cap; m = M_WHITE; }
        }
        if (hit && d < best) { hit->mat = m; hit->local = h; hit->ridge = rid; }
        return d;
    }

    float arm(V q, int s, float a, float b, float &dk, float &org) const {
        V S(0.47f * s, 0.93f, 0);
        V E = S + V(std::sin(a) * s, -std::cos(a), 0.06f) * 0.31f;
        V H = E + V(std::sin(a + b) * s, -std::cos(a + b), 0.1f) * 0.29f;
        float up = sdCapsule(q, S, E, 0.085f);
        V cd = norm(H - E);
        float cuff = sdCapsule(q, E + cd * 0.02f, E + cd * 0.12f, 0.1f);
        float fore = sdCapsule(q, E, H, 0.08f);
        V hd = H + cd * 0.07f;
        float hand = sdEllipsoid(q - hd, V(0.075f, 0.085f, 0.06f));
        hand = smin(hand, sdCapsule(q, hd, hd + cd * 0.08f + V(0.03f * s, 0, 0.02f), 0.028f), 0.02f);
        hand = smin(hand, sdCapsule(q, hd, hd + V(-0.06f * s, 0.02f, 0.05f), 0.026f), 0.02f);
        float sh = len(q - S) - 0.14f;
        dk = hand; org = std::min(cuff, sh);
        return smin(up, fore, 0.03f);
    }

    float map(V p, Hit *hit = nullptr) const {
        // room: floor + soft cove into the wall
        float fl = p.y, wall = p.z + 2.6f;
        float rid = 0;
        if (p.y < 0.05f && p.z > -1.5f) fl += prints(p, floorPs, rid) * 0.5f;
        float room = smin(fl, wall, 1.2f);
        float best = room;
        if (hit) { hit->mat = wall < fl - 0.3f ? M_WALL : M_FLOOR; hit->local = p; hit->ridge = rid; }
        // bright toy props: balls, blocks, floating balloons
        struct Prop { int kind; V c; V sz; V col; };
        static const Prop props[] = {
            {0, V(-1.55f, 0.32f, -0.6f), V(0.32f, 0, 0), V(0.95f, 0.15f, 0.2f)},
            {0, V(1.65f, 0.24f, -0.3f), V(0.24f, 0, 0), V(0.15f, 0.45f, 1.0f)},
            {0, V(2.0f, 0.15f, 0.55f), V(0.15f, 0, 0), V(0.25f, 0.85f, 0.3f)},
            {1, V(-2.0f, 0.22f, 0.35f), V(0.22f, 0.22f, 0.22f), V(0.6f, 0.25f, 0.95f)},
            {1, V(-2.02f, 0.62f, 0.33f), V(0.18f, 0.18f, 0.18f), V(1.0f, 0.8f, 0.1f)},
            {1, V(-1.3f, 0.16f, 0.75f), V(0.16f, 0.16f, 0.16f), V(0.1f, 0.8f, 0.85f)},
            {2, V(-1.0f, 2.3f, -1.6f), V(0.22f, 0.28f, 0.22f), V(1.0f, 0.35f, 0.6f)},
            {2, V(1.2f, 2.5f, -1.8f), V(0.2f, 0.26f, 0.2f), V(1.0f, 0.75f, 0.1f)},
            {2, V(2.3f, 2.1f, -1.5f), V(0.18f, 0.24f, 0.18f), V(0.3f, 0.6f, 1.0f)},
        };
        int pi = 0;
        for (const Prop &pr : props) {
            V c = pr.c;
            if (pr.kind == 2) c.y += 0.06f * std::sin(f * 0.09f + pi * 1.7f);
            V q = p - c;
            float dp;
            if (pr.kind == 0) dp = len(q) - pr.sz.x;
            else if (pr.kind == 1) dp = sdRoundBox(rotY(q, 0.4f * pi), pr.sz, 0.05f);
            else dp = std::min(sdEllipsoid(q, pr.sz), sdCapsule(q, V(0, -pr.sz.y, 0), V(0.05f * std::sin(pi + 0.f), -pr.sz.y - 0.8f, 0), 0.006f));
            if (dp < best) { best = dp; if (hit) { hit->mat = M_STAR; hit->col = pr.col; hit->local = q; } }
            ++pi;
        }
        V q = bodyP(p);
        if (len(q - V(0, 0.95f, 0)) - 1.6f > best) return best;
        float d = 1e9f; int m = M_WHITE; float r2 = 0;
        // torso, pelvis, belt, collar
        float torso = sdEllipsoid(q - V(0, 0.74f, 0), V(0.42f, 0.36f, 0.31f));
        if (torso < 0.04f) torso -= prints(q, ps, r2);
        float pelvis = sdEllipsoid(q - V(0, 0.47f, 0), V(0.33f, 0.15f, 0.27f));
        float white = smin(torso, pelvis, 0.08f);
        float belt = std::max(sdEllipsoid(q - V(0, 0.55f, 0), V(0.4f, 0.1f, 0.3f)), std::fabs(q.y - 0.55f) - 0.035f);
        V cq = q - V(0, 1.06f, 0);
        float collar = len(V(std::sqrt(cq.x * cq.x + cq.z * cq.z) - 0.2f, cq.y, 0)) - 0.055f;
        float neck = std::max(std::sqrt(q.x * q.x + q.z * q.z) - 0.13f, std::fabs(q.y - 1.1f) - 0.08f);
        float dark = std::min(belt, neck), orange = collar;
        // straps
        for (int s = -1; s <= 1; s += 2) {
            float st = smin(sdCapsule(q, V(0.27f * s, 1.05f, -0.05f), V(0.29f * s, 0.9f, 0.27f), 0.03f),
                            sdCapsule(q, V(0.29f * s, 0.9f, 0.27f), V(0.3f * s, 0.6f, 0.27f), 0.03f), 0.03f);
            dark = std::min(dark, st);
        }
        // backpack with the episode light
        float pack = sdRoundBox(q - V(0, 0.8f, -0.34f), V(0.28f, 0.24f, 0.1f), 0.07f);
        white = std::min(white, pack);
        float lamp = len(q - V(0, 0.8f, -0.45f)) - 0.05f;
        // heart core
        V hq = q - V(0, 0.72f, 0.3f);
        float h2 = sdHeart2(hq.x / 0.15f, (hq.y + 0.0f) / 0.15f) * 0.15f;
        float heartIn = std::max(h2 + 0.012f, std::fabs(hq.z - 0.02f) - 0.025f) - 0.006f;
        float heartFr = std::max(h2 - 0.03f, std::fabs(hq.z) - 0.025f) - 0.008f;
        orange = std::min(orange, heartFr);
        // arms
        float dk1, o1, dk2, o2;
        float up01 = sstep(0.3f, 1.9f, armA);
        float armR = arm(q, 1, armA, 0.15f + up01 * (0.2f + 0.45f * wave), dk1, o1);
        float armL2 = arm(q, -1, armL, 0.15f + 0.2f * sstep(0.3f, 2.f, armL), dk2, o2);
        white = std::min(white, std::min(armR, armL2));
        dark = std::min(dark, std::min(dk1, dk2));
        orange = std::min(orange, std::min(o1, o2));
        // legs and boots
        for (int s = -1; s <= 1; s += 2) {
            V Hp(0.17f * s, 0.42f, 0), K(0.18f * s, 0.25f, 0.03f), A(0.18f * s, 0.12f, 0);
            white = std::min(white, smin(sdCapsule(q, Hp, K, 0.1f), sdCapsule(q, K, A, 0.1f), 0.04f));
            white = std::min(white, sdRoundBox(q - V(0.18f * s, 0.09f, 0.04f), V(0.13f, 0.07f, 0.17f), 0.065f));
            orange = std::min(orange, sdRoundBox(q - V(0.18f * s, 0.025f, 0.04f), V(0.135f, 0.028f, 0.177f), 0.025f));
            orange = std::min(orange, sdEllipsoid(q - K - V(0, 0, 0.08f), V(0.075f, 0.07f, 0.05f)));
        }
        d = white; m = M_WHITE;
        if (orange < d) { d = orange; m = M_ORANGE; }
        if (dark < d) { d = dark; m = M_DARK; }
        if (heartIn < d) { d = heartIn; m = M_HEART; }
        if (lamp < d) { d = lamp; m = M_HEART; }
        d *= std::min(1.f, squash);
        if (d < best) { best = d; if (hit) { hit->mat = m; hit->local = q; hit->ridge = r2; } }
        float hd = head(headLocal(q), hit, best / std::min(1.f, squash)) * std::min(1.f, squash);
        if (hd < best) best = hd;
        return best;
    }

    // glowing face on the black screen (head-local point)
    V face(V h, float &em) const {
        float u = h.x, v = h.y + 0.02f;
        V green(0.35f, 1.0f, 0.5f), col;
        em = 0;
        auto blob = [](float dist, float w) { return clamp01(0.5f - dist / w); };
        for (int s = -1; s <= 1; s += 2) {
            float ex = u - 0.19f * s, ey = v - 0.04f;
            float rx = 0.085f * eye, ry = 0.1f * eye * blink;
            float dE = (std::sqrt((ex / rx) * (ex / rx) + (ey / std::max(ry, 0.004f)) * (ey / std::max(ry, 0.004f))) - 1) * std::min(rx, std::max(ry, 0.01f));
            // happy ^ eyes: arc
            float ar = std::fabs(len(V(ex, ey + 0.05f, 0)) - 0.08f) - 0.018f;
            if (ey + 0.05f < 0.02f) ar = 1;
            float dd = mixf(dE, ar, happy);
            em = std::max(em, blob(dd, 0.008f));
            float blush = clamp01(1 - ((u - 0.31f * s) / 0.065f) * ((u - 0.31f * s) / 0.065f) - ((v + 0.09f) / 0.035f) * ((v + 0.09f) / 0.035f));
            col += V(1.0f, 0.35f, 0.3f) * (blush * 0.35f);
        }
        // mouth: smile arc or surprised O
        float my = v + 0.1f;
        float smile = std::fabs(len(V(u, my - 0.06f, 0)) - 0.065f) - 0.011f;
        if (my - 0.06f > -0.03f) smile = 1;
        float oh = std::fabs(std::sqrt(u * u + (my / 1.25f) * (my / 1.25f)) - 0.035f) - 0.011f;
        em = std::max(em, blob(mixf(smile, oh, wow), 0.008f));
        float led = 0.8f + 0.2f * std::cos(u * 260.f) * std::cos(v * 260.f);   // LED dot grid
        col += green * (em * led * 1.8f);
        return col;
    }
};

// ---------------------------------------------------------------- render ----
const V KEY = norm(V(-0.5f, 0.85f, 0.6f));
const V KEYC(1.0f, 0.93f, 0.82f);
static V skyC(V rd) { return mix(V(1.0f, 0.7f, 0.75f), V(0.55f, 0.5f, 1.0f), clamp01(rd.y + 0.5f)); }

static float shadow(const Robot &r, V o, V d) {
    float res = 1, t = 0.01f;
    for (int i = 0; i < 48 && t < 5; ++i) { float h = r.map(o + d * t); res = std::min(res, 10 * h / t); if (res < 0.002f) return 0; t += std::max(0.01f, std::min(h, 0.3f)); }
    return clamp01(res);
}
static float occl(const Robot &r, V p, V n) {
    float o = 0, s = 1;
    for (int i = 1; i <= 5; ++i) { float h = 0.02f + 0.06f * i; o += (h - r.map(p + n * h)) * s; s *= 0.7f; }
    return clamp01(1 - 2 * o);
}
static V normalAt(const Robot &r, V p) {
    const float e = 0.001f; V a(1, -1, -1), b(-1, -1, 1), c(-1, 1, -1), d(1, 1, 1);
    return norm(a * r.map(p + a * e) + b * r.map(p + b * e) + c * r.map(p + c * e) + d * r.map(p + d * e));
}

struct Px { V col; float em; int mat; float depth; };

static Px shadePx(const Robot &r, V ro, V rd) {
    float t = 0.5f;
    for (int i = 0; i < 260; ++i) {
        V p = ro + rd * t; float d = r.map(p);
        if (d < 0.0003f * t) {
            Hit h; r.map(p, &h);
            V n = normalAt(r, p);
            float sh = shadow(r, p + n * 0.004f, KEY), ao = occl(r, p, n);
            float ndl = dot(n, KEY), wrap = clamp01((ndl + 0.3f) / 1.3f);
            V hv = norm(KEY - rd);
            float fres = std::pow(1 - clamp01(dot(n, -rd)), 5.f);
            V amb = V(0.24f, 0.29f, 0.36f) * (0.6f + 0.4f * n.y) + V(0.3f, 0.22f, 0.12f) * (0.5f - 0.5f * n.y);
            V alb; float spec = 0.12f, pw = 30; float em = 0;
            V col;
            switch (h.mat) {
            case M_WHITE: alb = V(0.9f, 0.91f, 0.95f); spec = 0.55f; pw = 70; break;
            case M_ORANGE: alb = V(1.0f, 0.36f, 0.04f); spec = 0.55f; pw = 70; break;
            case M_DARK: alb = V(0.1f, 0.1f, 0.13f); spec = 0.5f; pw = 60; break;
            case M_GREY: alb = V(0.52f, 0.56f, 0.62f); spec = 0.3f; pw = 60; break;
            case M_FLOOR: { float rr = len(V(p.x, 0, p.z - 0.2f)); alb = ((int)std::floor(rr * 2.2f) % 2) ? V(1.0f, 0.78f, 0.22f) : V(1.0f, 0.62f, 0.2f); spec = 0.25f; pw = 40; break; }
            case M_WALL: alb = mix(V(1.0f, 0.5f, 0.7f), V(0.45f, 0.3f, 0.95f), clamp01((p.y - 0.3f) / 3.f)); spec = 0.05f; break;
            case M_STAR: alb = h.col; spec = 0.8f; pw = 90; break;
            case M_HEART: alb = V(0, 0, 0); break;
            case M_SCREEN: alb = V(0.012f, 0.015f, 0.025f); spec = 1.2f; pw = 400; break;
            }
            col = alb * (KEYC * (wrap * sh) + amb * ao) + V(0.1f, 0.05f, 0.02f) * alb * (1 - clamp01(ndl)) * ao;
            col += V(1, 0.97f, 0.92f) * (std::pow(clamp01(dot(n, hv)), pw) * spec * (0.3f + 0.7f * fres + 0.5f) * sh);
            if (h.mat != M_SCREEN && h.mat != M_FLOOR && h.mat != M_WALL) {
                V rr = rd - n * (2 * dot(rd, n));
                col += skyC(rr) * (spec * 0.25f * (0.2f + 0.8f * fres)) * ao;
                col += V(0.6f, 0.75f, 1.0f) * (0.5f * std::pow(1 - clamp01(dot(n, -rd)), 3.f) * clamp01(dot(n, norm(V(0.8f, 0.4f, -0.5f))) + 0.3f)) * ao;
            }
            if (h.mat == M_SCREEN) {
                V rr = rd - n * (2 * dot(rd, n));
                col += skyC(rr) * (0.05f + 0.6f * fres) * ao;
                V fc = r.face(h.local, em);
                col += fc;
            }
            if (h.mat == M_HEART) { col += r.heartCol * (0.85f * r.heart); em = 0.8f * r.heart; }
            float fog = 1 - std::exp(-std::max(0.f, t - 7) * 0.05f);
            col = mix(col, skyC(rd), fog);
            return {col, em, h.mat, t};
        }
        t += d * (d < 0.05f ? 0.6f : 0.95f);
        if (t > 30) break;
    }
    return {skyC(rd), 0, M_SKY, 1e3f};
}

static V tm(V c) {
    auto f = [](float x) { float y = (x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f); return std::pow(clamp01(y), 1 / 2.2f); };
    return {f(c.x), f(c.y), f(c.z)};
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: robot W H from to outdir [r g b]\n"); return 1; }
    int W = atoi(argv[1]), H = atoi(argv[2]), from = atoi(argv[3]), to = atoi(argv[4]);
    std::string out = argv[5];
    V heartCol = argc >= 9 ? V(atof(argv[6]), atof(argv[7]), atof(argv[8])) : V(0.3f, 1.0f, 0.45f);
    std::filesystem::create_directories(out);
    V ro(0.35f, 1.2f, 4.6f), ta(0.05f, 1.1f, 0);
    V fw = norm(ta - ro), rt = norm(cross(fw, V(0, 1, 0))), up = cross(rt, fw);
    float th = 0.36f;
    int nth = std::max(1u, std::thread::hardware_concurrency());
    int last = -1;
    for (int fr = from; fr <= to; ++fr) {
        int sf = stepped(fr);
        char name[512]; snprintf(name, sizeof name, "%s/f%04d.ppm", out.c_str(), fr);
        if (sf == last) {
            char src[512]; snprintf(src, sizeof src, "%s/f%04d.ppm", out.c_str(), sf);
            std::filesystem::copy_file(src, name, std::filesystem::copy_options::overwrite_existing);
            continue;
        }
        Robot rb; rb.heartCol = heartCol; rb.pose((float)sf);
        std::vector<Px> px(W * H);
        std::atomic<int> row{0};
        auto ray = [&](float x, float y) { return norm(fw + rt * (((2 * x - W) / H) * th) + up * (((H - 2 * y) / H) * th)); };
        auto p1 = [&]() { for (int y; (y = row++) < H;) for (int x = 0; x < W; ++x) px[y * W + x] = shadePx(rb, ro, ray(x + 0.5f, y + 0.5f)); };
        std::vector<std::thread> ts; for (int i = 0; i < nth; ++i) ts.emplace_back(p1); for (auto &t : ts) t.join();
        std::vector<V> col(W * H); std::vector<float> em(W * H);
        row = 0;
        auto p2 = [&]() {
            for (int y; (y = row++) < H;) for (int x = 0; x < W; ++x) {
                const Px &s = px[y * W + x];
                bool edge = s.mat == M_SCREEN;
                for (int k = 0; k < 4 && !edge; ++k) {
                    int nx = x + (k == 0) - (k == 1), ny = y + (k == 2) - (k == 3);
                    if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                    const Px &o = px[ny * W + nx];
                    if (o.mat != s.mat || std::fabs(o.depth - s.depth) > 0.04f * s.depth) edge = true;
                }
                V acc = s.col; float ea = s.em; int n = 1;
                if (edge) for (int j = 0; j < 9; ++j) { if (j == 4) continue; Px q = shadePx(rb, ro, ray(x + ((j % 3) + 0.5f) / 3, y + ((j / 3) + 0.5f) / 3)); acc += q.col; ea += q.em; ++n; }
                col[y * W + x] = acc / float(n); em[y * W + x] = ea / n;
            }
        };
        ts.clear(); for (int i = 0; i < nth; ++i) ts.emplace_back(p2); for (auto &t : ts) t.join();
        // bloom from the screen and heart glow (separable blur of emission)
        int R = std::max(2, H / 60);
        std::vector<V> gl(W * H), tmp(W * H);
        for (int i = 0; i < W * H; ++i) gl[i] = col[i] * em[i];
        for (int pass = 0; pass < 2; ++pass) {
            for (int y = 0; y < H; ++y) for (int x = 0; x < W; ++x) {
                V a; float w = 0;
                for (int k = -R; k <= R; ++k) { int xx = pass ? x : std::min(W - 1, std::max(0, x + k)), yy = pass ? std::min(H - 1, std::max(0, y + k)) : y; float g = std::exp(-2.f * k * k / (R * R)); a += gl[yy * W + xx] * g; w += g; }
                tmp[y * W + x] = a / w;
            }
            gl.swap(tmp);
        }
        FILE *fp = fopen(name, "wb");
        fprintf(fp, "P6\n%d %d\n255\n", W, H);
        for (int y = 0; y < H; ++y) for (int x = 0; x < W; ++x) {
            float vx = (x - W * 0.5f) / W, vy = (y - H * 0.5f) / H;
            V c = tm((col[y * W + x] + gl[y * W + x] * 1.6f) * (1 - 0.5f * (vx * vx + vy * vy)));
            unsigned char b[3] = {(unsigned char)(c.x * 255), (unsigned char)(c.y * 255), (unsigned char)(c.z * 255)};
            fwrite(b, 1, 3, fp);
        }
        fclose(fp);
        last = sf;
        fprintf(stderr, "frame %d done\n", fr);
    }
}
