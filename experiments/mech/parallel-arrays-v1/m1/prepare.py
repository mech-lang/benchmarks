"""Create CPU-only timing adapters without editing the CFAL release."""
import argparse
import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    'dace/nbody_dace_cpu_impl.py': 'd688171eb4bc79fe207c631cfd0a8d1efc43eff8ef19ffba2b2be46f94d07cc1',
    'sac/src/nbody.sac': '450ae1bc1295324bbcc21044bcce1b00ae712a22e81b745db228a7d552693b33',
    'sac/src/Vect3D.sac': '9e7a3fc3bd9689f355c4a5b9ed01f509fbbe112123767426715a6ac310392aa2',
    'accelerate/nbody-naive/src/Input.hs': 'a82ca02c9b47f246df2dc19cb683fd0d6198e9ddc7813b43de89b114c7541997',
    'accelerate/nbody-naive/src/NBody.hs': '0604a58ae782a36b401a82398884c5c9128d9349e856fafcfc14556fd91a516e',
    'accelerate/nbody-naive/src/Physics.hs': '78a00497e5b7b4f8324321f1dd64bad25ade6cb7cb3dab3a6fc7ed1423874fa6',
}


def adapt_dace(code):
    code = code.replace('eps = np.finfo(np.float64).eps', 'eps = 1e-9')
    velocity = '        vel[:] = vel + dt * accel'
    position = '        pos_mass[0:3] = pos_mass[0:3] + dt * vel'
    return code.replace(velocity + '\n' + position, position + '\n' + velocity)


def adapt_sac(code):
    code = code.replace('return dir * ( b2.mass /  pow3 (EPSILON2 + l2norm (dir)) );',
                        '''r2 = dir.x*dir.x + dir.y*dir.y + dir.z*dir.z;
   inv = 1.0 / Math::sqrt(r2 + 0.000000001);
   return dir * (b2.mass * pow3(inv));''')
    code = code.replace('bs.vel += acc * dt;\n   bs.pos += bs.vel * dt;',
                        'bs.pos += bs.vel * dt;\n   bs.vel += acc * dt;')
    code = code.replace('tod(i), tod(2 * i), tod(3 * i)',
                        'Math::sin(tod(i)), Math::cos(tod(i)), Math::tan(tod(i))')
    code = code.replace('.mass = 1d', '.mass = Math::sin(tod(i)+1.1)')
    code = code.replace('bodies, 0.01', 'bodies, 0.1')
    code = code.replace('start(itime);', '').replace('    for (t =', '    start(itime);\n    for (t =')
    return code.split('    fprintf(stderr, "First coordinate')[0] + r'''    time, unit = returnResultUnit(itime);
    fprintf(stderr, "elapsed %.17g %s\n", time, unit);
    for (i = 0; i < N; i++) {
      row = _sel_VxA_([i], bodies).pos;
      printf("%.17g %.17g %.17g\n", row.x, row.y, row.z);
    }
    return 0;
}
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cfal', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    root = args.cfal / 'nbody-naive'
    for name, digest in SOURCES.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'wrong CFAL source {name}')
    out = args.build
    out.mkdir(parents=True, exist_ok=True)
    (out / 'matched.py').write_text(adapt_dace((root / 'dace/nbody_dace_cpu_impl.py').read_text()))
    (out / 'matched.sac').write_text(adapt_sac((root / 'sac/src/nbody.sac').read_text()))
    shutil.copyfile(root / 'sac/src/Vect3D.sac', out / 'Vect3D.sac')
    (out / 'src').mkdir(exist_ok=True)
    # Each row holds one destination in bodies'' and the source stream in bodies'.
    # accel reads its second argument's mass. Keep the destination first.
    nbody = (root / 'accelerate/nbody-naive/src/NBody.hs').read_text()
    (out / 'src/NBody.hs').write_text(nbody.replace("zipWith accel bodies' bodies''",
                                                   "zipWith accel bodies'' bodies'"))
    for name in ('Input.hs', 'Physics.hs'):
        shutil.copyfile(root / 'accelerate/nbody-naive/src' / name, out / 'src' / name)
    shutil.copyfile(HERE / 'Main.hs', out / 'src/Main.hs')
    shutil.copyfile(HERE / 'nbody-naive.cabal', out / 'nbody-naive.cabal')


if __name__ == '__main__':
    main()
