app [main!] { pf: platform "../.build/basic-cli-src/platform/main.roc" }

import pf.NativeRegex
import pf.Stdout

regex_error = |InvalidPattern(message)| InvalidPattern(message)

main! = |_args| {
	bytes = [255.U8, 65, 65, 65]
	count = NativeRegex.count!("AA", bytes).map_err(regex_error)?
	same = NativeRegex.replace_all!("Z", bytes, [36]).map_err(regex_error)?
	literal = NativeRegex.replace_all!("A+", same, "$1".to_utf8()).map_err(regex_error)?
	inserted = NativeRegex.replace_all!("^", literal, [33]).map_err(regex_error)?
	bad_count = match NativeRegex.count!("[", bytes) {
		Err(InvalidPattern(message)) => message != ""
		Ok(_) => False
	}
	bad_replace = match NativeRegex.replace_all!("(", bytes, []) {
		Err(InvalidPattern(message)) => message != ""
		Ok(_) => False
	}
	if count == 1 and same == bytes and inserted == [33, 255, 36, 49] and bad_count and bad_replace {
		Stdout.line!("ok")
	} else {
		Err(Exit(1))
	}
}
