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

coefficient : U64, U64 -> F64
coefficient = |i, j| 1 / (((i + j) * (i + j + 1) // 2) + i + 1).to_f64()

multiply : Bool, U64, List(F64) -> List(F64)
multiply = |transposed, n, values| {
	List.from_iter(U64.until(0, n)).map(
		|i| {
			values.fold_with_index(
				0.F64,
				|total, value, j| {
					a = if transposed {
						coefficient(j, i)
					} else {
						coefficient(i, j)
					}
					total + a * value
				},
			)
		},
	)
}

ata = |n, values| multiply(True, n, multiply(False, n, values))

power = |remaining, n, u, v| {
	if remaining == 0 {
		(u, v)
	} else {
		v1 = ata(n, u)
		u1 = ata(n, v1)
		power(remaining - 1, n, u1, v1)
	}
}

main! = |args| {
	n = argument(args)
	(u, v) = power(10, n, List.repeat(1.F64, n), List.repeat(0.F64, n))
	uv = List.map2(u, v, F64.times).sum()
	vv = v.map(|x| x * x).sum()
	Stdout.write!("${fixed(F64.sqrt(uv / vv), 9)}\n")
}
