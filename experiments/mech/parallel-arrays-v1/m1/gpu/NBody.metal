// Direct Metal translation of the CFAL C equation. One independent
// destination per thread. The harness supplies N and the same strict
// binary64 primitives as the compiler. No generated map or update code.
kernel void initialize(const device ulong* frame [[buffer(0)]],
                       device ulong* state [[buffer(1)]],
                       device atomic_uint* fault [[buffer(2)]],
                       uint i [[thread_position_in_grid]]) {
    if (i >= 3*N) return;
    state[i] = frame[i];
    state[3*N+i] = 0;
    if (invalid64(frame[i])) atomic_store_explicit(fault,1u,memory_order_relaxed);
}

kernel void advance(const device ulong* frame [[buffer(0)]],
                    const device ulong* state [[buffer(1)]],
                    device ulong* result [[buffer(2)]],
                    device atomic_uint* fault [[buffer(3)]],
                    constant uint2& span [[buffer(4)]],
                    uint i [[thread_position_in_grid]]) {
    if (i >= N) return;
    ulong x = state[3*i], y = state[3*i+1], z = state[3*i+2];
    ulong ax = span.x ? result[3*i] : 0;
    ulong ay = span.x ? result[3*i+1] : 0;
    ulong az = span.x ? result[3*i+2] : 0;
    for (uint j=span.x; j<span.y; ++j) {
        ulong dx = sub64(state[3*j],x);
        ulong dy = sub64(state[3*j+1],y);
        ulong dz = sub64(state[3*j+2],z);
        ulong r2 = add64(add64(mul64(dx,dx),mul64(dy,dy)),mul64(dz,dz));
        ulong r = add64(sqrt64(r2),0x3ca0000000000000ul); // 2^-53
        ulong norm = mul64(mul64(r,r),r);
        ulong m = frame[3*N+j];
        ax = add64(ax,div64(mul64(dx,m),norm));
        ay = add64(ay,div64(mul64(dy,m),norm));
        az = add64(az,div64(mul64(dz,m),norm));
    }
    if (span.y < N) {
        result[3*i] = ax;
        result[3*i+1] = ay;
        result[3*i+2] = az;
        return;
    }
    ulong dt = frame[4*N];
    ulong acceleration[] = {ax,ay,az};
    for (uint c=0; c<3; ++c) {
        uint idx = 3*i+c;
        ulong v = add64(state[3*N+idx],mul64(dt,acceleration[c]));
        ulong p = add64(state[idx],mul64(dt,v));
        if (invalid64(p)) atomic_store_explicit(fault,1u,memory_order_relaxed);
        result[idx] = p;
        result[3*N+idx] = v;
    }
}
