app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Stdin
complement : U8 -> U8
complement = |byte| match byte {
	65 | 97 => 84
	84 | 116 | 85 | 117 => 65
	67 | 99 => 71
	71 | 103 => 67
	77 | 109 => 75
	82 | 114 => 89
	87 | 119 => 87
	83 | 115 => 83
	89 | 121 => 82
	75 | 107 => 77
	86 | 118 => 66
	72 | 104 => 68
	68 | 100 => 72
	66 | 98 => 86
	78 | 110 => 78
	_ => crash "Invalid IUPAC byte: ${byte.to_str()}"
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
