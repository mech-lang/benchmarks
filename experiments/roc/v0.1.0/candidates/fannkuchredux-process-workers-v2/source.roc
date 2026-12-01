app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Cmd
import pf.Env
import pf.Path
import pf.OsStr
get = |items, index| match items.get(index) {
	Ok(value) => value
	Err(_) => crash "Index out of bounds"
}

set = |items, index, value| match items.set(index, value) {
	Ok(updated) => updated
	Err(_) => crash "Index out of bounds"
}

reverse_prefix = |items, first, last| {
	if first >= last {
		items
	} else {
		swapped = match items.swap(first, last) {
			Ok(updated) => updated
			Err(_) => crash "Invalid prefix"
		}
		reverse_prefix(swapped, first + 1, last - 1)
	}
}

flips = |items, total| {
	if List.is_empty(items) {
		total
	} else {
		first = get(items, 0)
		if first == 0 {
			total
		} else {
			flips(reverse_prefix(items, 0, first), total + 1)
		}
	}
}

rotate = |items, first, i, rank| {
	if i == rank {
		set(items, rank, first)
	} else {
		value = get(items, i + 1)
		rotate(set(items, i, value), first, i + 1, rank)
	}
}

prepare = |rank, counts| {
	if rank <= 1 {
		counts
	} else {
		prepare(rank - 1, set(counts, rank - 1, rank))
	}
}

next = |n, rank, items, counts| {
	if rank >= n {
		Finished
	} else {
		first = get(items, 0)
		rotated = rotate(items, first, 0, rank)
		remaining = get(counts, rank) - 1
		updated = set(counts, rank, remaining)
		if remaining > 0 {
			Next(rotated, updated, rank)
		} else {
			next(n, rank + 1, rotated, updated)
		}
	}
}

enumerate = |n, items, counts, rank, index, checksum, maximum| {
	prepared = prepare(rank, counts)
	current : I64
	current = flips(items, 0)
	total = checksum + (
		if U64.is_even(index) {
			current
		} else {
			-current
		}
	)
	largest = I64.max(maximum, current)
	match next(n, 1, items, prepared) {
		Finished => "${total.to_str()}\nPfannkuchen(${n.to_str()}) = ${largest.to_str()}\n"
		Next(perm, cs, r) => enumerate(n, perm, cs, r, index + 1, total, largest)
	}
}

identity = U8x16.from_list(List.from_iter(U8.until(0, 16))).ok_or(U8x16.splat(0))

reverse_masks = List.from_iter(U64.until(0, 16)).map(
	|last|
		U8x16.from_list(
			List.from_iter(U64.until(0, 16)).map(
				|i| (
					if i <= last {
						last - i
					} else {
						i
					}
				).to_u8_wrap(),
			),
		).ok_or(identity),
)

rotate_masks = List.from_iter(U64.until(0, 16)).map(
	|last|
		U8x16.from_list(
			List.from_iter(U64.until(0, 16)).map(
				|i| (
					if i < last {
						i + 1
					} else if i == last {
						0
					} else {
						i
					}
				).to_u8_wrap(),
			),
		).ok_or(identity),
)

factorials = List.from_iter(U64.until(1, 21)).fold([1.U64], |values, k| values.append(values.last().ok_or(1) * k))

vector_fannkuch = |n, first, limit| {
	var $permutation = identity
	var $counts = identity
	var $position = first
	var $digit = n
	while $digit > 1 {
		$digit = $digit - 1
		factor = get(factorials, $digit)
		rotation = $position // factor
		$position = $position % factor
		$counts = $counts.with_lane($digit, ($digit + 1 - rotation).to_u8_wrap())
		for _ in U64.until(0, rotation) {
			$permutation = $permutation.table_lookup(get(rotate_masks, $digit))
		}
	}
	var $rank = 1.U64
	var $remaining = limit - first
	var $checksum = 0.I64
	var $maximum = 0.I64
	var $sign = if U64.is_even(first) {
		1.I64
	} else {
		-1.I64
	}
	var $done = False
	while !$done and $remaining > 0 {
		while $rank > 1 {
			$counts = $counts.with_lane($rank - 1, $rank.to_u8_wrap())
			$rank = $rank - 1
		}
		var $flipped = $permutation
		var $flips = 0.I64
		while $flipped.get_lane(0) != 0 {
			last = $flipped.get_lane(0).to_u64()
			$flipped = $flipped.table_lookup(get(reverse_masks, last))
			$flips = $flips + 1
		}
		$checksum = $checksum + $sign * $flips
		$maximum = I64.max($maximum, $flips)
		$sign = -$sign
		$remaining = $remaining - 1
		var $carry = True
		while $carry {
			if $rank >= n {
				$done = True
				$carry = False
			} else {
				$permutation = $permutation.table_lookup(get(rotate_masks, $rank))
				remaining = $counts.get_lane($rank) - 1
				$counts = $counts.with_lane($rank, remaining)
				if remaining > 0 {
					$carry = False
				} else {
					$rank = $rank + 1
				}
			}
		}
	}
	($checksum, $maximum)
}

parse = |args, index| U64.from_str(OsStr.display(List.get(args, index)?))

main! = |args| {
	mode = args.first().map_ok(OsStr.display).ok_or("")
	if mode == "--worker" {
		(checksum, maximum) = vector_fannkuch(parse(args, 1)?, parse(args, 2)?, parse(args, 3)?)
		Stdout.write!("${checksum.to_str()} ${maximum.to_str()}\n")
	} else {
		interpreted = mode == "--interpreted-parent"
		n = parse(
			args,
			if interpreted {
				3
			} else {
				0
			},
		)?
		if n > 16 {
			Stdout.write!(enumerate(n, List.from_iter(U64.until(0, n)), List.repeat(0.U64, n), n, 0.U64, 0.I64, 0.I64))
		} else {
			executable = if interpreted {
				List.get(args, 1)?
			} else {
				Env.exe_path!()?.to_os_str()
			}
			prefix : List(OsStr)
			prefix = if interpreted {
				["run", "--opt=interpreter", "--no-cache", "--no-color", "--jobs=1", List.get(args, 2)?]
			} else {
				[]
			}
			total = get(factorials, n)
			workers = U64.min(7, total)
			children = List.from_iter(U64.until(0, workers)).fold_try!(
				[],
				|started, worker| {
					parts = [n, worker * total // workers, (worker + 1) * total // workers].map(|part| OsStr.from_str(part.to_str()))
					command_args = prefix.concat(["--worker"]).concat(parts)
					child = Cmd.new(executable).args(command_args).stdin(Null).stdout(Capture).stderr(Capture).manage_tree(True).spawn!()?
					Ok(started.append(child))
				},
			)?
			(checksum, maximum) = children.fold_try!(
				(0.I64, 0.I64),
				|state, child| {
					output = child.wait!()?.require_success()?.stdout_utf8()?
					fields = output.trim().split_on(" ")
					sum = I64.from_str(List.get(fields, 0)?)?
					largest = I64.from_str(List.get(fields, 1)?)?
					Ok((state.0 + sum, I64.max(state.1, largest)))
				},
			)?
			Stdout.write!("${checksum.to_str()}\nPfannkuchen(${n.to_str()}) = ${maximum.to_str()}\n")
		}
	}
}
