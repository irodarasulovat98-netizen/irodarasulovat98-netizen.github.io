// Performance, written in frames (24 fps). Everything here is keyed to the
// stepped frame: poses hold for two frames except inside the step window,
// where the explosive release is exposed on every frame.
#pragma once
#include <vector>
#include <utility>
#include "math.hpp"

constexpr int FPS = 24;
constexpr int LAST_FRAME = 171;      // 0..171 -> 7.2 s
constexpr int ONES_FROM = 76;        // step window: single exposures
constexpr int ONES_TO = 96;

inline int steppedFrame(int f) {
    if (f >= ONES_FROM && f <= ONES_TO) return f;
    return f & ~1;                   // hold each pose for two frames
}

// keyed track, each segment eased (holds are just repeated values)
struct Track {
    std::vector<std::pair<float, float>> k;
    Track(std::initializer_list<std::pair<float, float>> l) : k(l) {}
    float operator()(float f) const {
        if (f <= k.front().first) return k.front().second;
        for (size_t i = 1; i < k.size(); ++i)
            if (f <= k[i].first) {
                float t = (f - k[i - 1].first) / (k[i].first - k[i - 1].first);
                t = t * t * (3 - 2 * t);
                return mixf(k[i - 1].second, k[i].second, t);
            }
        return k.back().second;
    }
};

// ---- the toad's acting -----------------------------------------------------
// head pitch (rad, + = nose up): tickle, ah.. ah.., CHOO, recoil, settle
inline const Track kPitch{{0, 0}, {26, 0}, {34, 0.05f}, {50, 0.12f}, {58, 0.11f}, {66, 0.2f}, {70, 0.18f}, {75, 0.27f},
                          {76, 0.24f}, {77, 0.05f}, {78, -0.14f}, {79, -0.2f}, {81, -0.22f}, {84, -0.16f},
                          {88, 0.05f}, {92, -0.03f}, {96, 0}, {171, 0}};
inline const Track kThrustX{{0, 0}, {76, -0.02f}, {78, 0.06f}, {80, 0.08f}, {86, 0.02f}, {96, 0}, {171, 0}};
inline const Track kThrustY{{0, 0}, {60, 0.02f}, {75, 0.05f}, {77, 0.0f}, {80, -0.03f}, {90, 0.005f}, {96, 0}, {171, 0}};
// lower jaw drop (rad)
inline const Track kJaw{{0, 0}, {58, 0}, {74, 0.07f}, {76, 0.12f}, {77, 0.26f}, {78, 0.38f}, {79, 0.43f},
                        {83, 0.44f}, {86, 0.2f}, {88, -0.01f}, {92, 0.02f}, {96, 0}, {171, 0}};
// lungs / throat
inline const Track kInflate{{0, 0}, {28, 0}, {74, 1.0f}, {76, 1.0f}, {79, -0.35f}, {86, -0.2f}, {96, 0}, {171, 0}};
// lids: covered where dot(q,n) > h*re (upper) / dot(q,-n) > h*re (lower)
inline const Track kLidUp{{0, 0.42f}, {12, 0.42f}, {14, -0.35f}, {18, 0.42f}, {28, 0.42f}, {74, 0.02f},
                          {76, -0.2f}, {78, -0.45f}, {88, -0.45f}, {91, 0.85f}, {96, 0.78f}, {112, 0.6f},
                          {130, 0.6f}, {138, 0.78f}, {146, 0.78f}, {148, -0.35f}, {152, 0.55f}, {171, 0.55f}};
inline const Track kLidLo{{0, 0.72f}, {12, 0.72f}, {14, 0.4f}, {18, 0.72f}, {28, 0.72f}, {74, 0.48f},
                          {78, 0.15f}, {88, 0.15f}, {91, 0.92f}, {112, 0.78f}, {146, 0.82f}, {148, 0.45f},
                          {152, 0.75f}, {171, 0.75f}};
// nostril twitch (scale of the dimples)
inline const Track kTwitch{{0, 1}, {6, 1}, {8, 1.5f}, {10, 1}, {20, 1}, {22, 1.5f}, {24, 1}, {44, 1}, {46, 1.6f},
                           {48, 1}, {171, 1}};
// how hard the near arm braces outward while the jaw is down
inline const Track kBrace{{0, 0}, {76, 0}, {78, 1}, {84, 1}, {96, 0}, {171, 0}};

constexpr int HERO_RELEASE = 79;
constexpr int HERO_LAND = 140;

struct SeedState {
    V p;        // achene base
    V axis;     // pappus direction
    float spin;
    float flutter;  // rib tremble
    bool visible;
};

struct Pose {
    float frame;
    float pitch, jaw, inflate, lidUp, lidLo, twitch, brace;
    V thrust;
    V lookAt;        // world target of both eyes
    V flower;        // receptacle centre
    V stemCtrl;
    std::vector<SeedState> seeds;
    int hero;
};
