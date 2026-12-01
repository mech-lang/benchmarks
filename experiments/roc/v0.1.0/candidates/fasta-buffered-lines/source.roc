app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr

alu = "GGCCGGGCGCGGTGGCTCACGCCTGTAATCCCAGCACTTTGGGAGGCCGAGGCGGGCGGATCACCTGAGGTCAGGAGTTCGAGACCAGCCTGGCCAACATGGTGAAACCCCGTCTCTACTAAAAATACAAAAATTAGCCGGGCGTGGTGGCGCGCGCCTGTAATCCCAGCTACTCGGGAGGCTGAGGCAGGAGAATCGCTTGAACCCGGGAGGCGGAGGTTGCAGTGAGCCGAGATCGCGCCACTGCACTCCAGCCTGGGCGACAGAGCGAGACTCCGTCTCAAAAA"

lookup : Str, List(F64) -> List((U8, F64))
lookup = |alphabet, probabilities| {
	var $cumulative = 0.F64
	var $table = []
	for pair in List.map2(alphabet.to_utf8(), probabilities, |letter, chance| (letter, chance)) {
		$cumulative = $cumulative + pair.1
		$table = $table.append((pair.0, $cumulative))
	}
	$table
}

choose : List((U8, F64)), F64 -> U8
choose = |distribution, draw| {
	var $low = 0.U64
	var $high = distribution.len() - 1
	while $low < $high {
		mid = ($low + $high) // 2
		if draw < (distribution.get(mid) ?? crash "Invalid index").1 {
			$high = mid
		} else {
			$low = mid + 1
		}
	}
	(distribution.get($low) ?? crash "Empty distribution").0
}

iub = lookup("acgtBDHKMNRSVWY", [0.27, 0.12, 0.12, 0.27, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02])

homo = lookup("acgt", [0.3029549426680, 0.1979883004921, 0.1975473066391, 0.3015094502008])

emit! = |count, seed, distribution| {
	repeated = distribution.is_empty()
	repeat_bytes = alu.to_utf8()
	var $seed = seed
	var $buffer = List.with_capacity(65600)
	for offset in U64.until(0, count) {
		letter = if repeated {
			repeat_bytes.get(offset % repeat_bytes.len())?
		} else {
			$seed = ($seed * 3877 + 29573) % 139968
			choose(distribution, $seed.to_f64() / 139968.F64)
		}
		$buffer = $buffer.append(letter)
		if (offset + 1) % 60 == 0 or offset + 1 == count {
			$buffer = $buffer.append(10.U8)
			if $buffer.len() >= 65536 {
				Stdout.write_bytes!($buffer)?
				$buffer = List.with_capacity(65600)
			}
		}
	}
	Stdout.write_bytes!($buffer)?
	Ok($seed)
}

main! = |args| {
	n = U64.from_str(OsStr.display(args.first()?))?
	Stdout.write!(">ONE Homo sapiens alu\n")?
	_ = emit!(2 * n, 42.U64, [])?
	Stdout.write!(">TWO IUB ambiguity codes\n")?
	seed = emit!(3 * n, 42.U64, iub)?
	Stdout.write!(">THREE Homo sapiens frequency\n")?
	_ = emit!(5 * n, seed, homo)?
	Ok({})
}
