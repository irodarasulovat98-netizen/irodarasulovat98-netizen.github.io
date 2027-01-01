// Stage: the marsh, the clay toad, the dandelion and its seeds as real SDF
// geometry, plus materials and light. `pressed()` (geometry) and the CLAY
// branch of Stage::material share one print field so silhouettes and the
// fingerprint ridges in the shading always agree.
#pragma once
#include <vector>
#include "math.hpp"
#include "sneeze.hpp"

enum Mat { M_SKY = 0, M_GROUND, M_SKIN, M_MOUTH, M_EYE, M_STEM, M_SEED, M_ACHENE, M_RECEPT, M_REED, M_CATTAIL };

// ---- thumbprints -----------------------------------------------------------
struct Print { V c, t1, t2; float rho, depth, amp, lambda, ecc; };

inline Print makePrint(V dir, V radii, V centre, float rho, float depth, float amp, float lambda, float ecc, float roll) {
    dir = norm(dir);
    V c = dir / len(dir / radii);                 // onto the ellipsoid
    V n = norm(c / (radii * radii));
    Frame f = frameFrom(n, roll);
    return {c + centre, f.u, f.w, rho, depth, amp, lambda, ecc};
}

// displacement along the radius (positive = outward). Noise at 3.3x and 7.4x
// position sits under the print ridges; `ridge` returns the ridge signal for
// the CLAY material.
inline float pressed(V pl, const std::vector<Print> &prints, float &ridge) {
    float d = 0.028f * vnoise(pl * 3.3f) + 0.011f * vnoise(pl * 7.4f + V(17.1f, 3.7f, 9.2f));
    ridge = 0;
    for (const Print &pr : prints) {
        V q = pl - pr.c;
        float r2 = dot(q, q) / (pr.rho * pr.rho);
        if (r2 >= 1) continue;
        float fall = (1 - r2) * (1 - r2);
        float u = dot(q, pr.t1), v = dot(q, pr.t2);
        float rr = std::sqrt(u * u + v * v * pr.ecc) + 0.010f * vnoise(pl * 38.f) + 0.25f * u * v;
        float s = std::sin(rr * 6.2831853f / pr.lambda);
        d += -pr.depth * fall + pr.amp * fall * s;   // thumb dish + ridges
        ridge += fall * s;
    }
    return d;
}

// ---- scene constants (head-local space: x forward, y up, z lateral) ---------
const V NECK(0.15f, 0.85f, 0.f);
const V HEAD0(0.58f, 0.92f, 0.f);
const V HEAD_R(0.6f, 0.37f, 0.57f);
const V JAW_HINGE(-0.24f, -0.03f, 0.f);
const float EYE_R = 0.17f;
inline V eyeCentre(int s) { return {0.1f, 0.29f, 0.29f * s}; }
const V LID_N = norm(V(0.12f, 1.f, 0.f));
const V BODY_C(-0.1f, 0.55f, 0.f);
const V FLOWER_BASE(2.6f, 0.f, -0.18f);
const float PAPPUS_E = 0.42f;   // rib elevation (rad)
const float PAPPUS_L = 0.12f;
const float STALK = 0.2f;
const int RIBS = 12;

inline float ycut(float x) { return -0.07f + 0.15f * (0.6f - x) * (0.6f - x); }
inline float jawRegion(V q) { return std::max(q.y - ycut(q.x), -(q.x - JAW_HINGE.x)); }

struct SeedGeo { V p; Frame f; V bc; float flutter; };
struct Reed { float x, z, h, r, lean; bool cat; };

struct Hit {
    int mat = M_SKY;
    float ridge = 0;
    V local;        // head-local / seed-local point
    int eye = 0;
    float under = 0;  // belly factor
};

thread_local V g_ro;         // ray origin, for the pixel footprint of fine ribs
thread_local float g_pix;    // pixel angle

struct Stage {
    Pose pose;
    std::vector<Print> headPrints, bodyPrints, groundPrints;
    std::vector<SeedGeo> seeds;
    std::vector<Reed> reeds;
    V stem[13];
    V gaze[2];   // head-local gaze per eye
    float inflate;

