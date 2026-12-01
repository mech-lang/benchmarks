app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Cmd
import pf.Env
import pf.OsStr
import pf.Path
get = |items, index| match items.get(index) {
	Ok(value) => value
	Err(_) => crash "Index out of bounds"
}

fixed : F64, U64 -> Str
fixed = |value, places| {
	factor = U64.pow(10, places)
	scaled = F64.round_to_u64_try(F64.abs(value) * factor.to_f64()).ok_or(0)
	whole = scaled // factor
	digits = (scaled % factor).to_str()
	padding = Str.repeat("0", places - digits.count_utf8_bytes())
	sign = if value < 0 {
		"-"
	} else {
		""
	}
	"${sign}${whole.to_str()}.${padding}${digits}"
}

compare = |a, b| if a < b {
	Before
} else if a > b {
	After
} else {
	Same
}
import pf.Stdin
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
	var $key = 0.U64
	var $table = Dict.empty()
	var $index = 0.U64
	for byte in bytes {
		$key = U64.bitwise_and($key * 4 + byte.to_u64(), mask)
		if $index + 1 >= width {
			$table = $table.update($key, |previous| Ok(previous.ok_or(0) + 1))
		}
		$index = $index + 1
	}
	$table
}

frequencies = |width, bytes| {
	entries = counts(width, bytes).to_list()
	sorted = entries.sort_with(
		|a, b| {
			(ka, ca) = a
			(kb, cb) = b
			if ca == cb {
				compare(ka, kb)
			} else {
				compare(cb, ca)
			}
		},
	)
	denominator = (
		if bytes.len() + 1 >= width {
			bytes.len() + 1 - width
		} else {
			0.U64
		}
	).to_f64()
	rows = sorted.map(
		|pair| {
			(key, total) = pair
			"${decode(width, key, [])} ${fixed(100 * total.to_f64() / denominator, 3)}\n"
		},
	)
	Str.join_with(rows, "").concat("\n")
}

selected_bases : List(U8) -> List(U8)
selected_bases = |raw| {
	lines = raw.split_on(10.U8).join_map(|line| line.split_on(13.U8))
	(_, packed) = lines.fold(
		(Seeking, []),
		|state, line| {
			(mode, bases) = state
			first = line.first().ok_or(0.U8)
			if first == 62 {
				if mode == Seeking {
					is_three = line.take_first(6) == ">THREE".to_utf8() and (line.len() == 6 or line.get(6).ok_or(0) == 32 or line.get(6).ok_or(0) == 9)
					(
						if is_three {
							Active
						} else {
							Seeking
						},
						bases,
					)
				} else {
					(Done, bases)
				}
			} else if mode == Active and first != 59 {
				(mode, bases.concat(line.map(|byte| code(byte).to_u8_wrap())))
			} else {
				state
			}
		},
	)
	packed
}

queries = ["GGT", "GGTA", "GGTATT", "GGTATTTTAATT", "GGTATTTTAATTTATAGT"]

worker! = |task, packed| {
	if task < 2 {
		Stdout.write!(frequencies(task + 1, packed))
	} else {
		query = get(queries, task - 2)
		total = counts(query.count_utf8_bytes(), packed).get(encode(query)).ok_or(0)
		Stdout.write!("${total.to_str()}\t${query}\n")
	}
}

main! = |args| {
	mode = args.first().map_ok(OsStr.display).ok_or("")
	if mode == "--worker" {
		task = U64.from_str(OsStr.display(get(args, 1)))?
		packed = Stdin.read_to_end!()?
		worker!(task, packed)
	} else {
		raw = Stdin.read_to_end!()?
		packed = selected_bases(raw)
		executable = if mode == "--interpreted-parent" {
			get(args, 1)
		} else {
			Env.exe_path!()?.to_os_str()
		}
		prefix : List(OsStr)
		prefix = if mode == "--interpreted-parent" {
			["run", "--opt=interpreter", "--no-cache", "--no-color", "--jobs=1", get(args, 2)]
		} else {
			[]
		}
		children = List.from_iter(U64.until(0, queries.len() + 2)).fold_try!(
			[],
			|started, task| {
				command_args = prefix.concat(["--worker", OsStr.from_str(task.to_str())])
				child = Cmd.new(executable).args(command_args).stdin(Bytes(packed)).stdout(Capture).stderr(Capture).manage_tree(True).spawn!()?
				Ok(started.append(child))
			},
		)?
		for child in children {
			output = child.wait!()?.require_success()?
			Stdout.write_bytes!(output.stdout_bytes)?
		}
		Ok({})
	}
}
