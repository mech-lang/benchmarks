app [main!] {
	pf: platform "../../.build/platform/main.roc",
	re: "../../vendor/roc-regex/package-dfa/main.roc",
}
import pf.Stdin
import pf.Stdout
import re.Dfa

compile = |text| Dfa.unwrap(Dfa.compile(text))

cleaner = compile(">.*\n|\n")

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
].map(|text| (text, compile(text)))

replacements = [
	("tHa[Nt]", "<4>"),
	("aND|caN|Ha[DS]|WaS", "<3>"),
	("a[NSt]|BY", "<2>"),
	("<[^>]*>", "|"),
	("\\|[^|][^|]*\\|", "-"),
].map(|pair| (compile(pair.0), pair.1.to_utf8()))

main! = |_args| {
	raw = Stdin.read_to_end!()?
	cleaned = Dfa.replace_all(cleaner, raw, [])
	rows = patterns.map(|pair| "${pair.0} ${Dfa.find_all(pair.1, cleaned).len().to_str()}\n")
	replaced = replacements.fold(cleaned, |bytes, pair| Dfa.replace_all(pair.0, bytes, pair.1))
	output = Str.join_with(rows, "")
	Stdout.write!("${output}\n${raw.len().to_str()}\n${cleaned.len().to_str()}\n${replaced.len().to_str()}\n")
}
