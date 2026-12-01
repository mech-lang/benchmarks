app [main!] { pf: platform "../../.build/gmp-basic-cli/platform/main.roc" }
import pf.BigInteger
import pf.OsStr
import pf.Stdout

extract! = |factor, q, r, t| {
	numerator = BigInteger.add!(BigInteger.times_u64!(q, factor), r)
	BigInteger.floor_div!(numerator, t).map_err(|DivideByZero| DivideByZero)
}

main! = |args| {
	n = U64.from_str(OsStr.display(args.first()?))?
	var $q = BigInteger.from_i64!(1)
	var $r = BigInteger.from_i64!(0)
	var $t = BigInteger.from_i64!(1)
	var $k = 0.U64
	var $count = 0.U64
	var $line = ""
	while $count < n {
		first = extract!(3, $q, $r, $t)?
		second = extract!(4, $q, $r, $t)?
		if BigInteger.equal!(first, second) {
			$count = $count + 1
			$line = $line.concat(BigInteger.decimal!(first))
			if $count % 10 == 0 or $count == n {
				padding = Str.repeat(" ", 10 - $line.count_utf8_bytes())
				Stdout.write!("${$line}${padding}\t:${$count.to_str()}\n")?
				$line = ""
			}
			$r = BigInteger.times_u64!(BigInteger.subtract!($r, BigInteger.multiply!($t, first)), 10)
			$q = BigInteger.times_u64!($q, 10)
		} else {
			$k = $k + 1
			multiplier = 2 * $k + 1
			$r = BigInteger.times_u64!(BigInteger.add!($r, BigInteger.times_u64!($q, 2)), multiplier)
			$q = BigInteger.times_u64!($q, $k)
			$t = BigInteger.times_u64!($t, multiplier)
		}
	}
	Ok({})
}
