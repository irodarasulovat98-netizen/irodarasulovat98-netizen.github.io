// Thumbprint-clay marsh toad: builds the pose for each frame (sneeze.hpp),
// raymarches the stage (stage.hpp) and writes PPM frames.
// usage: studio W H from to outdir [--ids]
#include <cstdio>
#include <cstring>
#include <string>
#include <thread>
#include <atomic>
#include <filesystem>
#include "stage.hpp"

// ---------------------------------------------------------------- pose ------
static V bez(V a, V b, V c, float t) { return a * ((1 - t) * (1 - t)) + b * (2 * (1 - t) * t) + c * (t * t); }

static V catmull(V p0, V p1, V p2, V p3, float t) {
    float t2 = t * t, t3 = t2 * t;
    return (p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3) * 0.5f;
}

static void flowerAt(float f, V &flower, V &ctrl) {
    float sway = 0.012f * std::sin(f * 0.11f) + 0.006f * std::sin(f * 0.27f + 1.f);
    float kick = 0;
    if (f > 78) { float u = f - 78; kick = 0.14f * std::exp(-u / 11.f) * std::sin(u / 3.2f); }
    flower = V(1.5f + sway + kick, 0.8f + 0.02f * kick, 0.06f + 0.3f * kick * 0.2f);
    ctrl = V(2.42f + 0.3f * kick, 1.32f, -0.08f);
}

static void setPose(Stage &st, float f) {
    Pose &P = st.pose;
    P.frame = f;
    P.pitch = kPitch(f); P.jaw = kJaw(f); P.inflate = kInflate(f);
    P.lidUp = kLidUp(f); P.lidLo = kLidLo(f); P.twitch = kTwitch(f); P.brace = kBrace(f);
    P.thrust = V(kThrustX(f), kThrustY(f), 0);
    st.inflate = P.inflate + (f > 100 ? 0.04f * std::sin((f - 100) * 0.16f) : 0.f);
    flowerAt(f, P.flower, P.stemCtrl);
}

// surface point on top of the nose in the settled (rest) pose
static V nosePoint(Stage st, V &normal) {
    setPose(st, (float)HERO_LAND);
    st.pose.pitch = 0; st.pose.thrust = V(); st.pose.jaw = 0;
    V a(0.5f, 0.8f, 0.03f), b(0.5f, 0.f, 0.03f);
    float r;
    for (int i = 0; i < 40; ++i) { V m = (a + b) * 0.5f; if (st.headShape(m, r, true) > 0) a = m; else b = m; }
    float e = 0.002f;
    V g(st.headShape(a + V(e, 0, 0), r, true) - st.headShape(a - V(e, 0, 0), r, true),
        st.headShape(a + V(0, e, 0), r, true) - st.headShape(a - V(0, e, 0), r, true),
        st.headShape(a + V(0, 0, e), r, true) - st.headShape(a - V(0, 0, e), r, true));
    normal = norm(rotZ(g, 0));
    return st.headWorld(a);
}