    Stage() {
        headPrints = {
            makePrint(V(0.3f, 1.f, 0.55f), HEAD_R, V(), 0.2f, 0.010f, 0.0017f, 0.028f, 1.4f, 0.4f),
            makePrint(V(0.9f, 0.6f, -0.1f), HEAD_R, V(), 0.19f, 0.012f, 0.0017f, 0.027f, 1.2f, 1.3f),
            makePrint(V(-0.2f, 0.9f, -0.5f), HEAD_R, V(), 0.21f, 0.010f, 0.0017f, 0.029f, 1.5f, 2.1f),
            makePrint(V(0.6f, 0.2f, 0.9f), HEAD_R, V(), 0.18f, 0.009f, 0.0016f, 0.026f, 1.3f, 0.9f),
            makePrint(V(0.7f, -0.7f, 0.5f), HEAD_R, V(), 0.2f, 0.010f, 0.0016f, 0.028f, 1.4f, 2.6f),
            makePrint(V(0.2f, -0.5f, -0.8f), HEAD_R, V(), 0.2f, 0.010f, 0.0016f, 0.028f, 1.2f, 0.2f),
        };
        V br(0.82f, 0.5f, 0.7f);
        bodyPrints = {
            makePrint(V(-0.3f, 0.9f, 0.5f), br, V(), 0.26f, 0.014f, 0.0019f, 0.032f, 1.4f, 0.7f),
            makePrint(V(0.2f, 0.3f, 1.f), br, V(), 0.24f, 0.012f, 0.0018f, 0.03f, 1.3f, 1.9f),
            makePrint(V(-0.9f, 0.4f, 0.3f), br, V(), 0.25f, 0.012f, 0.0018f, 0.031f, 1.5f, 2.8f),
            makePrint(V(-0.4f, 0.7f, -0.7f), br, V(), 0.25f, 0.012f, 0.0018f, 0.031f, 1.5f, 0.1f),
        };
        auto gp = [](float x, float z, float roll) {
            Frame f = frameFrom(V(0, 1, 0), roll);
            return Print{V(x, 0, z), f.u, f.w, 0.32f, 0.016f, 0.0022f, 0.034f, 1.35f};
        };
        groundPrints = {gp(0.9f, 1.2f, 0.3f), gp(-1.1f, 1.0f, 1.2f), gp(1.9f, 0.9f, 2.2f), gp(2.9f, 1.6f, 0.8f)};
        for (int i = 0; i < 46; ++i) {
            float x = -4.5f + i * 0.28f + 0.2f * hash1(i * 7 + 1);
            float z = -3.0f - 2.8f * hash1(i * 11 + 3);
            reeds.push_back({x, z, 2.2f + 1.9f * hash1(i * 5 + 9), 0.022f + 0.014f * hash1(i * 3 + 2),
                             (hash1(i * 13 + 4) - 0.5f) * 0.5f, hash1(i * 17 + 5) < 0.3f});
        }
    }

    // head-local <-> world for the current pose
    V headLocal(V p) const { return rotZ(p - NECK - pose.thrust, -pose.pitch) + NECK - HEAD0; }
    V headWorld(V pl) const { return rotZ(pl + HEAD0 - NECK, pose.pitch) + NECK + pose.thrust; }

    float headShape(V q, float &ridge, bool detail) const {
        float d = sdEllipsoid(q, HEAD_R);
        for (int s = -1; s <= 1; s += 2)   // brow domes the eyes sit in
            d = smin(d, sdEllipsoid(q - eyeCentre(s) + V(0.01f, 0.06f, -0.02f * s), V(0.2f, 0.14f, 0.17f)), 0.09f);
        d = smax(d, -q.y - 0.29f, 0.08f);  // flatter chin
        ridge = 0;
        if (detail && d < 0.07f) d -= pressed(q, headPrints, ridge);
        return d;
    }

