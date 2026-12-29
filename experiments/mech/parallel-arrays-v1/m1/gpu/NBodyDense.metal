// Alternative for a small grid with too few destination rows to fill
// the device. Evaluate every directed pair in a separate thread and
// store three contiguous planes for ordered reductions.
kernel void generate(const device ulong* frame [[buffer(0)]],
                     const device ulong* state [[buffer(1)]],
                     device ulong* terms [[buffer(2)]],
                     uint k [[thread_position_in_grid]]) {
    uint i = k % N, j = k / N;
    ulong dx = sub64(state[3*j],   state[3*i]);
    ulong dy = sub64(state[3*j+1], state[3*i+1]);
    ulong dz = sub64(state[3*j+2], state[3*i+2]);
    ulong r2 = add64(add64(mul64(dx,dx),mul64(dy,dy)),mul64(dz,dz));
    ulong r = add64(sqrt64(r2),0x3ca0000000000000ul);
    ulong norm = mul64(mul64(r,r),r);
    ulong m = frame[3*N+j];
    terms[k]       = div64(mul64(dx,m),norm);
    terms[N*N+k]   = div64(mul64(dy,m),norm);
    terms[2*N*N+k] = div64(mul64(dz,m),norm);
}
kernel void integrate(const device ulong* frame [[buffer(0)]],
                      const device ulong* state [[buffer(1)]],
                      const device ulong* terms [[buffer(2)]],
                      device ulong* output [[buffer(3)]],
                      device atomic_uint* fault [[buffer(4)]],
                      uint k [[thread_position_in_grid]]) {
    uint i = k % N, c = k / N;
    ulong acc = 0;
    for (uint j = 0; j < N; ++j) acc = add64(acc, terms[(c*N+j)*N+i]);
    uint idx = 3*i+c;
    ulong dt = frame[4*N];
    ulong v = add64(state[3*N+idx],mul64(dt,acc));
    ulong p = add64(state[idx],mul64(dt,v));
    if (invalid64(p)) atomic_store_explicit(fault,1u,memory_order_relaxed);
    output[idx] = p;
    output[3*N+idx] = v;
}
