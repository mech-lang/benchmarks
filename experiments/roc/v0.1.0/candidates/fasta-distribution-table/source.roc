app [main!] { pf: platform "../../.build/platform/main.roc" }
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

lookup = |letters, probabilities| {
	distribution = cumulative(letters.to_utf8(), probabilities)
	List.from_iter(U64.until(0, 139968)).map(|state| choose(state.to_f64() / 139968.0.F64, distribution))
}

iub = lookup("acgtBDHKMNRSVWY", [0.27, 0.12, 0.12, 0.27, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02])

homo = lookup("acgt", [0.3029549426680, 0.1979883004921, 0.1975473066391, 0.3015094502008])

emit! = |count, seed, repeated, distribution| {
	var $seed = seed
	var $offset = 0.U64
	var $column = 0.U64
	var $buffer = List.with_capacity(65600)
	repeat_bytes = alu.to_utf8()
	for _ in U64.until(0, count) {
		letter = if repeated {
			get(repeat_bytes, $offset)
		} else {
			$seed = ($seed * 3877 + 29573) % 139968
			get(distribution, $seed)
		}
		$buffer = $buffer.append(letter)
		$offset = $offset + 1
		if $offset == repeat_bytes.len() {
			$offset = 0
		}
		$column = $column + 1
		if $column == 60 {
			$buffer = $buffer.append(10.U8)
			$column = 0
			if $buffer.len() >= 65536 {
				Stdout.write_bytes!($buffer)?
				$buffer = List.with_capacity(65600)
			}
		}
	}
	if $column != 0 {
		$buffer = $buffer.append(10.U8)
	}
	Stdout.write_bytes!($buffer)?
	Ok($seed)
}

main! = |args| {
	n = argument(args)
	Stdout.write!(">ONE Homo sapiens alu\n")?
	_ = emit!(2 * n, 42.U64, True, [])?
	Stdout.write!(">TWO IUB ambiguity codes\n")?
	seed = emit!(3 * n, 42.U64, False, iub)?
	Stdout.write!(">THREE Homo sapiens frequency\n")?
	_ = emit!(5 * n, seed, False, homo)?
	Ok({})
}
