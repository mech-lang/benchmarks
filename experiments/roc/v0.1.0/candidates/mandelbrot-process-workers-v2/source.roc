app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Cmd
import pf.Env
import pf.Path
import pf.OsStr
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

render! = |n, first, last| {
	coordinates = List.from_iter(U64.until(0, n)).map(|x| 2 * x.to_f64() / n.to_f64() - 1.5)
	for y in U64.until(first, last) {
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

parse = |args, index| U64.from_str(OsStr.display(List.get(args, index)?))

main! = |args| {
	mode = args.first().map_ok(OsStr.display).ok_or("")
	if mode == "--worker" {
		render!(parse(args, 1)?, parse(args, 2)?, parse(args, 3)?)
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
		Stdout.write!("P4\n${n.to_str()} ${n.to_str()}\n")?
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
		workers = U64.min(7, n)
		children = List.from_iter(U64.until(0, workers)).fold_try!(
			[],
			|started, worker| {
				parts = [n, worker * n // workers, (worker + 1) * n // workers].map(|part| OsStr.from_str(part.to_str()))
				command_args = prefix.concat(["--worker"]).concat(parts)
				child = Cmd.new(executable).args(command_args).stdin(Null).stdout(Capture).stderr(Capture).output_limit(NoLimit).manage_tree(True).spawn!()?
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
