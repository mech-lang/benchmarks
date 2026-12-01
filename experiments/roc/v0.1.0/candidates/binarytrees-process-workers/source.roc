app [main!] { pf: platform "../../.build/platform/main.roc" }
import pf.Stdout
import pf.Stderr
import pf.Cmd
import pf.Env
import pf.Path
import pf.OsStr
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

depth_line = |depth, maximum| {
	iterations = U64.pow(2, maximum - depth + 4)
	total = temporary(iterations, depth, 0)
	"${iterations.to_str()}\t trees of depth ${depth.to_str()}\t check: ${total.to_str()}\n"
}

parse = |args, index| U64.from_str(OsStr.display(List.get(args, index)?))

main! = |args| {
	mode = args.first().map_ok(OsStr.display).ok_or("")
	if mode == "--worker" {
		Stdout.write!(depth_line(parse(args, 1)?, parse(args, 2)?))
	} else {
		interpreted = mode == "--interpreted-parent"
		n = parse(
			args,
			if interpreted {
				3
			} else {
				0
			},
		)?
		maximum = U64.max(6, n)
		stretch = check(build(maximum + 1, 1))
		long_lived = build(maximum, 1)
		executable = if interpreted {
			List.get(args, 1)?
		} else {
			Env.exe_path!()?.to_os_str()
		}
		prefix : List(OsStr)
		prefix = if interpreted {
			["run", "--opt=interpreter", "--no-cache", "--no-color", "--jobs=1", List.get(args, 2)?]
		} else {
			[]
		}
		levels = List.from_iter(U64.until(4, maximum + 1)).keep_if(U64.is_even)
		children = levels.fold_try!(
			[],
			|started, depth| {
				parts = [depth, maximum].map(|part| OsStr.from_str(part.to_str()))
				child = Cmd.new(executable).args(prefix.concat(["--worker"]).concat(parts)).stdin(Null).stdout(Capture).stderr(Capture).manage_tree(True).spawn!()?
				Ok(started.append(child))
			},
		)?
		Stdout.write!("stretch tree of depth ${(maximum + 1).to_str()}\t check: ${stretch.to_str()}\n")?
		for child in children {
			output = child.wait!()?.require_success()?
			Stderr.write_bytes!(output.stderr_bytes)?
			Stdout.write_bytes!(output.stdout_bytes)?
		}
		retained = check(long_lived)
		Stdout.write!("long lived tree of depth ${maximum.to_str()}\t check: ${retained.to_str()}\n")
	}
}
