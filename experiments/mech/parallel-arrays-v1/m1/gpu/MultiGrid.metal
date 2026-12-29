// Handwritten periodic V-cycle kernels. The qualification script prepends
// binary64.metal. No generated grid code or Mech solver calls are used.
struct Weights { ulong center, face, edge, corner; };

inline uint idx(uint3 p, uint n) {
    p &= uint3(n - 1);
    return p.x + n*(p.y + n*p.z);
}
inline ulong alongX(device const ulong *g, uint3 p, uint n) {
    uint3 dx = uint3(1,0,0);
    return add64(g[idx(p-dx,n)],g[idx(p+dx,n)]);
}
inline ulong planar64(device const ulong *g, uint3 p, uint n) {
    uint3 dy = uint3(0,1,0);
    ulong lr = alongX(g,p,n);
    ulong ud = add64(g[idx(p-dy,n)],g[idx(p+dy,n)]);
    return add64(lr,ud);
}
inline ulong diagonal64(device const ulong *g, uint3 p, uint n) {
    uint3 dy = uint3(0,1,0);
    return add64(alongX(g,p-dy,n),alongX(g,p+dy,n));
}
inline ulong stencil(device const ulong *g, uint3 p, uint n, Weights w) {
    uint3 dz = uint3(0,0,1);
    ulong sum = mul64(w.center,g[idx(p,n)]);
    if (w.face != 0ul) {
        ulong f = add64(planar64(g,p,n),add64(g[idx(p-dz,n)],g[idx(p+dz,n)]));
        sum = add64(sum,mul64(w.face,f));
    }
    ulong e = add64(diagonal64(g,p,n),add64(planar64(g,p-dz,n),planar64(g,p+dz,n)));
    sum = add64(sum,mul64(w.edge,e));
    if (w.corner != 0ul) {
        ulong c = add64(diagonal64(g,p-dz,n),diagonal64(g,p+dz,n));
        sum = add64(sum,mul64(w.corner,c));
    }
    return sum;
}
kernel void restrictGrid(device const ulong *r [[buffer(0)]], device ulong *dst [[buffer(1)]],
                         constant uint &n [[buffer(4)]],constant Weights &w [[buffer(5)]],
                         uint3 q [[thread_position_in_grid]]) {
    dst[idx(q,n/2)] = stencil(r,2u*q+1u,n,w);
}

// A coarse sample lies at odd fine coordinates. Only the stencil
// coefficient for the number of even axes contributes to each output.
inline ulong expandRow(device const ulong *a, uint3 p, uint h, uint3 q) {
    ulong right = a[idx(q,h)];
    return (p.x&1u) ? right : add64(a[idx(q-uint3(1,0,0),h)],right);
}
inline ulong expandPlane(device const ulong *a, uint3 p, uint h, uint3 q) {
    ulong right = expandRow(a,p,h,q);
    return (p.y&1u) ? right : add64(expandRow(a,p,h,q-uint3(0,1,0)),right);
}
kernel void interpolateGrid(device const ulong *a [[buffer(0)]], device ulong *z [[buffer(1)]],
                            constant uint &n [[buffer(4)]], uint3 p [[thread_position_in_grid]]) {
    uint3 q = p/2u;
    ulong v = expandPlane(a,p,n/2,q);
    if (!(p.z&1u)) v = add64(expandPlane(a,p,n/2,q-uint3(0,0,1)),v);
    uint k = 3u - (p.x&1u) - (p.y&1u) - (p.z&1u);
    z[idx(p,n)] = mul64(ulong(1023u-k)<<52,v);
}
kernel void subtractGrid(device const ulong *z [[buffer(0)]], device ulong *r [[buffer(1)]],
                         device const ulong *rhs [[buffer(2)]], constant uint &same [[buffer(3)]],
                         constant uint &n [[buffer(4)]],constant Weights &w [[buffer(5)]],
                         uint3 p [[thread_position_in_grid]]) {
    uint i = idx(p,n);
    ulong source = same ? r[i] : rhs[i];
    r[i] = sub64(source,stencil(z,p,n,w));
}
kernel void smoothGrid(device const ulong *r [[buffer(0)]], device ulong *u [[buffer(1)]],
                       device const ulong *z [[buffer(2)]], constant uint &mode [[buffer(3)]],
                       constant uint &n [[buffer(4)]],constant Weights &w [[buffer(5)]],
                       uint3 p [[thread_position_in_grid]]) {
    uint i = idx(p,n);
    ulong v = stencil(r,p,n,w);
    if (mode == 1) v = add64(u[i],v);
    if (mode == 2) v = add64(u[i],add64(z[i],v));
    u[i] = v;
}
