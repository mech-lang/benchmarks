app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument : List(OsStr) -> U64
argument = |args| match args.get(0) {
	Ok(arg) => match U64.from_str(OsStr.display(arg)) {
		Ok(n) => n
		Err(_) => crash "Expected a nonnegative integer argument"
	}
	Err(_) => crash "Missing workload size"
}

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

vector_fannkuch = |n| {
	var $permutation = identity
	var $counts = identity
	var $rank = n
	var $checksum = 0.I64
	var $maximum = 0.I64
	var $sign = 1.I64
	var $done = False
	while !$done {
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
	"${$checksum.to_str()}\nPfannkuchen(${n.to_str()}) = ${$maximum.to_str()}\n"
}

main! = |args| {
	n = argument(args)
	output = if n <= 16 {
		vector_fannkuch(n)
	} else {
		enumerate(n, List.from_iter(U64.until(0, n)), List.repeat(0.U64, n), n, 0.U64, 0.I64, 0.I64)
	}
	Stdout.write!(output)
}
