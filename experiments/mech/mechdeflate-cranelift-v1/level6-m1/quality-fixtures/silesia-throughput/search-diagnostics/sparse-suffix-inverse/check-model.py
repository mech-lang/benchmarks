"""Check that an exhausted sparse suffix list cannot reject a valid prefix match."""

from random import Random


def bucket(word, bins):
    return int.from_bytes(word, 'little') % bins


def prefix_candidates(source, p, cutoff, bins):
    key = bucket(source[p:p + 4], bins)
    return [prior for prior in range(p - 1, cutoff, -1)
            if bucket(source[prior:prior + 4], bins) == key]


def inverse_rules_out(source, p, tail, first, cutoff, bins, prepared_through, cap):
    if prepared_through <= p + tail:
        # In the on-demand case, every needed suffix must already be present.
        if first + tail >= prepared_through:
            return False
    key = bucket(source[p + tail:p + tail + 4], bins)
    potentials = [at - tail for at in range(min(prepared_through - 1, p + tail - 1),
                                            cutoff + tail, -1)
                  if bucket(source[at:at + 4], bins) == key]
    if len(potentials) > cap:
        return False
    prefix = source[p:p + 4]
    return all(prior > first or source[prior:prior + 4] != prefix for prior in potentials)


def inverse_single_winner(source, p, tail, first, cutoff, bins, depth):
    key = bucket(source[p + tail:p + tail + 4], bins)
    suffixes = [at - tail for at in range(p + tail - 1, cutoff + tail, -1)
                if bucket(source[at:at + 4], bins) == key]
    if len(suffixes) != 1:
        return False, None
    candidate = suffixes[0]
    if candidate > first or source[candidate:candidate + 4] != source[p:p + 4]:
        return True, None
    if candidate == 0 or first - candidate >= depth:
        return False, None
    width = tail + 4
    return True, candidate if source[candidate:candidate + width] == source[p:p + width] else None


def main():
    rng = Random(20261207)
    total = ruled_out = certified = winners = 0
    edge_cases = [8, 16, 31, 32, 63, 64, 65, 95, 96, 97]
    for _ in range(30_000):
        alphabet = rng.choice((1, 2, 4, 8, 256))
        source = bytearray(rng.randrange(alphabet) for _ in range(120))
        if rng.randrange(2):
            start = rng.randrange(60, 95)
            width = rng.randint(1, min(25, 119 - start))
            prior = rng.randrange(start - width)
            source[start:start + width] = source[prior:prior + width]
        p = rng.choice(edge_cases)
        tail = rng.randint(1, 14)
        cutoff = max(-1, p - rng.choice((8, 16, 32, 64)))
        bins = rng.choice((2, 11, 37, 65536))
        candidates = prefix_candidates(source, p, cutoff, bins)
        if not candidates:
            continue
        start = rng.randrange(len(candidates))
        depth = rng.randint(1, 35)
        wanted = source[p:p + tail + 4]
        possible_winner = next((prior for prior in candidates[start:start + depth]
                                if source[prior:prior + len(wanted)] == wanted), None)
        possible = possible_winner is not None
        done, winner = inverse_single_winner(source, p, tail, candidates[start], cutoff, bins, depth)
        if done:
            assert winner == possible_winner, (p, tail, cutoff, depth, winner, possible_winner)
            certified += 1
            winners += winner is not None
        for through in (p + 1, p + tail, p + tail + 1):
            for cap in (1, 3):
                absent = inverse_rules_out(source, p, tail, candidates[start], cutoff,
                                           bins, through, cap)
                assert not (absent and possible), (p, tail, cutoff, through, cap, candidates[start])
                total += 1
                ruled_out += absent
    print(f'{total} checked searches with {ruled_out} sound rejections')
    print(f'{certified} single-candidate certificates with {winners} exact winners')


if __name__ == '__main__':
    main()
