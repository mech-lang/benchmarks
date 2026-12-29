"""Small, discriminating correctness problems for the four CFAL kernels."""
import math
from dataclasses import dataclass
from itertools import chain, combinations


@dataclass
class Case:
    kernel: str
    name: str
    inputs: dict
    expected: list


def matrix(rows):
    return {"shape": [len(rows), len(rows[0])], "values": list(chain.from_iterable(rows))}


def initial_bodies(n):
    """The archived Futhark generator uses zero-based indices and signed masses."""
    return ([[math.sin(i), math.cos(i), math.tan(i)] for i in range(n)],
            [math.sin(i + 1.1) for i in range(n)])


def nbody_inputs(positions, masses, steps, dt=0.1):
    return {"P": matrix(positions), "M": matrix([[m] for m in masses]),
            "count": {"u64": len(masses)}, "iterations": {"u64": steps}, "delta": dt}


def symmetric_reference(positions, masses, steps, dt):
    """Independent pair-at-a-time check. Both updates consume the old state."""
    p = [row[:] for row in positions]
    v = [[0.0] * 3 for _ in p]
    for _ in range(steps):
        a = [[0.0] * 3 for _ in p]
        for i, j in combinations(range(len(p)), 2):
            r = [y - x for x, y in zip(p[i], p[j])]
            inv = 1.0 / math.sqrt(sum(x * x for x in r) + 1e-9)
            cube = inv * inv * inv
            for axis, x in enumerate(r):
                a[i][axis] += masses[j] * cube * x
                a[j][axis] -= masses[i] * cube * x
        for i in range(len(p)):
            for axis in range(3):
                p[i][axis] += dt * v[i][axis]
                v[i][axis] += dt * a[i][axis]
    return list(chain.from_iterable(p))


def nbody_case(name, positions, masses, steps, dt=0.1):
    return Case("nbody", name, nbody_inputs(positions, masses, steps, dt),
                symmetric_reference(positions, masses, steps, dt))


def mg_case(n, steps, norm):
    # An asymmetric zero-mean RHS with nonzero cells across the periodic seam.
    b = [0.0] * n**3
    b[0], b[1+n+2*n*n], b[-1], b[n*2] = -1.0, 1.0, -1.0, 1.0
    return Case("multigrid", f"{n}x{steps}",
                {"B": matrix([b]), "size": {"u64": n}, "iterations": {"u64": steps}},
                [norm])


def attention_case(name, q, k, v):
    # Materialize a full score row, independently of the online update.
    output = []
    for query in q:
        scores = [sum(x * y for x, y in zip(query, key)) for key in k]
        peak = max(scores)
        weights = [math.exp(x - peak) for x in scores]
        for column in zip(*v):
            output.append(sum(w * x for w, x in zip(weights, column)) / sum(weights))
    return Case("attention", name, {"Q": matrix(q), "K": matrix(k), "V": matrix(v),
                                    "count": {"u64": len(q)}, "width": {"u64": len(q[0])}}, output)


def hull_case(name, points, hull):
    return Case("quickhull", name, {"P": matrix(points), "count": {"u64": len(points)}}, hull)


def smoke_cases():
    pair = [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]]
    for steps in (0, 1, 2):
        yield nbody_case(f"pair-{steps}", pair, [3.0, 2.0], steps)
    yield nbody_case("near", [[0, 0, 0], [0, 0, 0], [0.00001, 0.00002, -0.00001]],
                     [1.0, -0.75, 2.0], 2, 0.000001)
    yield nbody_case("signed", *initial_bodies(7), 5)
    # Reference L2 residuals from the pinned Futhark mgSAC entry.
    yield mg_case(4, 1, 0.13492967256778549)
    yield mg_case(4, 4, 0.0009849075044856177)
    yield mg_case(8, 2, 0.028347818943855897)
    yield attention_case("uniform", [[0, 0], [0, 0]], [[1, -1], [2, 4]], [[2, 4], [6, -2]])
    yield attention_case("rescale", [[1, 2], [-1, 3], [2, -1]], [[-700, 0], [0, 1], [700, 0]],
                         [[1, 2], [3, 4], [5, 6]])
    yield attention_case("mixed", [[1, 0], [0, 1], [-1, 2]], [[1, 1], [1, 2], [-1, -1]],
                         [[2, 1], [-3, 5], [4, -2]])
    yield hull_case("square", [[1, 2], [0, 0], [1, 1], [2, 2], [0, 2], [2, 0], [0, 1]],
                    [2, 5, 4, 6])
    yield hull_case("line", [[1, 1], [2, 2], [0, 0], [4, 4], [3, 3]], [3, 4])
    yield hull_case("split", [[0, 0], [2, 4], [3, 2], [3, 3], [5, 0], [2, -1], [1, 3]],
                    [1, 7, 2, 4, 5, 6])
