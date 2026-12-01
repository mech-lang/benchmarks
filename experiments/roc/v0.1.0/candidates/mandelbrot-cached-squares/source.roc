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

inside : F64, F64 -> U8
inside = |cr, ci| {
	var $zr = 0.F64
	var $zi = 0.F64
	var $rr = 0.F64
	var $ii = 0.F64
	var $remaining = 50.U64
	while $remaining > 0 and $rr + $ii <= 4 {
		$zi = 2 * $zr * $zi + ci
		$zr = $rr - $ii + cr
		$rr = $zr * $zr
		$ii = $zi * $zi
		$remaining = $remaining - 1
	}
	if $rr + $ii <= 4 {
		1
	} else {
		0
	}
}

main! = |args| {
	n = argument(args)
	coordinates = List.from_iter(U64.until(0, n)).map(|x| 2 * x.to_f64() / n.to_f64() - 1.5)
	Stdout.write!("P4\n${n.to_str()} ${n.to_str()}\n")?
	for y in U64.until(0, n) {
		ci = 2 * y.to_f64() / n.to_f64() - 1
		var $row = List.with_capacity((n + 7) // 8)
		var $byte = 0.U8
		var $bits = 0.U8
		for cr in coordinates {
			$byte = $byte.shl_wrap(1) + inside(cr, ci)
			$bits = $bits + 1
			if $bits == 8 {
				$row = $row.append($byte)
				$byte = 0
				$bits = 0
			}
		}
		if $bits > 0 {
			$row = $row.append($byte.shl_wrap(8 - $bits))
		}
		Stdout.write_bytes!($row)?
	}
	Ok({})
}