    // --------------------------------------------------------------------
    float toad(V p, Hit *h, float best) const {
        if (len(p - V(0.2f, 0.6f, 0.f)) - 1.75f > best) return 1e9f;
        float a = inflate;
        float ridge = 0;
        // body
        V pb = p - BODY_C - V(0, 0.02f * a, 0);
        float body = sdEllipsoid(pb, V(0.82f * (1 + 0.04f * a), 0.5f * (1 + 0.06f * a), 0.7f * (1 + 0.04f * a)));
        body = smin(body, sdEllipsoid(p - V(0.36f, 0.48f, 0), V(0.36f, 0.28f, 0.42f) * (1 + 0.16f * a)), 0.16f);
        for (int s = -1; s <= 1; s += 2) {
            body = smin(body, sdEllipsoid(p - V(-0.55f, 0.33f, 0.5f * s), V(0.42f, 0.33f, 0.3f)), 0.12f);
            body = smin(body, sdEllipsoid(p - V(-0.14f, 0.06f, 0.74f * s), V(0.3f, 0.07f, 0.16f)), 0.12f);
        }
        float bodyRidge = 0;
        if (body < 0.07f) body -= pressed(p - BODY_C, bodyPrints, bodyRidge);
        // arms: hands planted, elbows solve between shoulder and hand
        for (int s = -1; s <= 1; s += 2) {
            V S(0.3f, 0.5f + 0.02f * a, 0.42f * s), Hd(0.82f, 0.05f, 0.62f * s);
            float br = s > 0 ? pose.brace : 0.f;
            V E = (S + Hd) * 0.5f + V(0.02f - 0.05f * br, 0.05f + 0.03f * br, (0.12f + 0.09f * br) * s);
            float arm = smin(sdCapsule(p, S, E, 0.08f), sdCapsule(p, E, Hd + V(0, 0.02f, 0), 0.062f), 0.04f);
            V ph = p - Hd;
            float hand = sdEllipsoid(ph, V(0.1f, 0.035f, 0.085f));
            for (int k = -1; k <= 1; ++k) {
                V fp = rotY(V(0.1f, -0.012f, 0), -0.55f * k * s);
                hand = smin(hand, sdEllipsoid(ph - fp, V(0.05f, 0.022f, 0.03f)), 0.025f);
            }
            arm = smin(arm, hand, 0.04f);
            body = smin(body, arm, 0.07f);
        }
        float d = body;
        int mat = M_SKIN;
        float under = 0;

        V pl = headLocal(p);
        if (len(pl) - 0.95f < std::min(best, d)) {
            float hr = 0;
            float hs = headShape(pl, hr, true);
            float cutU = 0.006f - jawRegion(pl);
            float upper = std::max(hs, cutU);
            bool mouthU = cutU > hs;
            for (int s = -1; s <= 1; s += 2)   // nostrils
                upper = smax(upper, -(len(pl - V(0.55f, 0.16f, 0.075f * s)) - 0.02f * pose.twitch), 0.02f);
            // lids sweep over the separate glass eyes
            float lids = 1e9f, eyes = 1e9f;
            int eyeIdx = 0;
            for (int s = -1; s <= 1; s += 2) {
                V q = pl - eyeCentre(s);
                float r = len(q);
                float shell = std::fabs(r - (EYE_R + 0.013f)) - 0.015f;
                float up = std::max(shell, pose.lidUp * EYE_R - dot(q, LID_N));
                float lo = std::max(shell, pose.lidLo * EYE_R + dot(q, LID_N));
                lids = std::min(lids, std::min(up, lo));
                float e = r - EYE_R;
                if (e < eyes) { eyes = e; eyeIdx = s; }
            }
            upper = smin(upper, lids, 0.03f);
            // lower jaw, split at the smile, hinged at the mouth corners
            V q = rotZ(pl - JAW_HINGE, pose.jaw) + JAW_HINGE;
            float jr = 0;
            float js = headShape(q, jr, true);
            float cutJ = jawRegion(q);
            float jaw = std::max(js, cutJ);
            bool mouthJ = cutJ > js;

            float dU = smin(d, upper, 0.14f);
            float dJ = smin(dU, jaw, 0.05f);
            if (h) {
                if (upper < d && upper <= jaw) { mat = mouthU ? M_MOUTH : M_SKIN; ridge = hr; h->local = pl; }
                else if (jaw < d) { mat = mouthJ ? M_MOUTH : M_SKIN; ridge = jr; h->local = q; under = sstep(-0.05f, -0.3f, q.y) + 0.5f; }
                else { ridge = bodyRidge; h->local = p - BODY_C; under = sstep(0.55f, 0.15f, p.y); }
            }
            d = dJ;
            if (eyes < d) {
                d = eyes;
                if (h) { mat = M_EYE; h->eye = eyeIdx; h->local = pl - eyeCentre(eyeIdx); }
            }
        } else if (h) { ridge = bodyRidge; h->local = p - BODY_C; under = sstep(0.55f, 0.25f, p.y) * sstep(-0.2f, 0.3f, p.x) * sstep(0.02f, 0.15f, p.y); }
        if (h && d < best) { h->mat = mat; h->ridge = ridge; h->under = under; }
        return d;
    }

