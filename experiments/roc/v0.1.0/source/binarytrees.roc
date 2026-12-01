app [main!] { pf: platform "../.build/platform/main.roc" }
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

Tree := [Node(U64, Box(Tree), Box(Tree)), Empty]

build : U64, U64 -> Box(Tree)
build = |depth, identity| {
	if depth == 0 {
		Box.box(Node(identity, Box.box(Empty), Box.box(Empty)))
	} else {
		Box.box(Node(identity, build(depth - 1, identity * 2), build(depth - 1, identity * 2 + 1)))
	}
}

check : Box(Tree) -> U64
check = |tree| match Box.unbox(tree) {
	Empty => 0.U64
	Node(_, left, right) => 1 + check(left) + check(right)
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
	maximum = U64.max(6, argument(args))
	stretch = check(build(maximum + 1, 1))
	long_lived = build(maximum, 1)
	rows = depths(4, maximum, "")
	retained = check(long_lived)
	Stdout.write!("stretch tree of depth ${(maximum + 1).to_str()}\t check: ${stretch.to_str()}\n${rows}long lived tree of depth ${maximum.to_str()}\t check: ${retained.to_str()}\n")
}
