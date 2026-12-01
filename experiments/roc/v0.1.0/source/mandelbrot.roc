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

inside : U64, F64, F64, F64, F64 -> U8
inside = |remaining, cr, ci, zr, zi| {
	if zr * zr + zi * zi > 4 {
		0
	} else {
		if remaining == 0 {
			1
		} else {
			inside(remaining - 1, cr, ci, zr * zr - zi * zi + cr, 2 * zr * zi + ci)
		}
	}
}

byte = |n, row, x, bit, packed| {
	if bit == 8 {
		packed
	} else {
		value = if x + bit < n {
			inside(50, 2 * (x + bit).to_f64() / n.to_f64() - 1.5, 2 * row.to_f64() / n.to_f64() - 1, 0, 0)
		} else {
			0
		}
		byte(n, row, x, bit + 1, U8.shl_wrap(packed, 1) + value)
	}
}

row_bytes = |n, row, x, bytes| {
	if x >= n {
		bytes
	} else {
		row_bytes(n, row, x + 8, bytes.append(byte(n, row, x, 0.U64, 0.U8)))
	}
}

rows! = |n, row| {
	if row >= n {
		Ok({})
	} else {
		Stdout.write_bytes!(row_bytes(n, row, 0, List.with_capacity((n + 7) // 8)))?
		rows!(n, row + 1)
	}
}

main! = |args| {
	n = argument(args)
	Stdout.write!("P4\n${n.to_str()} ${n.to_str()}\n")?
	rows!(n, 0)
}
