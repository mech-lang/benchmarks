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

solar : F64
solar = 4 * 3.141592653589793 * 3.141592653589793

body : F64, F64, F64, F64, F64, F64, F64 -> { x : F64, y : F64, z : F64, vx : F64, vy : F64, vz : F64, mass : F64 }
body = |x, y, z, vx, vy, vz, mass| {
	{ x, y, z, vx: vx * 365.24, vy: vy * 365.24, vz: vz * 365.24, mass: mass * solar }
}

bodies = [
	body(0, 0, 0, 0, 0, 0, 1),
	body(4.84143144246472090, -1.16032004402742839, -0.103622044471123109, 0.00166007664274403694, 0.00769901118419740425, -0.0000690460016972063023, 0.000954791938424326609),
	body(8.34336671824457987, 4.12479856412430479, -0.403523417114321381, -0.00276742510726862411, 0.00499852801234917238, 0.0000230417297573763929, 0.000285885980666130812),
	body(12.8943695621391310, -15.1111514016986312, -0.223307578892655734, 0.00296460137564761618, 0.00237847173959480950, -0.0000296589568540237556, 0.0000436624404335156298),
	body(15.3796971148509165, -25.9193146099879641, 0.179258772950371181, 0.00268067772490389322, 0.00162824170038242295, -0.0000951592254519715870, 0.0000515138902046611451),
]

offset = |items| {
	momentum = items.fold({ x: 0.F64, y: 0.F64, z: 0.F64 }, |p, b| { x: p.x + b.vx * b.mass, y: p.y + b.vy * b.mass, z: p.z + b.vz * b.mass })
	sun = get(items, 0)
	set(items, 0, { ..sun, vx: -momentum.x / solar, vy: -momentum.y / solar, vz: -momentum.z / solar })
}

interact = |a, b| {
	dx = a.x - b.x
	dy = a.y - b.y
	dz = a.z - b.z
	square = dx * dx + dy * dy + dz * dz
	magnitude = 0.01 / (square * F64.sqrt(square))
	aa = { ..a, vx: a.vx - dx * b.mass * magnitude, vy: a.vy - dy * b.mass * magnitude, vz: a.vz - dz * b.mass * magnitude }
	bb = { ..b, vx: b.vx + dx * a.mass * magnitude, vy: b.vy + dy * a.mass * magnitude, vz: b.vz + dz * a.mass * magnitude }
	(aa, bb)
}

move = |b| { ..b, x: b.x + 0.01 * b.vx, y: b.y + 0.01 * b.vy, z: b.z + 0.01 * b.vz }

steps = |remaining, items| {
	var $a = get(items, 0)
	var $b = get(items, 1)
	var $c = get(items, 2)
	var $d = get(items, 3)
	var $e = get(items, 4)
	var $left = remaining
	while $left > 0 {
		ab = interact($a, $b)
		$a = ab.0
		$b = ab.1
		ac = interact($a, $c)
		$a = ac.0
		$c = ac.1
		ad = interact($a, $d)
		$a = ad.0
		$d = ad.1
		ae = interact($a, $e)
		$a = ae.0
		$e = ae.1
		bc = interact($b, $c)
		$b = bc.0
		$c = bc.1
		bd = interact($b, $d)
		$b = bd.0
		$d = bd.1
		be = interact($b, $e)
		$b = be.0
		$e = be.1
		cd = interact($c, $d)
		$c = cd.0
		$d = cd.1
		ce = interact($c, $e)
		$c = ce.0
		$e = ce.1
		de = interact($d, $e)
		$d = de.0
		$e = de.1
		$a = move($a)
		$b = move($b)
		$c = move($c)
		$d = move($d)
		$e = move($e)
		$left = $left - 1
	}
	[$a, $b, $c, $d, $e]
}

energy = |items| {
	items.fold_with_index(
		0.F64,
		|total, a, i| {
			potential = items.drop_first(i + 1).fold(
				0.F64,
				|sum, b| {
					dx = a.x - b.x
					dy = a.y - b.y
					dz = a.z - b.z
					sum - a.mass * b.mass / F64.sqrt(dx * dx + dy * dy + dz * dz)
				},
			)
			total + 0.5 * a.mass * (a.vx * a.vx + a.vy * a.vy + a.vz * a.vz) + potential
		},
	)
}

main! = |args| {
	initial = offset(bodies)
	first = energy(initial)
	last = energy(steps(argument(args), initial))
	Stdout.write!("${fixed(first, 9)}\n${fixed(last, 9)}\n")
}