    float flower(V p, Hit *h, float best) const {
        float d = 1e9f;
        // stem
        V lo(std::min(FLOWER_BASE.x, pose.flower.x) - 0.35f, -0.1f, -0.6f), hi(std::max(FLOWER_BASE.x, pose.stemCtrl.x) + 0.35f, 1.45f, 0.5f);
        V cl(std::max(lo.x, std::min(p.x, hi.x)), std::max(lo.y, std::min(p.y, hi.y)), std::max(lo.z, std::min(p.z, hi.z)));
        if (len(p - cl) < best) {
            for (int i = 0; i < 12; ++i)
                d = std::min(d, sdCapsule(p, stem[i], stem[i + 1], mixf(0.017f, 0.011f, i / 12.f)));
            float ds = d;
            float rec = len(p - pose.flower) - 0.04f;
            if (rec < 0.02f) rec -= 0.004f * vnoise(p * 110.f);
            V cdir = norm(stem[11] - pose.flower);
            float calyx = sdEllipsoid(rotToAxis(p - pose.flower - cdir * 0.04f, cdir), V(0.03f, 0.035f, 0.03f));
            d = std::min(d, smin(rec, calyx, 0.02f));
            if (h && d < best) h->mat = (rec < ds && rec < calyx) ? M_RECEPT : M_STEM;
        }
        // seeds: tiny airborne spokes
        float foot = len(p - g_ro) * g_pix;
        float rr = std::max(0.0017f, foot * 0.5f), rb = std::max(0.0024f, foot * 0.5f);
        float cb = std::cos(PAPPUS_E), sb = std::sin(PAPPUS_E);
        const float sector = 6.2831853f / RIBS;
        for (const SeedGeo &s : seeds) {
            float db = len(p - s.bc) - 0.17f;
            if (db > std::min(best, d)) continue;
            V q = toLocal(s.f, p - s.p);
            float ach = sdEllipsoid(q - V(0, 0.022f, 0), V(0.009f, 0.03f, 0.009f));
            float beak = sdCapsule(q, V(0, 0.04f, 0), V(0, STALK, 0), rb);
            V v = q - V(0, STALK, 0);
            float rho = std::sqrt(v.x * v.x + v.z * v.z);
            float ang = std::atan2(v.z, v.x);
            float k = std::round(ang / sector);
            float a2 = ang - sector * k;
            float e = PAPPUS_E + s.flutter * std::sin(k * 2.3f + s.flutter * 40.f);
            V vv(rho * std::cos(a2), v.y, rho * std::sin(a2));
            float rib = sdCapsule(vv, V(0, 0, 0), V(PAPPUS_L * std::cos(e), PAPPUS_L * std::sin(e), 0), rr);
            (void)cb; (void)sb;
            float ds = std::min(ach, std::min(beak, rib));
            if (ds < d) {
                d = ds;
                if (h && d < best) { h->mat = ach < std::min(beak, rib) ? M_ACHENE : M_SEED; h->local = q; }
            }
        }
        return d;
    }

    static V rotToAxis(V p, V axis) { Frame f = frameFrom(axis, 0); return toLocal(f, p); }

    float reedsD(V p, Hit *h, float best) const {
        float bound = p.z + 2.95f;
        if (bound > best) return 1e9f;
        float d = 1e9f;
        bool cat = false;
        for (const Reed &r : reeds) {
            if (std::fabs(p.x - r.x) > 0.6f + std::min(best, d)) continue;
            float y = std::max(0.f, std::min(p.y, r.h));
            float off = r.lean * (y / r.h) * (y / r.h);
            float dc = std::sqrt((p.x - r.x - off) * (p.x - r.x - off) + (p.z - r.z) * (p.z - r.z));
            float dr = std::max(dc - r.r, std::max(-p.y, p.y - r.h)) * 0.9f;
            if (dr < d) { d = dr; cat = false; }
            if (r.cat) {
                V top(r.x + r.lean * 0.82f, r.h - 0.28f, r.z);
                float dk = sdCapsule(p, top, top + V(r.lean * 0.1f, 0.22f, 0), r.r * 2.6f);
                if (dk < d) { d = dk; cat = true; }
            }
        }
        if (h && d < best) h->mat = cat ? M_CATTAIL : M_REED;
        return d;
    }

    float ground(V p, Hit *h) const {
        float d;
        if (p.y > 0.08f) d = p.y - 0.05f;
        else {
            float r = 0;
            d = p.y - (0.016f * vnoise(p * 1.7f) + 0.007f * vnoise(p * 4.3f)) + pressed(p, groundPrints, r) * 0.0f;
            for (const Print &pr : groundPrints) {
                V q = p - pr.c; q.y = 0;
                float r2 = dot(q, q) / (pr.rho * pr.rho);
                if (r2 < 1) {
                    float fall = (1 - r2) * (1 - r2);
                    float u = dot(q, pr.t1), v = dot(q, pr.t2);
                    float s = std::sin((std::sqrt(u * u + v * v * pr.ecc) + 0.01f * vnoise(p * 38.f)) * 6.2831853f / pr.lambda);
                    d += pr.depth * fall - pr.amp * fall * s;
                    if (h) h->ridge += fall * s;
                }
            }
        }
        if (h) h->mat = M_GROUND;
        return d;
    }

    float map(V p, Hit *h = nullptr) const {
        Hit tmp;
        float best = ground(p, h ? &tmp : nullptr);
        if (h) *h = tmp;
        float d;
        d = reedsD(p, h, best); if (d < best) best = d;
        d = flower(p, h, best); if (d < best) best = d;
        d = toad(p, h, best); if (d < best) best = d;
        return best;
    }
};
