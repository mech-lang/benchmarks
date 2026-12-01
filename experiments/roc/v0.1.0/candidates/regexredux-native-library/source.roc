app [main!] { pf: platform "../../.build/basic-cli-src/platform/main.roc" }

import pf.NativeRegex
import pf.Stdin
import pf.Stdout

patterns = [
	"agggtaaa|tttaccct",
	"[cgt]gggtaaa|tttaccc[acg]",
	"a[act]ggtaaa|tttacc[agt]t",
	"ag[act]gtaaa|tttac[agt]ct",
	"agg[act]taaa|ttta[agt]cct",
	"aggg[acg]aaa|ttt[cgt]ccct",
	"agggt[cgt]aa|tt[acg]accct",
	"agggta[cgt]a|t[acg]taccct",
	"agggtaa[cgt]|[acg]ttaccct",
]

replacements = [
	("tHa[Nt]", "<4>"),
	("aND|caN|Ha[DS]|WaS", "<3>"),
	("a[NSt]|BY", "<2>"),
	("<[^>]*>", "|"),
	("\\|[^|][^|]*\\|", "-"),
]

regex_error = |InvalidPattern(message)| InvalidPattern(message)

main! = |_args| {
	raw = Stdin.read_to_end!()?
	cleaned = NativeRegex.replace_all!(">[^\n]*\n|\n", raw, []).map_err(regex_error)?
	for pattern in patterns {
		count = NativeRegex.count!(pattern, cleaned).map_err(regex_error)?
		Stdout.write!("${pattern} ${count.to_str()}\n")?
	}
	final = replacements.fold_try!(cleaned, |bytes, pair| NativeRegex.replace_all!(pair.0, bytes, pair.1.to_utf8())).map_err(regex_error)?
	Stdout.write!("\n${raw.len().to_str()}\n${cleaned.len().to_str()}\n${final.len().to_str()}\n")
}
