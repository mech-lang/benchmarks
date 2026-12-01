app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Stdin
translations = Dict.from_list(List.map2("ACGTUMRWSYKVHDBN".to_utf8(), "TGCAAKYWSRMBDHVN".to_utf8(), |key, value| (key, value)))

complement : U8 -> U8
complement = |byte| match translations.get(byte.bitwise_and(223)) {
	Ok(value) => value
	Err(_) => crash "Invalid IUPAC byte: ${byte.to_str()}"
}

complement_table = |start| {
	letters = List.from_iter(U8.until(start, start + 16).map(|byte| translations.get(byte).ok_or(0.U8)))
	U8x16.from_list(letters) ?? crash "Expected a 16-byte translation table"
}

lower_letters = complement_table(64.U8)

upper_letters = complement_table(80.U8)

reverse_complement = |bases| {
	var $end = bases.len()
	var $result = List.with_capacity($end)
	while $end >= 16 {
		$end = $end - 16
		source = U8x16.load(bases, $end) ?? crash "Invalid block range"
		reversed = source.reverse_lanes()
		upper = reversed.bitwise_and(U8x16.splat(223))
		left = lower_letters.table_lookup(upper.minus_wrap(U8x16.splat(64)))
		right = upper_letters.table_lookup(upper.minus_wrap(U8x16.splat(80)))
		translated = left.bitwise_or(right)
		if translated.eq_lanes(U8x16.splat(0)).any_lanes_set() {
			for byte in reversed.to_list() {
				$result = $result.append(complement(byte))
			}
		} else {
			$result = translated.append_to($result)
		}
	}
	for byte in bases.take_first($end).iter_rev() {
		$result = $result.append(complement(byte))
	}
	$result
}

emit_record! = |header, bases| {
	Stdout.write_bytes!(header.append(10.U8))?
	for block in reverse_complement(bases).chunks_of(60 * 1024) {
		lines = block.chunks_of(60)
		Stdout.write_bytes!(lines.join_map(|line| line.append(10.U8)))?
	}
	Ok({})
}

main! = |_args| {
	var $header = []
	var $bases = []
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
					if !$header.is_empty() {
						emit_record!($header, $bases)?
					}
					$header = line
					$bases = []
				}
				[59, ..] => {}
				_ => if !$header.is_empty() {
					$bases = $bases.concat(line)
				}
			}
		}
		$tail = $tail.concat(parts.last().ok_or([]))
	}
	if !$header.is_empty() {
		emit_record!($header, $bases)?
	}
	Ok({})
}
