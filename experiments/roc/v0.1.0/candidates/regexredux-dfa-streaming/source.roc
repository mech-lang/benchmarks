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

# These fixed benchmark patterns cannot match an empty string.
count_matches = |pattern, input| {
	var $rest = input
	var $count = 0.U64
	var $done = False
	while !$done {
		match Dfa.find(pattern, $rest) {
			Err(_) => {
				$done = True
			}
			Ok(span) => {
				if span.end == 0 {
					crash "Expected a nonempty regex match"
				}
				$count = $count + 1
				$rest = $rest.drop_first(span.end)
			}
		}
	}
	$count
}

# Bound the growing output buffer; keep every byte and every ordered substitution.
replace_matches = |pattern, input, replacement| {
	var $rest = input
	var $chunks = []
	var $buffer = List.with_capacity(65536)
	var $done = False
	while !$done {
		match Dfa.find(pattern, $rest) {
			Err(_) => {
				$buffer = $buffer.concat($rest)
				$done = True
			}
			Ok(span) => {
				if span.end == 0 {
					crash "Expected a nonempty regex match"
				}
				$buffer = $buffer.concat($rest.take_first(span.start)).concat(replacement)
				$rest = $rest.drop_first(span.end)
				if $buffer.len() >= 65536 {
					$chunks = $chunks.append($buffer)
					$buffer = List.with_capacity(65536)
				}
			}
		}
	}
	List.join($chunks.append($buffer))
}

main! = |_args| {
	raw = Stdin.read_to_end!()?
	cleaned = replace_matches(cleaner, raw, [])
	rows = patterns.map(|pair| "${pair.0} ${count_matches(pair.1, cleaned).to_str()}\n")
	replaced = replacements.fold(cleaned, |bytes, pair| replace_matches(pair.0, bytes, pair.1))
	output = Str.join_with(rows, "")
	Stdout.write!("${output}\n${raw.len().to_str()}\n${cleaned.len().to_str()}\n${replaced.len().to_str()}\n")
}