static void buildScene(Stage &st, int frame) {
    float f = (float)steppedFrame(frame);
    setPose(st, f);
    Pose &P = st.pose;
    for (int i = 0; i <= 12; ++i) st.stem[i] = bez(FLOWER_BASE, P.stemCtrl, P.flower, i / 12.f);

    // seeds
    const int N = 90;
    V stemDir = norm(st.stem[11] - P.flower);
    V heroPref = norm(V(0.5f, 0.85f, 0.3f));
    std::vector<V> dirs;
    for (int i = 0; i < N; ++i) {
        float y = 1 - 2 * (i + 0.5f) / N, r = std::sqrt(1 - y * y), ph = i * 2.39996f;
        V d(r * std::cos(ph), y, r * std::sin(ph));
        if (dot(d, stemDir) > 0.6f) continue;
        dirs.push_back(d);
    }
    int hero = 0; float bestH = -2;
    for (size_t i = 0; i < dirs.size(); ++i) if (dot(dirs[i], heroPref) > bestH) { bestH = dot(dirs[i], heroPref); hero = (int)i; }

    V nN; V nose = nosePoint(st, nN);
    st.seeds.clear();
    V blast = norm(V(1.f, 0.08f, 0.25f));
    for (size_t i = 0; i < dirs.size(); ++i) {
        V d = dirs[i];
        float h1 = hash1(i * 31 + 7), h2 = hash1(i * 17 + 3), h3 = hash1(i * 43 + 11);
        bool stays = d.x > 0.55f && h1 < 0.22f && (int)i != hero;
        float rel = (int)i == hero ? (float)HERO_RELEASE : 78.f + (d.x + 1) * 1.6f + h2 * 2.f;
        SeedGeo g;
        float spin0 = h3 * 6.28f;
        float flutter = 0;
        if (f >= 70 && f < rel) flutter = 0.08f * sstep(70, 77, f) * std::sin(f * 2.1f + i);
        if (stays || f < rel) {
            V fl, ct; flowerAt(f, fl, ct);
            g.p = fl + d * 0.036f;
            g.f = frameFrom(d, spin0);
        } else if ((int)i == hero) {
            V fl0, ct0; flowerAt(rel, fl0, ct0);
            V k[6] = {fl0 + d * 0.036f, fl0 + d * 0.036f, V(2.25f, 1.72f, 0.42f), V(2.02f, 1.95f, 0.5f), V(1.5f, 1.6f, 0.3f), nose};
            float fr[6] = {rel - 1, rel, 96, 108, 124, (float)HERO_LAND};
            V pos = nose;
            if (f < HERO_LAND) {
                int s = 1; while (s < 4 && f > fr[s + 1]) ++s;
                float u = (f - fr[s]) / (fr[s + 1] - fr[s]);
                if (s == 4) u = 1 - (1 - u) * (1 - u);   // ease onto the nose
                V p3 = s + 2 < 6 ? k[s + 2] : k[5] + (k[5] - k[4]) * 0.1f;
                pos = catmull(k[s - 1], k[s], k[s + 1], p3, u);
            }
            float u = clamp01((f - rel) / (HERO_LAND - rel));
            float spin = spin0 + 16.f * (1 - (1 - u) * (1 - u));
            V up = norm(V(0.1f, 1.f, 0.2f));
            V landAxis = norm(nN * 0.55f + V(0, 1, 0) * 0.45f + V(0, 0, 0.12f));
            float tau = (f - rel) / FPS;
            V ax = norm(mix(d, up, 1 - std::exp(-2.5f * tau)) + V(0.2f * std::sin(tau * 2.1f), 0, 0.2f * std::cos(tau * 1.7f)) * (1 - u));
            ax = norm(mix(ax, landAxis, sstep(124, (float)HERO_LAND, f)));
            g.p = pos;
            g.f = frameFrom(ax, spin);
            if (f >= HERO_LAND) flutter = 0.02f * std::sin(f * 0.5f) * std::exp(-(f - HERO_LAND) / 20.f);
            else flutter = 0.04f * std::sin(f * 1.3f);
        } else {
            float tau = (f - rel) / FPS;
            V fl0, ct0; flowerAt(rel, fl0, ct0);
            V jit(h1 - 0.5f, h2 - 0.5f, h3 - 0.5f);
            V v0 = norm(blast + d * 0.45f + V(0, 0.55f, 0) + jit * 0.6f) * (2.4f + 2.0f * h2);
            float k = 2.0f;
            V pos = fl0 + d * 0.036f + v0 * ((1 - std::exp(-k * tau)) / k) + V(0.2f, 0.12f, 0.05f) * tau
                  + V(0.06f * std::sin(1.7f * tau + h1 * 6), 0.05f * std::sin(1.3f * tau + h3 * 6), 0.04f * std::sin(1.1f * tau)) * std::min(tau, 1.f);
            V ax = norm(mix(d, V(0, 1, 0), 1 - std::exp(-2.5f * tau)) + V(0.25f * std::sin(2 * tau + h1 * 6), 0, 0.25f * std::cos(2.3f * tau + h2 * 6)));
            g.p = pos;
            g.f = frameFrom(ax, spin0 + (3 + 4 * h3) * tau);
            flutter = 0.05f * std::sin(f * 0.9f + i);
            if (pos.x > 7 || pos.y > 5) continue;
        }
        if (getenv("DBG") && (int)i == hero) fprintf(stderr, "hero %.3f %.3f %.3f nose %.3f %.3f %.3f\n", g.p.x, g.p.y, g.p.z, nose.x, nose.y, nose.z);
        g.flutter = flutter;
        g.bc = g.p + g.f.a * 0.15f;
        if ((int)i == hero) P.hero = (int)st.seeds.size();
        st.seeds.push_back(g);
    }
    // gaze: flower before the sneeze, then the hero seed, finally the nose
    V target = P.flower;
    if (f > 88 && P.hero < (int)st.seeds.size()) target = st.seeds[P.hero].p + st.seeds[P.hero].f.a * 0.12f;
    for (int s = -1; s <= 1; s += 2) {
        V ew = st.headWorld(eyeCentre(s));
        st.gaze[(s + 1) / 2] = norm(rotZ(target - ew, -P.pitch));
    }
}

