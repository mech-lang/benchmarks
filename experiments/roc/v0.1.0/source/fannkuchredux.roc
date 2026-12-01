app [main!] { pf: platform "../.build/platform/main.roc" }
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

main! = |args| {
	n = argument(args)
	output = enumerate(n, List.from_iter(U64.until(0, n)), List.repeat(0.U64, n), n, 0.U64, 0.I64, 0.I64)
	Stdout.write!(output)
}
