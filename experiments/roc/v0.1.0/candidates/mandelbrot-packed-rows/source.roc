app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument = |args| U64.from_str(OsStr.display(List.first(args)?))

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

main! = |args| {
	n = argument(args)?
	groups = List.from_iter(U64.until(0, n).map(|x| 2 * x.to_f64() / n.to_f64() - 1.5)).chunks_of(8)
	Stdout.write!("P4\n${n.to_str()} ${n.to_str()}\n")?
	for y in U64.until(0, n) {
		imaginary = 2 * y.to_f64() / n.to_f64() - 1
		row = groups.map(
			|group| {
				byte = group.fold(0.U8, |bits, x| bits.shl_wrap(1) + inside(50, x, imaginary, 0, 0))
				byte.shl_wrap((8 - group.len()).to_u8_wrap())
			},
		)
		Stdout.write_bytes!(row)?
	}
	Ok({})
}
