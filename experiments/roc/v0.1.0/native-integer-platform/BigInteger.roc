import Resource

## Immutable, signed arbitrary-precision integers computed by GNU MP.
BigInteger :: [].{
	from_i64! : I64 => Resource.BigInteger
	add! : Resource.BigInteger, Resource.BigInteger => Resource.BigInteger
	subtract! : Resource.BigInteger, Resource.BigInteger => Resource.BigInteger
	multiply! : Resource.BigInteger, Resource.BigInteger => Resource.BigInteger
	times_u64! : Resource.BigInteger, U64 => Resource.BigInteger
	floor_div! : Resource.BigInteger, Resource.BigInteger => Try(Resource.BigInteger, [DivideByZero])
	equal! : Resource.BigInteger, Resource.BigInteger => Bool
	decimal! : Resource.BigInteger => Str
}
