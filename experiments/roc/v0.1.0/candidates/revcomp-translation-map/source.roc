app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Stdin
translations = Dict.from_list(List.map2("ACGTUMRWSYKVHDBN".to_utf8(), "TGCAAKYWSRMBDHVN".to_utf8(), |key, value| (key, value)))

complement : U8 -> U8
complement = |byte| match translations.get(byte.bitwise_and(223)) {
	Ok(value) => value
	Err(_) => crash "Invalid IUPAC byte: ${byte.to_str()}"
}

wrapped! = |bytes, offset, buffer| {
	if offset >= bytes.len() {
		Stdout.write_bytes!(buffer)
	} else {
		take = U64.min(60, bytes.len() - offset)
		line_bytes = bytes.sublist({ start: offset, len: take })
		next = buffer.concat(line_bytes).append(10.U8)
		if next.len() >= 65536 {
			Stdout.write_bytes!(next)?
			wrapped!(bytes, offset + take, List.with_capacity(65600))
		} else {
			wrapped!(bytes, offset + take, next)
		}
	}
}

emit_record! = |header_bytes, bases| {
	Stdout.write_bytes!(header_bytes.append(10.U8))?
	sequence = bases.rev().map(complement)
	wrapped!(sequence, 0, List.with_capacity(65600))
}

main! = |_args| {
	raw = Stdin.read_to_end!()?
	lines = raw.split_on(10.U8).join_map(|line| line.split_on(13.U8))
	(final_header, final_bases) = lines.fold_try!(
		([], []),
		|state, line| {
			(header_bytes, bases) = state
			match line {
				[62, ..] => {
					if !header_bytes.is_empty() {
						emit_record!(header_bytes, bases)?
					}
					Ok((line, []))
				}
				[59, ..] => Ok(state)
				_ => Ok((
					header_bytes,
					if header_bytes.is_empty() {
						bases
					} else {
						bases.concat(line)
					},
				))
			}
		},
	)?
	if final_header.is_empty() {
		Ok({})
	} else {
		emit_record!(final_header, final_bases)
	}
}
