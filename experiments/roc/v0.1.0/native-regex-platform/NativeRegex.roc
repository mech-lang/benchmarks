## Byte regular expressions backed by the Rust regex library.
NativeRegex :: [].{
	count! : Str, List(U8) => Try(U64, [InvalidPattern(Str)])
	replace_all! : Str, List(U8), List(U8) => Try(List(U8), [InvalidPattern(Str)])
}
