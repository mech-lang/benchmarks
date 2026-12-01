app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdin
import pf.Stdout

get = |values, index| values.get(index) ?? crash "Index out of bounds"

percent : U64, U64 -> Str
percent = |count, total| {
	scaled = F64.round_to_u64_try(100000.F64 * count.to_f64() / total.to_f64()).ok_or(0)
	frac = (scaled % 1000).to_str()
	"${(scaled // 1000).to_str()}.${Str.repeat("0", 3 - frac.count_utf8_bytes())}${frac}"
}

code : U8 -> U64
code = |byte| match byte {
	65 | 97 => 0
	67 | 99 => 1
	71 | 103 => 2
	84 | 116 => 3
	_ => crash "Invalid DNA byte"
}

encode = |text| text.to_utf8().fold(0.U64, |key, byte| key * 4 + code(byte))

decode = |width, key, bytes| {
	if width == 0 {
		Str.from_utf8_lossy(bytes.rev())
	} else {
		char = get([65.U8, 67, 71, 84], key % 4)
		decode(width - 1, key // 4, bytes.append(char))
	}
}

counts : U64, List(U8) -> Dict(U64, U64)
counts = |width, bytes| {
	mask = U64.pow(4, width) - 1
	(_, result) = bytes.fold_with_index(
		(0.U64, Dict.empty()),
		|state, byte, index| {
			(key, table) = state
			next_key = U64.bitwise_and(key * 4 + byte.to_u64(), mask)
			updated = if index + 1 >= width {
				table.update(next_key, |previous| Ok(previous.ok_or(0) + 1))
			} else {
				table
			}
			(next_key, updated)
		},
	)
	result
}

frequencies = |width, sequence| {
	entries = counts(width, sequence).to_list().sort_with(
		|a, b| match U64.order_relative_to(b.1, a.1) {
			Same => U64.order_relative_to(a.0, b.0)
			order => order
		},
	)
	total = entries.map(|entry| entry.1).sum()
	lines = entries.map(|entry| "${decode(width, entry.0, [])} ${percent(entry.1, total)}\n")
	Str.join_with(lines, "").concat("\n")
}

main! = |_args| {
	var $found = False
	var $active = False
	var $sequence = []
	var $tail = []
	var $eof = False
	while !$eof {
		chunk = match Stdin.bytes!() {
			Ok(data) => data
			Err(EndOfInput) => {
				$eof = True
				[10.U8]
			}
			Err(Interrupted) => return Err(Interrupted)
			Err(StdinErr(problem)) => return Err(StdinErr(problem))
		}
		parts = chunk.split_on(10.U8).join_map(|part| part.split_on(13.U8))
		for part in parts.drop_last(1) {
			line = $tail.concat(part)
			$tail = []
			match line {
				[62, ..] => {
					$active = !$found and line.take_first(6) == ">THREE".to_utf8() and (line.len() == 6 or [32.U8, 9].contains(line.get(6).ok_or(0)))
					$found = $found or $active
				}
				[59, ..] => {}
				_ => if $active {
					$sequence = $sequence.concat(line.map(|b| code(b).to_u8_wrap()))
				}
			}
		}
		$tail = $tail.concat(parts.last().ok_or([]))
	}
	for width in [1.U64, 2] {
		Stdout.write!(frequencies(width, $sequence))?
	}
	for query in ["GGT", "GGTA", "GGTATT", "GGTATTTTAATT", "GGTATTTTAATTTATAGT"] {
		count = counts(query.count_utf8_bytes(), $sequence).get(encode(query)).ok_or(0)
		Stdout.write!("${count.to_str()}\t${query}\n")?
	}
	Ok({})
}