// ----------------------------------------------------------- lighting -------
const V KEY_L = norm(V(-0.45f, 0.82f, 0.55f));
const V KEY_C(1.05f, 0.93f, 0.74f);
const V RIM_L = norm(V(0.7f, 0.45f, -0.6f));

static V sky(V rd) {
    float t = clamp01(rd.y * 1.6f + 0.15f);
    V c = mix(V(0.9f, 0.76f, 0.56f), V(0.42f, 0.58f, 0.78f), t);
    if (rd.y < 0) c = mix(c, V(0.32f, 0.3f, 0.2f), clamp01(-rd.y * 4));
    return c;
}

static float softShadow(const Stage &st, V ro, V rd) {
    float res = 1, t = 0.01f;
    for (int i = 0; i < 56 && t < 6; ++i) {
        float h = st.map(ro + rd * t);
        res = std::min(res, 12.f * h / t);
        if (res < 0.002f) return 0;
        t += std::max(0.008f, std::min(h, 0.25f));
    }
    return clamp01(res);
}

static float ao(const Stage &st, V p, V n) {
    float occ = 0, sc = 1;
    for (int i = 1; i <= 5; ++i) {
        float h = 0.015f + 0.05f * i;
        occ += (h - st.map(p + n * h)) * sc;
        sc *= 0.7f;
    }
    return clamp01(1 - 2.2f * occ);
}

static V calcNormal(const Stage &st, V p) {
    const float e = 0.0011f;
    V a(1, -1, -1), b(-1, -1, 1), c(-1, 1, -1), d(1, 1, 1);
    return norm(a * st.map(p + a * e) + b * st.map(p + b * e) + c * st.map(p + c * e) + d * st.map(p + d * e));
}

struct Sample { V col; float depth; int mat; };

