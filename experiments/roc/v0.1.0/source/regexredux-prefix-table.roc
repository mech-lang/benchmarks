app [main!] { pf: platform "../.build/platform/main.roc" }
import pf.Stdout
get = |items, index| match items.get(index) {
	Ok(value) => value
	Err(_) => crash "Index out of bounds"
}
import pf.Stdin
Pattern := [Literal(U8), Dot, Class(Bool, List(U8)), Sequence(List(Pattern)), Alternate(List(Pattern)), Repeat(Box(Pattern), U64, U64), Begin, End]

escaped = |byte| match byte {
	110 => 10.U8
	114 => 13.U8
	116 => 9.U8
	_ => byte
}

class_chars = |tokens, index, chars| {
	if index >= List.len(tokens) {
		crash "Unterminated character class"
	} else {
		value = get(tokens, index)
		if value == 93 {
			(chars, index + 1)
		} else {
			(byte, next) = if value == 92 {
				(escaped(get(tokens, index + 1)), index + 2)
			} else {
				(value, index + 1)
			}
			if next + 1 < List.len(tokens) and get(tokens, next) == 45 and get(tokens, next + 1) != 93 {
				last = get(tokens, next + 1)
				expanded = List.from_iter(U8.to(byte, last))
				class_chars(tokens, next + 2, List.concat(chars, expanded))
			} else {
				class_chars(tokens, next, List.append(chars, byte))
			}
		}
	}
}

parse_alt : List(U8), U64 -> (Pattern, U64)
parse_alt = |tokens, index| {
	(sequence, next) = parse_sequence(tokens, index, [])
	if next < List.len(tokens) and get(tokens, next) == 124 {
		(rest, after) = parse_alt(tokens, next + 1)
		(Alternate([sequence, rest]), after)
	} else {
		(sequence, next)
	}
}

parse_sequence : List(U8), U64, List(Pattern) -> (Pattern, U64)
parse_sequence = |tokens, index, parts| {
	if index >= List.len(tokens) {
		(Sequence(parts), index)
	} else {
		token = get(tokens, index)
		if token == 124 or token == 41 {
			(Sequence(parts), index)
		} else {
			(atom, next) = parse_atom(tokens, index)
			(piece, after) = if next < List.len(tokens) {
				match get(tokens, next) {
					42 => (Repeat(Box.box(atom), 0, 18446744073709551615.U64), next + 1)
					43 => (Repeat(Box.box(atom), 1, 18446744073709551615.U64), next + 1)
					63 => (Repeat(Box.box(atom), 0, 1), next + 1)
					_ => (atom, next)
				}
			} else {
				(atom, next)
			}
			parse_sequence(tokens, after, List.append(parts, piece))
		}
	}
}

parse_atom : List(U8), U64 -> (Pattern, U64)
parse_atom = |tokens, index| {
	token = get(tokens, index)
	match token {
		40 => {
			(group, next) = parse_alt(tokens, index + 1)
			if next >= List.len(tokens) or get(tokens, next) != 41 {
				crash "Unterminated group"
			} else {
				(group, next + 1)
			}
		}
		91 => {
			negated = index + 1 < List.len(tokens) and get(tokens, index + 1) == 94
			start = if negated {
				index + 2
			} else {
				index + 1
			}
			(chars, next) = class_chars(tokens, start, [])
			(Class(negated, chars), next)
		}
		92 => (Literal(escaped(get(tokens, index + 1))), index + 2)
		46 => (Dot, index + 1)
		94 => (Begin, index + 1)
		36 => (End, index + 1)
		_ => (Literal(token), index + 1)
	}
}

compile : Str -> Pattern
compile = |text| {
	tokens = Str.to_utf8(text)
	(pattern, index) = parse_alt(tokens, 0)
	if index != List.len(tokens) {
		crash "Unexpected regex token"
	} else {
		pattern
	}
}

fold_ascii = |byte| if byte >= 65 and byte <= 90 {
	byte + 32
} else {
	byte
}

same_byte = |a, b, insensitive| if insensitive {
	fold_ascii(a) == fold_ascii(b)
} else {
	a == b
}

atom_matches : Pattern, U8, Bool -> Bool
atom_matches = |pattern, byte, insensitive| match pattern {
	Literal(value) => same_byte(value, byte, insensitive)
	Dot => byte != 10
	Class(negated, chars) => negated != List.any(chars, |value| same_byte(value, byte, insensitive))
	_ => False
}

nullable : Pattern -> Bool
nullable = |pattern| match pattern {
	Sequence(parts) => List.all(parts, nullable)
	Alternate(parts) => List.any(parts, nullable)
	Repeat(piece, minimum, _) => minimum == 0 or nullable(Box.unbox(piece))
	Begin | End => True
	_ => False
}

sequence_starts = |parts, byte, insensitive| match parts {
	[] => True
	[head, .. as rest] => can_start(head, byte, insensitive) or (nullable(head) and sequence_starts(rest, byte, insensitive))
}

can_start : Pattern, U8, Bool -> Bool
can_start = |pattern, byte, insensitive| match pattern {
	Sequence(parts) => sequence_starts(parts, byte, insensitive)
	Alternate(parts) => List.any(parts, |p| can_start(p, byte, insensitive))
	Repeat(piece, minimum, _) => minimum == 0 or can_start(Box.unbox(piece), byte, insensitive)
	Begin | End => True
	_ => atom_matches(pattern, byte, insensitive)
}

