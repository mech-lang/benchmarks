app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument = |args| U64.from_str(OsStr.display(List.first(args)?))

main! = |args| {
	n = argument(args)?
	var $p = List.from_iter(U64.until(0, n))
	var $counts = List.repeat(0.U64, n)
	var $rank = n
	var $checksum = 0.I64
	var $maximum = 0.I64
	var $sign = 1.I64
	var $done = False
	while !$done {
		while $rank > 1 {
			$counts = $counts.set($rank - 1, $rank)?
			$rank = $rank - 1
		}
		var $current = $p
		var $flips = 0.I64
		while $current.first().ok_or(0) > 0 {
			width = $current.first()? + 1
			$current = $current.take_first(width).rev().concat($current.drop_first(width))
			$flips = $flips + 1
		}
		$checksum = $checksum + $sign * $flips
		$maximum = I64.max($maximum, $flips)
		$sign = -$sign
		var $carry = True
		while $carry and $rank < n {
			first = $p.first()?
			$p = $p.sublist({ start: 1, len: $rank }).append(first).concat($p.drop_first($rank + 1))
			remaining = $counts.get($rank)? - 1
			$counts = $counts.set($rank, remaining)?
			$carry = remaining == 0
			if $carry {
				$rank = $rank + 1
			}
		}
		$done = $rank >= n
	}
	Stdout.write!("${$checksum.to_str()}\nPfannkuchen(${n.to_str()}) = ${$maximum.to_str()}\n")
}
