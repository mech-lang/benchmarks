app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Stdin
translations = Dict.from_list(List.map2("ACGTUMRWSYKVHDBN".to_utf8(), "TGCAAKYWSRMBDHVN".to_utf8(), |key, value| (key, value)))

complement : U8 -> U8
complement = |byte| match translations.get(byte.bitwise_and(223)) {
	Ok(value) => value
	Err(_) => crash "Invalid IUPAC byte: ${byte.to_str()}"
}

emit_record! = |header, bases| {
	Stdout.write_bytes!(header.append(10.U8))?
	for block in bases.rev().map(complement).chunks_of(60 * 1024) {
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