match_sequence : List(Pattern), List(U8), U64, Bool -> List(U64)
match_sequence = |parts, input, position, insensitive| match parts {
	[] => [position]
	[piece, .. as rest] => {
		endings = match_pattern(piece, input, position, insensitive)
		List.join_map(endings, |next| match_sequence(rest, input, next, insensitive))
	}
}

match_repeat : Pattern, List(U8), U64, Bool, U64, U64, U64 -> List(U64)
match_repeat = |piece, input, position, insensitive, count, minimum, maximum| {
	current = if count >= minimum {
		[position]
	} else {
		[]
	}
	if count == maximum {
		current
	} else {
		endings = List.keep_if(match_pattern(piece, input, position, insensitive), |next| next > position)
		advanced = List.join_map(endings, |next| match_repeat(piece, input, next, insensitive, count + 1, minimum, maximum))
		List.concat(advanced, current)
	}
}

match_pattern : Pattern, List(U8), U64, Bool -> List(U64)
match_pattern = |pattern, input, position, insensitive| match pattern {
	Sequence(parts) => match_sequence(parts, input, position, insensitive)
	Alternate(parts) => List.join_map(parts, |piece| match_pattern(piece, input, position, insensitive))
	Repeat(piece, minimum, maximum) => match_repeat(Box.unbox(piece), input, position, insensitive, 0, minimum, maximum)
	Begin => if position == 0 {
		[position]
	} else {
		[]
	}
	End => if position == List.len(input) {
		[position]
	} else {
		[]
	}
	_ => {
		if position < List.len(input) and atom_matches(pattern, get(input, position), insensitive) {
			[position + 1]
		} else {
			[]
		}
	}
}

prepare_regex = |pattern, insensitive| {
	starts = List.from_iter(U64.until(0, 256)).map(|byte| can_start(pattern, byte.to_u8_wrap(), insensitive))
	{ pattern, starts, insensitive, at_end: nullable(pattern) }
}

find_compiled = |compiled, input, position| {
	if position > List.len(input) {
		NotFound
	} else {
		possible = if position == List.len(input) {
			compiled.at_end
		} else {
			List.get(compiled.starts, get(input, position).to_u64()).ok_or(False)
		}
		ends = if possible {
			match_pattern(compiled.pattern, input, position, compiled.insensitive)
		} else {
			[]
		}
		match List.first(ends) {
			Ok(last) => Found(position, last)
			Err(_) => if position == List.len(input) {
				NotFound
			} else {
				find_compiled(compiled, input, position + 1)
			}
		}
	}
}

count_compiled = |compiled, input, position, total| match find_compiled(compiled, input, position) {
	NotFound => total
	Found(first, last) => count_compiled(
		compiled,
		input,
		if first == last {
			last + 1
		} else {
			last
		},
		total + 1,
	)
}

count_matches = |pattern, input, position, insensitive, total| count_compiled(prepare_regex(pattern, insensitive), input, position, total)

replace_from = |compiled, input, replacement, position, output| {
	if position > List.len(input) {
		output
	} else {
		match find_compiled(compiled, input, position) {
			NotFound => List.concat(output, List.sublist(input, { start: position, len: List.len(input) - position }))
			Found(first, last) => {
				before = List.sublist(input, { start: position, len: first - position })
				joined = List.concat(List.concat(output, before), replacement)
				if first == last and last < List.len(input) {
					replace_from(compiled, input, replacement, last + 1, List.append(joined, get(input, last)))
				} else {
					replace_from(
						compiled,
						input,
						replacement,
						if first == last {
							last + 1
						} else {
							last
						},
						joined,
					)
				}
			}
		}
	}
}

replace_regex = |pattern, input, replacement| replace_from(prepare_regex(pattern, False), input, Str.to_utf8(replacement), 0, List.with_capacity(List.len(input)))

main! = |_args| {
	raw = Stdin.read_to_end!()?
	cleaned = replace_regex(compile(">.*\n|\n"), raw, "")
	patterns = [
		"agggtaaa|tttaccct",
		"[cgt]gggtaaa|tttaccc[acg]",
		"a[act]ggtaaa|tttacc[agt]t",
		"ag[act]gtaaa|tttac[agt]ct",
		"agg[act]taaa|ttta[agt]cct",
		"aggg[acg]aaa|ttt[cgt]ccct",
		"agggt[cgt]aa|tt[acg]accct",
		"agggta[cgt]a|t[acg]taccct",
		"agggtaa[cgt]|[acg]ttaccct",
	]
	rows = List.map(
		patterns,
		|text| {
			count = count_matches(compile(text), cleaned, 0, False, 0.U64)
			"${text} ${count.to_str()}\n"
		},
	)
	replacements = [("tHa[Nt]", "<4>"), ("aND|caN|Ha[DS]|WaS", "<3>"), ("a[NSt]|BY", "<2>"), ("<[^>]*>", "|"), ("\\|[^|][^|]*\\|", "-")]
	replaced = List.fold(
		replacements,
		cleaned,
		|bytes, pair| {
			(pattern, replacement) = pair
			replace_regex(compile(pattern), bytes, replacement)
		},
	)
	output = Str.join_with(rows, "")
	Stdout.write!("${output}\n${List.len(raw).to_str()}\n${List.len(cleaned).to_str()}\n${List.len(replaced).to_str()}\n")
}
