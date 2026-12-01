app [main!] { pf: platform "../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument : List(OsStr) -> U64
argument = |args| match args.get(0) {
	Ok(arg) => match U64.from_str(OsStr.display(arg)) {
		Ok(n) => n
		Err(_) => crash "Expected a nonnegative integer argument"
	}
	Err(_) => crash "Missing workload size"
}

get = |items, index| match items.get(index) {
	Ok(value) => value
	Err(_) => crash "Index out of bounds"
}

alu = "GGCCGGGCGCGGTGGCTCACGCCTGTAATCCCAGCACTTTGGGAGGCCGAGGCGGGCGGATCACCTGAGGTCAGGAGTTCGAGACCAGCCTGGCCAACATGGTGAAACCCCGTCTCTACTAAAAATACAAAAATTAGCCGGGCGTGGTGGCGCGCGCCTGTAATCCCAGCTACTCGGGAGGCTGAGGCAGGAGAATCGCTTGAACCCGGGAGGCGGAGGTTGCAGTGAGCCGAGATCGCGCCACTGCACTCCAGCCTGGGCGACAGAGCGAGACTCCGTCTCAAAAA"

cumulative : List(U8), List(F64) -> List((U8, F64))
cumulative = |letters, probabilities| {
	(_, pairs) = List.map2(letters, probabilities, |a, b| (a, b)).fold(
		(0.F64, []),
		|state, pair| {
			(total, items) = state
			(letter, probability) = pair
			next = total + probability
			(next, items.append((letter, next)))
		},
	)
	pairs
}

choose = |value, pairs| match pairs {
	[(letter, threshold), .. as rest] => if value < threshold {
		letter
	} else {
		choose(value, rest)
	}
	[] => 116.U8
}

line = |remaining, offset, seed, repeated, distribution, bytes| {
	if remaining == 0 {
		(bytes, offset, seed)
	} else {
		next_seed = if repeated {
			seed
		} else {
			(seed * 3877 + 29573) % 139968
		}
		value = next_seed.to_f64() / 139968.0.F64
		letter = if repeated {
			get(alu.to_utf8(), offset % alu.count_utf8_bytes())
		} else {
			choose(value, distribution)
		}
		line(remaining - 1, offset + 1, next_seed, repeated, distribution, bytes.append(letter))
	}
}

emit! = |remaining, offset, seed, repeated, distribution, buffer| {
	if remaining == 0 {
		Stdout.write_bytes!(buffer)?
		Ok(seed)
	} else {
		take = U64.min(60, remaining)
		(bytes, next_offset, next_seed) = line(take, offset, seed, repeated, distribution, buffer)
		next = bytes.append(10.U8)
		if next.len() >= 65536 {
			Stdout.write_bytes!(next)?
			emit!(remaining - take, next_offset, next_seed, repeated, distribution, List.with_capacity(65600))
		} else {
			emit!(remaining - take, next_offset, next_seed, repeated, distribution, next)
		}
	}
}

main! = |args| {
	n = argument(args)
	iub = cumulative("acgtBDHKMNRSVWY".to_utf8(), [0.27, 0.12, 0.12, 0.27, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02])
	homo = cumulative("acgt".to_utf8(), [0.3029549426680, 0.1979883004921, 0.1975473066391, 0.3015094502008])
	Stdout.write!(">ONE Homo sapiens alu\n")?
	_ = emit!(2 * n, 0, 42.U64, True, [], List.with_capacity(65600))?
	Stdout.write!(">TWO IUB ambiguity codes\n")?
	seed = emit!(3 * n, 0, 42.U64, False, iub, List.with_capacity(65600))?
	Stdout.write!(">THREE Homo sapiens frequency\n")?
	_ = emit!(5 * n, 0, seed, False, homo, List.with_capacity(65600))?
	Ok({})
}
