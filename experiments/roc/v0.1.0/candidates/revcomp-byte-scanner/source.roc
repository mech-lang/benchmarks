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
	var $active = False
	var $header = []
	var $bases = []
	var $line_start = True
	var $in_header = False
	var $comment = False
	for byte in raw {
		if byte == 10 or byte == 13 {
			$line_start = True
			$in_header = False
			$comment = False
		} else if $line_start {
			$line_start = False
			if byte == 62 {
				if $active {
					emit_record!($header, $bases)?
				}
				$active = True
				$header = [byte]
				$bases = []
				$in_header = True
			} else if byte == 59 {
				$comment = True
			} else if $active {
				$bases = $bases.append(byte)
			}
		} else if $in_header {
			$header = $header.append(byte)
		} else if $active and !$comment {
			$bases = $bases.append(byte)
		}
	}
	if $active {
		emit_record!($header, $bases)
	} else {
		Ok({})
	}
}