static V material(const Stage &st, V p, V rd, float t, const Hit &h) {
    V n = calcNormal(st, p);
    if (h.mat == M_SEED || h.mat == M_ACHENE) if (dot(n, rd) > 0) n = -n;   // thin ribs: two-sided
    float sh = (h.mat == M_REED || h.mat == M_CATTAIL) ? 1.f : softShadow(st, p + n * 0.004f, KEY_L);
    float oc = (h.mat == M_REED || h.mat == M_CATTAIL) ? 1.f : ao(st, p, n);
    float ndl = dot(n, KEY_L);
    V amb = V(0.26f, 0.32f, 0.42f) * (0.55f + 0.45f * n.y) + V(0.2f, 0.16f, 0.09f) * (0.5f - 0.5f * n.y);
    V hv = norm(KEY_L - rd);
    float fres = std::pow(1 - clamp01(dot(n, -rd)), 5.f);
    V col;
    switch (h.mat) {
    case M_SKIN: case M_MOUTH: {
        // ---- CLAY branch: same print field as pressed() -------------------
        V alb;
        if (h.mat == M_MOUTH) alb = V(0.72f, 0.3f, 0.3f) * (0.55f + 0.45f * oc);
        else {
            V q = h.local;
            alb = V(0.34f, 0.36f, 0.12f);
            alb = mix(alb, V(0.66f, 0.56f, 0.3f), clamp01(h.under));
            float spots = sstep(0.25f, 0.45f, vnoise(q * 5.3f + V(3, 1, 7)));
            alb = mix(alb, V(0.16f, 0.13f, 0.05f), spots * (1 - clamp01(h.under)) * 0.8f);
            alb = alb * (0.93f + 0.07f * vnoise(q * 31.f));
        }
        float cav = 0.9f + 0.1f * clamp01(0.5f + 0.5f * h.ridge);   // ridge valleys hold shadow
        alb = alb * cav;
        float wrap = clamp01((ndl + 0.3f) / 1.3f);
        float spec = std::pow(clamp01(dot(n, hv)), 28.f) * (0.1f + 0.35f * fres) * sh;
        col = alb * (KEY_C * (wrap * sh) + amb * oc) + V(0.14f, 0.05f, 0.02f) * alb * (1 - clamp01(ndl)) * oc
            + V(1, 0.95f, 0.85f) * spec + V(0.5f, 0.55f, 0.45f) * (0.35f * clamp01(dot(n, RIM_L)) * fres * 3) * oc;
        break;
    }
    case M_EYE: {
        int e = (h.eye + 1) / 2;
        V q = norm(h.local), g = st.gaze[e];
        V hx = norm(cross(g, V(0, 1, 0))), vy = cross(hx, g);
        float c = dot(q, g);
        float a = dot(q, hx), b = dot(q, vy);
        V base(0.08f, 0.06f, 0.04f);
        if (c > std::cos(1.35f)) {
            float ang = std::atan2(b, a);
            float rr = std::acos(std::min(1.f, c)) / 1.35f;
            base = mix(V(0.92f, 0.62f, 0.16f), V(0.55f, 0.3f, 0.06f), rr) * (0.8f + 0.2f * std::sin(ang * 23.f));
            base = mix(base, V(0.2f, 0.11f, 0.03f), sstep(0.85f, 1.f, rr));
            if ((a / 0.4f) * (a / 0.4f) + (b / 0.19f) * (b / 0.19f) < 1) base = V(0.02f, 0.02f, 0.025f);
        }
        float dif = clamp01(ndl) * sh;
        V r = rd - n * (2 * dot(rd, n));
        float F = 0.04f + 0.96f * fres;
        float cat = std::pow(clamp01(dot(n, hv)), 900.f) * 9.f * sh;
        col = base * (KEY_C * dif * 0.7f + amb * oc * 0.6f) + sky(r) * (F * 0.9f) * oc + V(1, 0.97f, 0.9f) * cat;
        break;
    }
    case M_SEED: case M_ACHENE: {
        V alb = h.mat == M_ACHENE ? V(0.5f, 0.36f, 0.2f) : V(0.96f, 0.95f, 0.9f);
        float wrap = clamp01((ndl + 0.6f) / 1.6f);
        float back = std::pow(clamp01(dot(rd, KEY_L) * -1.f + 0.2f), 2.f) * 0.2f;
        col = alb * (KEY_C * (wrap * (0.35f + 0.65f * sh)) + amb * (0.5f + 0.5f * oc) + V(back, back, back));
        break;
    }
    case M_STEM: case M_RECEPT: {
        V alb = h.mat == M_STEM ? V(0.33f, 0.47f, 0.18f) : V(0.58f, 0.52f, 0.3f);
        float wrap = clamp01((ndl + 0.3f) / 1.3f);
        col = alb * (KEY_C * (wrap * sh) + amb * oc) + V(1, 1, 0.9f) * std::pow(clamp01(dot(n, hv)), 24.f) * 0.08f * sh;
        break;
    }
    case M_GROUND: {
        float m = sstep(-0.2f, 0.3f, vnoise(p * 1.3f) + 0.4f * vnoise(p * 4.f));
        V alb = mix(V(0.3f, 0.22f, 0.12f), V(0.2f, 0.32f, 0.1f), m) * (0.9f + 0.1f * vnoise(p * 23.f));
        alb = alb * (0.92f + 0.08f * clamp01(0.5f + 0.5f * h.ridge));
        float wrap = clamp01((ndl + 0.2f) / 1.2f);
        col = alb * (KEY_C * (wrap * sh) + amb * oc);
        break;
    }
    case M_REED: case M_CATTAIL: {
        V alb = h.mat == M_REED ? V(0.3f, 0.4f, 0.18f) : V(0.4f, 0.26f, 0.14f);
        col = alb * (KEY_C * clamp01((ndl + 0.4f) / 1.4f) * 0.8f + amb);
        break;
    }
    default: col = sky(rd);
    }
    float fog = 1 - std::exp(-std::max(0.f, t - 7.f) * 0.045f);
    return mix(col, sky(V(rd.x, 0.05f, rd.z)) * 0.8f, fog);
}

