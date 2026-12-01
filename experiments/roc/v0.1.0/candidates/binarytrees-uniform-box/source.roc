app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.OsStr
argument = |args| U64.from_str(OsStr.display(List.first(args)?))

Tree := [Leaf(U64), Node(Box(Tree), Box(Tree))]

build : U64, U64 -> Box(Tree)
build = |depth, identity| {
	if depth == 0 {
		Box.box(Leaf(identity))
	} else {
		Box.box(Node(build(depth - 1, identity * 2), build(depth - 1, identity * 2 + 1)))
	}
}

check : Box(Tree) -> U64
check = |tree| match Box.unbox(tree) {
	Leaf(_) => 1.U64
	Node(left, right) => 1 + check(left) + check(right)
}

temporary = |remaining, depth, total| {
	if remaining == 0 {
		total
	} else {
		temporary(remaining - 1, depth, total + check(build(depth, remaining)))
	}
}

depths = |depth, maximum, output| {
	if depth > maximum {
		output
	} else {
		iterations = U64.pow(2, maximum - depth + 4)
		total = temporary(iterations, depth, 0)
		line = "${iterations.to_str()}\t trees of depth ${depth.to_str()}\t check: ${total.to_str()}\n"
		depths(depth + 2, maximum, output.concat(line))
	}
}

main! = |args| {
	maximum = U64.max(6, argument(args)?)
	stretch = check(build(maximum + 1, 1))
	long_lived = build(maximum, 1)
	rows = depths(4, maximum, "")
	retained = check(long_lived)
	Stdout.write!("stretch tree of depth ${(maximum + 1).to_str()}\t check: ${stretch.to_str()}\n${rows}long lived tree of depth ${maximum.to_str()}\t check: ${retained.to_str()}\n")
}
