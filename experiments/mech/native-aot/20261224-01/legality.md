# Why the native transformations preserve the program

These arguments cover the changes since the [previous native measurements](../20261223-08/README.md). They assume the ordinary typed control IR, the documented arena and callback contracts, and correct machine primitives. They are reviewable arguments with regression tests. They do not constitute a machine-checked proof of the compiler or a proof that a submitted program solves the task.

## Checked scalars and branch selection

The [emitter](https://github.com/mech-lang/mech/blob/b65a5c4230ac59c4ca4122a96ca37c4176a45390/hosts/gpu/src/control/compiler.rs) attaches an unsigned maximum to a value only when it follows from a literal, a successful guard, its representation, or a transfer over bounded inputs. A join needs a bound valid on every incoming path. Loop invariants include both entry and backedge. Widening a growing bound to the type maximum or unknown prevents a short observed run from becoming a trip-count assumption. A skipped loop body cannot supply facts at exit.

For nonnegative integers bounded by A and B, the sum is at most A+B and the product at most A·B. Only a successful checked bound permits removal of the corresponding overflow test. When a sum is split into constants and dynamic terms, every original split has already passed that proof. Each regrouped partial sum is a subset of the same nonnegative terms and cannot be larger. Unproved children remain checked in source order. A narrow zero comparison is equivalent only when all discarded bits are known zero. For a nonnegative signed addend, signed addition overflows exactly when its wrapped result is smaller than the left operand. For subtraction the inequality reverses. Other signed cases retain the ordinary checks.

For an exhaustive two-arm match returning unsigned literals, the scrutinee and first condition are evaluated once before selection. The two constants cannot have effects or fail. The selected value is bounded by their maximum. Other arms use ordinary branch control flow. Combining two nonzero tests with a bitwise OR is valid after both inputs have been evaluated because a bit in either input survives the OR. Error blocks can be shared only for the same status.

## Comparison counts and ordered output

A vector comparison uses the same predicate on each original operand pair. An all-ones mask is −1, so subtracting the mask adds one exactly when that comparison is true. A false mask adds zero. Unused lanes contribute zero. The emitter bounds a group at 64 terms and keeps incompatible predicates scalar. Only the integer indicators are accumulated together. Floating-point comparisons keep their original operands, including the result of each source division. Any earlier arithmetic guards still run.

For a finite pure scan with a proved recurrence T(s) = (a·s+b) mod m, composing two affine maps gives another affine map modulo m. The compiler checks every source intermediate over the permitted state range and computes T raised to the block length by composition. The bounded modulus makes composition fit in 64 bits. If the state is the correct sequential state at one block's start, the composed map gives exactly the next block's seed. Induction from the actual initial state gives every block boundary. Each callback still computes every step and output byte.

The runtime assigns disjoint slices using the starting column and row width. Formatting inserts the same separators as the sequential stream. The writer publishes slices in source order and stops before the first failing block. No later output is committed, and the final state is taken from the last successful callback. Unproved recurrences, unsuitable sizes or out-of-range seeds keep the sequential path. The [ordered output changes](https://github.com/mech-lang/mech/commit/58d6fe20dc) preserve the required floating-point work in FASTA.

## Packed indicator counts and byte projections

The [loop lowering](https://github.com/mech-lang/mech/commit/e8b87eb462) admits two to eight distinct initially zero counters. Each update adds exactly one indicator of a nonzero unsigned state input, independently proved to lie in 0 through 127. Every such input fits one byte. Adding 127 produces a value in 127 through 254, whose high bit equals the indicator. No carry crosses a byte boundary. After t steps every count is at most t. Before each of the first 255 steps the maximum is 254, so adding the indicators cannot carry either.

The loop tests the source predicate at each head. Only an exact disjunction over the packed inputs may use the combined test. Otherwise the counts are unpacked for the predicate. The ordinary step still computes all other fields and guards. Early exit restores every field. Exhausting the 255-step allowance transfers the unpacked state to the ordinary checked loop at its next head. This proves equality by induction for any trip count, including zero and counts larger than a byte.

For a checked reversal of the first x+1 elements of p, the first result is p[x] in zero-based notation. If x is the known lane k of a vector t, that value also equals lane k of a shuffle of p by t. The equality must hold at entry and after one step under that invariant. The checked addition and length guard still precede the operation. Other lanes retain the full reversal. Biasing the address of a constant table by one row for a proved x+1 changes only the address computation. Unproved cases use the original operations.

## Exact arithmetic on large integers

The [integer runtime](https://github.com/mech-lang/mech/commit/7d80716854) can store one nonaliasing destination as f·x+y. It owns snapshots of the operands. Adding the unchanged original x increments f when it fits. Mutation invalidates that equality witness. Other additions accumulate in y, and unhandled reads materialize the exact integer. Generation checks on immutable handles, alias checks, and division errors remain in force.

For x,y ≥ 0 and d > 0 choose a common positive scale S. Let X, Y and D be the floors of x/S, y/S and d/S. With L = f·X+Y and U = L+f+1, the exact scaled numerator is in [L,U) and d/S is in [D,D+1). Hence q = floor(L/(D+1)) is a lower bound on the integer quotient. If U ≤ (q+1)·D then the exact quotient is strictly below q+1. Its floor is exactly q. Any inconclusive bound, unsuitable sign, unavailable limb reduction or arithmetic overflow falls back to full precision.

## Records, initialization and scheduling

The [record planner](https://github.com/mech-lang/mech/blob/b65a5c4230ac59c4ca4122a96ca37c4176a45390/hosts/gpu/src/control/record_batch.rs) admits only closed same-layout groups with known field values and prior references. Each distinct allocation still receives a separate row. A shared binding retains its original identity. A batch capacity guard dominates every store. A compact reference is null or a one-based index no greater than the checked 32-bit capacity. For cursor c and row index i, a vector lane therefore stores exactly zero or c+i without wrap. Wide and unsupported layouts use the scalar path.

At cursor zero there are no readable rows. A scalar allocation or group writes every field before advancing the cursor. The layout must match and the unsigned test handle−1 < cursor rejects null and unpublished rows. Frame exit shortens the live prefix and no reference can escape its region. These facts establish inductively that every readable field is initialized. On little-endian layouts a paired load splits into its original low and high fields. An odd tail uses a single field load, so it never reads padding. The [arena change](https://github.com/mech-lang/mech/commit/b65a5c4230) removes only redundant initialization before the first write. It retains the reservation and budget.

An [ordered reduction](https://github.com/mech-lang/mech/commit/e268dbad23) still divides the source range at the same boundaries. An atomic ticket assigns each range exactly once. Jobs have immutable captures and private result storage. Results occupy the original range indices and the caller checks statuses and folds values in source order after each bounded window joins. Checked prefixes and the first reported failure are unchanged.

## Separate source change

[Binary Trees](source/binarytrees.mec) expands one more fixed construction level. Level5 calls Level4 twice and allocates the parent, exactly the old depth-five case. At depth four, expanding the recursive visit gives 15 internal additions of one and 16 leaf predicates. The grouping reads all 31 nodes through their actual parent handles. Every handle is valid by induction on successful construction, each row is immutable, and the sum is at most 31. The order of independent reads is therefore immaterial. This argument applies to the source's complete trees only. The compiler has no rule that assumes a particular tree shape.

The new grain divides the iteration interval into more disjoint ranges. Each iteration still allocates, traverses and retires its own tree. For maximum depth m ≤ 21 and per-depth work d, the sum is below 2^(m−d+4)·2^(d+1) = 2^(m+5). Even adding every depth stays within u64. The stretch and long-lived trees retain their original lifetimes. Grain affects scheduling and allocation pressure, which are measured separately from the compiler change.

## Checks

[Control tests](https://github.com/mech-lang/mech/tree/b65a5c4230ac59c4ca4122a96ca37c4176a45390/hosts/gpu/tests) cover zero trips, 254–256 steps, continuation after exhaustion, errors on either side of a boundary, out-of-range permutations, signed and unsigned limits, null and shared handles, capacity, odd records and frame reuse. [Runtime tests](https://github.com/mech-lang/mech/tree/b65a5c4230ac59c4ca4122a96ca37c4176a45390/hosts/gpu/src/control) compare certified quotients against full precision, check mutation and aliasing, and exercise ordered failures. The [process observations](runs.json) independently record the bounded corpus and the digests of all full outputs.
