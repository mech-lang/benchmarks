app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument = |args| U64.from_str(OsStr.display(List.first(args)?))

fixed9 = |value| {
	scaled = F64.round_to_u64_try(value * 1000000000.F64).ok_or(0)
	fraction = (scaled % 1000000000).to_str()
	"${(scaled // 1000000000).to_str()}.${Str.repeat("0", 9 - fraction.count_utf8_bytes())}${fraction}"
}

coefficient : U64, U64 -> F64
coefficient = |i, j| 1 / (((i + j) * (i + j + 1) // 2) + i + 1).to_f64()

multiply = |values, entry| List.from_iter(
	U64.until(0, values.len()).map(|i| values.fold_with_index(0.F64, |sum, value, j| sum + entry(i, j) * value)),
)

times_a = |x| multiply(x, coefficient)

times_at = |x| multiply(x, |i, j| coefficient(j, i))

ata = |x| times_at(times_a(x))

dot = |x, y| List.map2(x, y, F64.times).sum()

main! = |args| {
	n = argument(args)?
	var $u = List.repeat(1.F64, n)
	var $v = []
	for _ in U64.until(0, 10) {
		$v = ata($u)
		$u = ata($v)
	}
	Stdout.write!("${fixed9(F64.sqrt(dot($u, $v) / dot($v, $v)))}\n")
}
