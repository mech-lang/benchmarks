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

steps = |remaining, items| {
	a = get(items, 0)
	am = a.mass
	var $ax = a.x
	var $ay = a.y
	var $az = a.z
	var $avx = a.vx
	var $avy = a.vy
	var $avz = a.vz
	b = get(items, 1)
	bm = b.mass
	var $bx = b.x
	var $by = b.y
	var $bz = b.z
	var $bvx = b.vx
	var $bvy = b.vy
	var $bvz = b.vz
	c = get(items, 2)
	cm = c.mass
	var $cx = c.x
	var $cy = c.y
	var $cz = c.z
	var $cvx = c.vx
	var $cvy = c.vy
	var $cvz = c.vz
	d = get(items, 3)
	dm = d.mass
	var $dx = d.x
	var $dy = d.y
	var $dz = d.z
	var $dvx = d.vx
	var $dvy = d.vy
	var $dvz = d.vz
	e = get(items, 4)
	em = e.mass
	var $ex = e.x
	var $ey = e.y
	var $ez = e.z
	var $evx = e.vx
	var $evy = e.vy
	var $evz = e.vz
	var $left = remaining
	while $left > 0 {
		ab_x = $ax - $bx
		ab_y = $ay - $by
		ab_z = $az - $bz
		ab_square = ab_x * ab_x + ab_y * ab_y + ab_z * ab_z
		ab_magnitude = 0.01 / (ab_square * F64.sqrt(ab_square))
		$avx = $avx - ab_x * bm * ab_magnitude
		$avy = $avy - ab_y * bm * ab_magnitude
		$avz = $avz - ab_z * bm * ab_magnitude
		$bvx = $bvx + ab_x * am * ab_magnitude
		$bvy = $bvy + ab_y * am * ab_magnitude
		$bvz = $bvz + ab_z * am * ab_magnitude
		ac_x = $ax - $cx
		ac_y = $ay - $cy
		ac_z = $az - $cz
		ac_square = ac_x * ac_x + ac_y * ac_y + ac_z * ac_z
		ac_magnitude = 0.01 / (ac_square * F64.sqrt(ac_square))
		$avx = $avx - ac_x * cm * ac_magnitude
		$avy = $avy - ac_y * cm * ac_magnitude
		$avz = $avz - ac_z * cm * ac_magnitude
		$cvx = $cvx + ac_x * am * ac_magnitude
		$cvy = $cvy + ac_y * am * ac_magnitude
		$cvz = $cvz + ac_z * am * ac_magnitude
		ad_x = $ax - $dx
		ad_y = $ay - $dy
		ad_z = $az - $dz
		ad_square = ad_x * ad_x + ad_y * ad_y + ad_z * ad_z
		ad_magnitude = 0.01 / (ad_square * F64.sqrt(ad_square))
		$avx = $avx - ad_x * dm * ad_magnitude
		$avy = $avy - ad_y * dm * ad_magnitude
		$avz = $avz - ad_z * dm * ad_magnitude
		$dvx = $dvx + ad_x * am * ad_magnitude
		$dvy = $dvy + ad_y * am * ad_magnitude
		$dvz = $dvz + ad_z * am * ad_magnitude
		ae_x = $ax - $ex
		ae_y = $ay - $ey
		ae_z = $az - $ez
		ae_square = ae_x * ae_x + ae_y * ae_y + ae_z * ae_z
		ae_magnitude = 0.01 / (ae_square * F64.sqrt(ae_square))
		$avx = $avx - ae_x * em * ae_magnitude
		$avy = $avy - ae_y * em * ae_magnitude
		$avz = $avz - ae_z * em * ae_magnitude
		$evx = $evx + ae_x * am * ae_magnitude
		$evy = $evy + ae_y * am * ae_magnitude
		$evz = $evz + ae_z * am * ae_magnitude
		bc_x = $bx - $cx
		bc_y = $by - $cy
		bc_z = $bz - $cz
		bc_square = bc_x * bc_x + bc_y * bc_y + bc_z * bc_z
		bc_magnitude = 0.01 / (bc_square * F64.sqrt(bc_square))
		$bvx = $bvx - bc_x * cm * bc_magnitude
		$bvy = $bvy - bc_y * cm * bc_magnitude
		$bvz = $bvz - bc_z * cm * bc_magnitude
		$cvx = $cvx + bc_x * bm * bc_magnitude
		$cvy = $cvy + bc_y * bm * bc_magnitude
		$cvz = $cvz + bc_z * bm * bc_magnitude
		bd_x = $bx - $dx
		bd_y = $by - $dy
		bd_z = $bz - $dz
		bd_square = bd_x * bd_x + bd_y * bd_y + bd_z * bd_z
		bd_magnitude = 0.01 / (bd_square * F64.sqrt(bd_square))
		$bvx = $bvx - bd_x * dm * bd_magnitude
		$bvy = $bvy - bd_y * dm * bd_magnitude
		$bvz = $bvz - bd_z * dm * bd_magnitude
		$dvx = $dvx + bd_x * bm * bd_magnitude
		$dvy = $dvy + bd_y * bm * bd_magnitude
		$dvz = $dvz + bd_z * bm * bd_magnitude
		be_x = $bx - $ex
		be_y = $by - $ey
		be_z = $bz - $ez
		be_square = be_x * be_x + be_y * be_y + be_z * be_z
		be_magnitude = 0.01 / (be_square * F64.sqrt(be_square))
		$bvx = $bvx - be_x * em * be_magnitude
		$bvy = $bvy - be_y * em * be_magnitude
		$bvz = $bvz - be_z * em * be_magnitude
		$evx = $evx + be_x * bm * be_magnitude
		$evy = $evy + be_y * bm * be_magnitude
		$evz = $evz + be_z * bm * be_magnitude
		cd_x = $cx - $dx
		cd_y = $cy - $dy
		cd_z = $cz - $dz
		cd_square = cd_x * cd_x + cd_y * cd_y + cd_z * cd_z
		cd_magnitude = 0.01 / (cd_square * F64.sqrt(cd_square))
		$cvx = $cvx - cd_x * dm * cd_magnitude
		$cvy = $cvy - cd_y * dm * cd_magnitude
		$cvz = $cvz - cd_z * dm * cd_magnitude
		$dvx = $dvx + cd_x * cm * cd_magnitude
		$dvy = $dvy + cd_y * cm * cd_magnitude
		$dvz = $dvz + cd_z * cm * cd_magnitude
		ce_x = $cx - $ex
		ce_y = $cy - $ey
		ce_z = $cz - $ez
		ce_square = ce_x * ce_x + ce_y * ce_y + ce_z * ce_z
		ce_magnitude = 0.01 / (ce_square * F64.sqrt(ce_square))
		$cvx = $cvx - ce_x * em * ce_magnitude
		$cvy = $cvy - ce_y * em * ce_magnitude
		$cvz = $cvz - ce_z * em * ce_magnitude
		$evx = $evx + ce_x * cm * ce_magnitude
		$evy = $evy + ce_y * cm * ce_magnitude
		$evz = $evz + ce_z * cm * ce_magnitude
		de_x = $dx - $ex
		de_y = $dy - $ey
		de_z = $dz - $ez
		de_square = de_x * de_x + de_y * de_y + de_z * de_z
		de_magnitude = 0.01 / (de_square * F64.sqrt(de_square))
		$dvx = $dvx - de_x * em * de_magnitude
		$dvy = $dvy - de_y * em * de_magnitude
		$dvz = $dvz - de_z * em * de_magnitude
		$evx = $evx + de_x * dm * de_magnitude
		$evy = $evy + de_y * dm * de_magnitude
		$evz = $evz + de_z * dm * de_magnitude
		$ax = $ax + 0.01 * $avx
		$ay = $ay + 0.01 * $avy
		$az = $az + 0.01 * $avz
		$bx = $bx + 0.01 * $bvx
		$by = $by + 0.01 * $bvy
		$bz = $bz + 0.01 * $bvz
		$cx = $cx + 0.01 * $cvx
		$cy = $cy + 0.01 * $cvy
		$cz = $cz + 0.01 * $cvz
		$dx = $dx + 0.01 * $dvx
		$dy = $dy + 0.01 * $dvy
		$dz = $dz + 0.01 * $dvz
		$ex = $ex + 0.01 * $evx
		$ey = $ey + 0.01 * $evy
		$ez = $ez + 0.01 * $evz
		$left = $left - 1
	}
	[
		{ ..a, x: $ax, y: $ay, z: $az, vx: $avx, vy: $avy, vz: $avz },
		{ ..b, x: $bx, y: $by, z: $bz, vx: $bvx, vy: $bvy, vz: $bvz },
		{ ..c, x: $cx, y: $cy, z: $cz, vx: $cvx, vy: $cvy, vz: $cvz },
		{ ..d, x: $dx, y: $dy, z: $dz, vx: $dvx, vy: $dvy, vz: $dvz },
		{ ..e, x: $ex, y: $ey, z: $ez, vx: $evx, vy: $evy, vz: $evz },
	]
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