struct Cam { V ro, fw, rt, up; float th; };

static Sample trace(const Stage &st, const Cam &c, float sx, float sy) {
    V rd = norm(c.fw + c.rt * (sx * c.th) + c.up * (sy * c.th));
    g_ro = c.ro;
    float t = 0.5f;
    for (int i = 0; i < 300; ++i) {
        V p = c.ro + rd * t;
        float d = st.map(p);
        if (d < 0.00035f * t) {
            Hit h; st.map(p, &h);
            return {material(st, p, rd, t, h), t, h.mat};
        }
        t += d * (d < 0.06f ? 0.55f : 0.95f);
        if (t > 40) break;
    }
    return {sky(rd), 1e3f, M_SKY};
}

static V tonemap(V c) {
    auto f = [](float x) { x *= 0.9f; float y = (x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f); return std::pow(clamp01(y), 1 / 2.2f); };
    return {f(c.x), f(c.y), f(c.z)};
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: studio W H from to outdir [--ids]\n"); return 1; }
    int W = atoi(argv[1]), H = atoi(argv[2]), from = atoi(argv[3]), to = atoi(argv[4]);
    std::string out = argv[5];
    bool ids = argc > 6 && !strcmp(argv[6], "--ids");
    std::filesystem::create_directories(out);
    Cam cam;
    cam.ro = V(1.15f, 1.08f, 4.9f);
    V target(1.05f, 0.9f, 0.f);
    cam.fw = norm(target - cam.ro); cam.rt = norm(cross(cam.fw, V(0, 1, 0))); cam.up = cross(cam.rt, cam.fw);
    cam.th = 0.29f;
    float pixAng = 2 * cam.th / H;
    int nth = std::max(1u, std::thread::hardware_concurrency());
    int lastRendered = -1;
    for (int frame = from; frame <= to; ++frame) {
        int sf = steppedFrame(frame);
        char name[512];
        snprintf(name, sizeof name, "%s/f%04d.ppm", out.c_str(), frame);
        if (sf == lastRendered || (sf != frame && std::filesystem::exists(std::string(out) + "/f" + std::to_string(10000 + sf).substr(1) + ".ppm"))) {
            char src[512]; snprintf(src, sizeof src, "%s/f%04d.ppm", out.c_str(), sf);
            std::filesystem::copy_file(src, name, std::filesystem::copy_options::overwrite_existing);
            continue;
        }
        Stage st;
        buildScene(st, frame);
        std::vector<Sample> px(W * H);
        std::atomic<int> row{0};
        auto pass1 = [&]() {
            g_pix = pixAng;
            for (int y; (y = row++) < H;)
                for (int x = 0; x < W; ++x)
                    px[y * W + x] = trace(st, cam, (2 * (x + 0.5f) - W) / H, (H - 2 * (y + 0.5f)) / H);
        };
        std::vector<std::thread> th;
        for (int i = 0; i < nth; ++i) th.emplace_back(pass1);
        for (auto &t : th) t.join();
        // pass 2: supersample edges, fine ribs and the glass eyes
        std::vector<V> col(W * H);
        row = 0;
        auto pass2 = [&]() {
            g_pix = pixAng;
            for (int y; (y = row++) < H;)
                for (int x = 0; x < W; ++x) {
                    const Sample &s = px[y * W + x];
                    bool edge = s.mat == M_SEED || s.mat == M_ACHENE || s.mat == M_EYE;
                    for (int k = 0; k < 4 && !edge; ++k) {
                        int nx = x + (k == 0) - (k == 1), ny = y + (k == 2) - (k == 3);
                        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                        const Sample &o = px[ny * W + nx];
                        if (o.mat != s.mat || std::fabs(o.depth - s.depth) > 0.05f * s.depth || o.mat == M_SEED) edge = true;
                    }
                    V acc = s.col;
                    int n = 1;
                    if (edge && s.mat != M_SKY && !(s.mat == M_REED || s.mat == M_CATTAIL)) {
                        for (int j = 0; j < 9; ++j) {
                            if (j == 4) continue;
                            float ox = ((j % 3) + 0.5f) / 3.f + (hash1(j + x * 7 + y * 131) - 0.5f) / 3.f;
                            float oy = ((j / 3) + 0.5f) / 3.f + (hash1(j * 3 + x * 11 + y * 17) - 0.5f) / 3.f;
                            acc += trace(st, cam, (2 * (x + ox) - W) / H, (H - 2 * (y + oy)) / H).col;
                            ++n;
                        }
                    }
                    col[y * W + x] = acc / float(n);
                }
        };
        th.clear();
        for (int i = 0; i < nth; ++i) th.emplace_back(pass2);
        for (auto &t : th) t.join();
        // soften the vertical reeds behind the toad (depth-aware, background only)
        std::vector<V> fin = col;
        for (int y = 0; y < H; ++y)
            for (int x = 0; x < W; ++x) {
                const Sample &s = px[y * W + x];
                if (s.depth < 7.2f) continue;
                float rad = std::min(1.f, (std::min(s.depth, 12.f) - 7.2f) / 2.5f) * H * 0.009f + 1.f;
                V acc; float wsum = 0;
                for (int k = 0; k < 28; ++k) {
                    float a = k * 2.39996f, r = rad * std::sqrt((k + 0.5f) / 28.f);
                    int sx = x + int(std::cos(a) * r), sy = y + int(std::sin(a) * r);
                    if (sx < 0 || sy < 0 || sx >= W || sy >= H || px[sy * W + sx].depth < 7.2f) continue;
                    acc += col[sy * W + sx]; wsum += 1;
                }
                if (wsum > 0) fin[y * W + x] = acc / wsum;
            }
        FILE *fp = fopen(name, "wb");
        fprintf(fp, "P6\n%d %d\n255\n", W, H);
        for (int y = 0; y < H; ++y)
            for (int x = 0; x < W; ++x) {
                float vx = (x - W * 0.5f) / W, vy = (y - H * 0.5f) / H;
                float vig = 1 - 0.35f * (vx * vx + vy * vy) * 2;
                V c = tonemap(fin[y * W + x] * vig);
                unsigned char b[3];
                if (ids) { int m = px[y * W + x].mat; b[0] = (m * 53) % 256; b[1] = (m * 97) % 256; b[2] = (m * 151) % 256; }
                else { b[0] = (unsigned char)(c.x * 255); b[1] = (unsigned char)(c.y * 255); b[2] = (unsigned char)(c.z * 255); }
                fwrite(b, 1, 3, fp);
            }
        fclose(fp);
        lastRendered = sf;
        fprintf(stderr, "frame %d (pose %d) done\n", frame, sf);
    }
    return 0;
}
