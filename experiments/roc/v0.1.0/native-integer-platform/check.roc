app [main!] { pf: platform "../.build/gmp-basic-cli/platform/main.roc" }

import pf.BigInteger
import pf.Stdin
import pf.Stdout

parse! = |text| {
	parts = text.split_on(",")
	var $value = BigInteger.from_i64!(0)
	for word in parts.drop_first(1).rev() {
		digit = BigInteger.from_i64!(I64.from_str(word).ok_or(0))
		$value = BigInteger.add!(BigInteger.times_u64!($value, 4294967296), digit)
	}
	if parts.first().ok_or("") == "1" {
		BigInteger.subtract!(BigInteger.from_i64!(0), $value)
	} else {
		$value
	}
}

main! = |_args| {
	zero = BigInteger.from_i64!(0)
	one = BigInteger.from_i64!(1)
	match BigInteger.floor_div!(one, zero) {
		Ok(_) => crash "Expected division by zero to fail"
		Err(DivideByZero) => {}
	}
	raw = Stdin.read_to_end!()?
	for row in Str.from_utf8_lossy(raw).split_on("\n") {
		if row != "" {
			parts = row.split_on("|")
			a = parse!(parts.get(0)?)
			b = parse!(parts.get(1)?)
			factor = U64.from_str(parts.get(2)?)?
			quotient = BigInteger.floor_div!(a, b).map_err(|DivideByZero| DivideByZero)?
			if !BigInteger.equal!(BigInteger.add!(a, a), BigInteger.times_u64!(a, 2)) {
				crash "Adding aliased inputs should double the value"
			}
			values = [quotient, BigInteger.times_u64!(a, factor), BigInteger.add!(a, b), BigInteger.subtract!(a, b), BigInteger.multiply!(a, b)]
			var $fields = []
			for value in values {
				$fields = $fields.append(BigInteger.decimal!(value))
			}
			Stdout.line!(Str.join_with($fields, "|"))?
		}
	}
	Ok({})
}
