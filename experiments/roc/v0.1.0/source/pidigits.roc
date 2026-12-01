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

compare = |a, b| if a < b {
	Before
} else if a > b {
	After
} else {
	Same
}

Big : { negative : Bool, digits : List(U64) }

base = 4294967296.U64

trim_digits = |digits| {
	if digits.is_empty() {
		digits
	} else {
		if get(digits, digits.len() - 1) == 0 {
			trim_digits(digits.drop_last(1))
		} else {
			digits
		}
	}
}

big : Bool, List(U64) -> Big
big = |negative, digits| {
	normalized = trim_digits(digits)
	{ negative: negative and !normalized.is_empty(), digits: normalized }
}

natural : U64 -> Big
natural = |value| {
	if value == 0 {
		big(False, [])
	} else {
		if value < base {
			big(False, [value])
		} else {
			big(False, [value % base, value // base])
		}
	}
}

compare_digits = |a, b, remaining| {
	if remaining == 0 {
		Same
	} else {
		index = remaining - 1
		order = compare(get(a, index), get(b, index))
		if order == Same {
			compare_digits(a, b, index)
		} else {
			order
		}
	}
}

compare_abs = |a, b| {
	order = compare(List.len(a), List.len(b))
	if order == Same {
		compare_digits(a, b, List.len(a))
	} else {
		order
	}
}

add_digits = |a, b, index, carry, output| {
	length = U64.max(List.len(a), List.len(b))
	if index >= length {
		if carry == 0 {
			output
		} else {
			output.append(carry)
		}
	} else {
		av = List.get(a, index).ok_or(0)
		bv = List.get(b, index).ok_or(0)
		sum = av + bv + carry
		add_digits(a, b, index + 1, sum // base, output.append(sum % base))
	}
}

add_abs = |a, b| add_digits(a, b, 0, 0, List.with_capacity(U64.max(List.len(a), List.len(b)) + 1))

subtract_digits = |a, b, index, borrow, output| {
	if index >= List.len(a) {
		trim_digits(output)
	} else {
		av = get(a, index)
		bv = List.get(b, index).ok_or(0) + borrow
		digit = if av < bv {
			av + base - bv
		} else {
			av - bv
		}
		next_borrow = if av < bv {
			1.U64
		} else {
			0.U64
		}
		subtract_digits(a, b, index + 1, next_borrow, output.append(digit))
	}
}

subtract_abs = |a, b| subtract_digits(a, b, 0, 0, List.with_capacity(List.len(a)))

big_add : Big, Big -> Big
big_add = |a, b| {
	if a.negative == b.negative {
		big(a.negative, add_abs(a.digits, b.digits))
	} else {
		match compare_abs(a.digits, b.digits) {
			Before => big(b.negative, subtract_abs(b.digits, a.digits))
			_ => big(a.negative, subtract_abs(a.digits, b.digits))
		}
	}
}

big_sub = |a, b| big_add(a, big(!b.negative, b.digits))

multiply_digits = |digits, factor, index, carry, output| {
	if index >= List.len(digits) {
		if carry == 0 {
			output
		} else {
			multiply_digits(digits, factor, index, carry // base.to_u128(), output.append((carry % base.to_u128()).to_u64_wrap()))
		}
	} else {
		product = get(digits, index).to_u128() * factor.to_u128() + carry
		digit = (product % base.to_u128()).to_u64_wrap()
		multiply_digits(digits, factor, index + 1, product // base.to_u128(), output.append(digit))
	}
}

big_mul : Big, U64 -> Big
big_mul = |a, factor| big(a.negative, multiply_digits(a.digits, factor, 0, 0.U128, List.with_capacity(a.digits.len() + 2)))

bit_length = |digits| {
	if List.is_empty(digits) {
		0.U64
	} else {
		top = get(digits, List.len(digits) - 1)
		(List.len(digits) - 1) * 32 + 64 - U64.count_leading_zero_bits(top).to_u64()
	}
}

shift_bits = |digits, bits| {
	scale = U64.shl_wrap(1, (bits % 32).to_u8_wrap())
	multiplied = big_mul(big(False, digits), scale)
	List.repeat(0.U64, bits // 32).concat(multiplied.digits)
}

power_bit = |bits| List.repeat(0.U64, bits // 32).append(U64.shl_wrap(1, (bits % 32).to_u8_wrap()))

divide_abs = |remainder, divisor, quotient| {
	if compare_abs(remainder, divisor) == Before {
		(quotient, remainder)
	} else {
		difference = bit_length(remainder) - bit_length(divisor)
		candidate = shift_bits(divisor, difference)
		bits = if compare_abs(candidate, remainder) == After {
			difference - 1
		} else {
			difference
		}
		scaled = if bits == difference {
			candidate
		} else {
			shift_bits(divisor, bits)
		}
		next = subtract_abs(remainder, scaled)
		updated = add_abs(quotient, power_bit(bits))
		divide_abs(next, divisor, updated)
	}
}

big_floor : Big, Big -> Big
big_floor = |a, b| {
	if b.digits.is_empty() {
		crash "Division by zero"
	} else {
		(quotient, remainder) = divide_abs(a.digits, b.digits, [])
		negative = a.negative != b.negative
		rounded = if negative and !remainder.is_empty() {
			add_abs(quotient, [1.U64])
		} else {
			quotient
		}
		big(negative, rounded)
	}
}

extract = |factor, q, r, t| big_floor(big_add(big_mul(q, factor), r), t)

spigot = |n, produced, k, q, r, t, pending, rows| {
	if produced == n {
		Str.join_with(rows, "")
	} else {
		first = extract(3, q, r, t)
		second = extract(4, q, r, t)
		if first == second {
			digit = first.digits.first().ok_or(0)
			count = produced + 1
			line = pending.concat(digit.to_str())
			complete = count % 10 == 0 or count == n
			next_rows = if complete {
				padding = Str.repeat(" ", 10 - line.count_utf8_bytes())
				rows.append("${line}${padding}\t:${count.to_str()}\n")
			} else {
				rows
			}
			next_pending = if complete {
				""
			} else {
				line
			}
			next_r = big_mul(big_sub(r, big_mul(t, digit)), 10)
			next_q = big_mul(q, 10)
			spigot(n, count, k, next_q, next_r, t, next_pending, next_rows)
		} else {
			next_k = k + 1
			multiplier = 2 * next_k + 1
			next_r = big_mul(big_add(r, big_mul(q, 2)), multiplier)
			next_q = big_mul(q, next_k)
			next_t = big_mul(t, multiplier)
			spigot(n, produced, next_k, next_q, next_r, next_t, pending, rows)
		}
	}
}

main! = |args| Stdout.write!(spigot(argument(args), 0.U64, 0.U64, natural(1), natural(0), natural(1), "", []))
