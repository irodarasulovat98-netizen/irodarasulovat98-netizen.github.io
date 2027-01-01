// Small vector / noise kit shared by the stage and the performance.
#pragma once
#include <cmath>
#include <cstdint>
#include <algorithm>

struct V {
    float x, y, z;
    V() : x(0), y(0), z(0) {}
    V(float a, float b, float c) : x(a), y(b), z(c) {}
    V operator+(V o) const { return {x + o.x, y + o.y, z + o.z}; }
    V operator-(V o) const { return {x - o.x, y - o.y, z - o.z}; }
    V operator-() const { return {-x, -y, -z}; }
    V operator*(float s) const { return {x * s, y * s, z * s}; }
    V operator*(V o) const { return {x * o.x, y * o.y, z * o.z}; }
    V operator/(V o) const { return {x / o.x, y / o.y, z / o.z}; }
    V operator/(float s) const { return {x / s, y / s, z / s}; }
    V &operator+=(V o) { x += o.x; y += o.y; z += o.z; return *this; }
};
inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(V a) { return std::sqrt(dot(a, a)); }
inline V norm(V a) { float l = len(a); return l > 1e-9f ? a / l : V(0, 1, 0); }
inline V mix(V a, V b, float t) { return a + (b - a) * t; }
inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
inline float clamp01(float v) { return std::min(1.f, std::max(0.f, v)); }
inline float sstep(float a, float b, float x) { float t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }

// rotation about z (the toad's pitch / jaw hinge axis)
inline V rotZ(V p, float a) { float c = std::cos(a), s = std::sin(a); return {c * p.x - s * p.y, s * p.x + c * p.y, p.z}; }
inline V rotY(V p, float a) { float c = std::cos(a), s = std::sin(a); return {c * p.x + s * p.z, p.y, -s * p.x + c * p.z}; }

// orthonormal frame with y along axis a, spun by angle s
struct Frame { V u, a, w; };
inline Frame frameFrom(V a, float spin) {
    a = norm(a);
    V ref = std::fabs(a.y) < 0.95f ? V(0, 1, 0) : V(1, 0, 0);
    V u = norm(cross(ref, a)), w = cross(a, u);
    float c = std::cos(spin), s = std::sin(spin);
    return {u * c + w * s, a, w * c - u * s};
}
inline V toLocal(const Frame &f, V p) { return {dot(p, f.u), dot(p, f.a), dot(p, f.w)}; }
inline V toWorld(const Frame &f, V p) { return f.u * p.x + f.a * p.y + f.w * p.z; }

// ---- hashing / value noise -------------------------------------------------
inline float hash1(uint32_t n) {
    n = (n << 13U) ^ n;
    n = n * (n * n * 15731U + 789221U) + 1376312589U;
    return float(n & 0x7fffffffU) / float(0x7fffffff);
}
inline float hash3(int x, int y, int z) { return hash1(uint32_t(x) * 73856093U ^ uint32_t(y) * 19349663U ^ uint32_t(z) * 83492791U); }
inline float vnoise(V p) {  // -1..1
    float fx = std::floor(p.x), fy = std::floor(p.y), fz = std::floor(p.z);
    int ix = int(fx), iy = int(fy), iz = int(fz);
    float ux = p.x - fx, uy = p.y - fy, uz = p.z - fz;
    ux = ux * ux * ux * (ux * (ux * 6 - 15) + 10);
    uy = uy * uy * uy * (uy * (uy * 6 - 15) + 10);
    uz = uz * uz * uz * (uz * (uz * 6 - 15) + 10);
    auto h = [&](int a, int b, int c) { return hash3(ix + a, iy + b, iz + c); };
    float a = mixf(mixf(h(0, 0, 0), h(1, 0, 0), ux), mixf(h(0, 1, 0), h(1, 1, 0), ux), uy);
    float b = mixf(mixf(h(0, 0, 1), h(1, 0, 1), ux), mixf(h(0, 1, 1), h(1, 1, 1), ux), uy);
    return mixf(a, b, uz) * 2 - 1;
}

// ---- SDF primitives --------------------------------------------------------
inline float sdEllipsoid(V p, V r) {
    float k0 = len(p / r), k1 = len(p / (r * r));
    return k1 > 1e-9f ? k0 * (k0 - 1) / k1 : -std::min(r.x, std::min(r.y, r.z));
}
inline float sdCapsule(V p, V a, V b, float r) {
    V pa = p - a, ba = b - a;
    float h = clamp01(dot(pa, ba) / dot(ba, ba));
    return len(pa - ba * h) - r;
}
inline float smin(float a, float b, float k) {
    float h = std::max(k - std::fabs(a - b), 0.f) / k;
    return std::min(a, b) - h * h * k * 0.25f;
}
inline float smax(float a, float b, float k) { return -smin(-a, -b, k); }
