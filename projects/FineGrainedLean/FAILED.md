# Rejected shortcuts

* A call on size 1 can cost 100 while size 2 costs 1. Bounding every call of size at most 2 by T(2) fails. Use the maximum over permitted inputs or prove monotonicity. The spike example in Reduction.lean checks this.
* Unequal row lengths invalidate the distance identity because both list recursions stop at the shorter input. The checked counterexample uses [true] and []. Vectors carries the missing invariant.
* The encoding of true collides with false at zero bits and reads as −1 at one signed bit. Machine.lean checks both and the two-bit correction.
* The nine-step program halts. Concatenating copies does not implement iteration. A callable, relocatable fragment needs a continuation, a frame and explicit data movement.
* Calling a size-N solver whose time saving depends on the dimension constant does not give a uniform saving for all CNFs. Materializing N rows may already exceed the entire positive address range of an O(log k)-bit source machine.

## Second review · signed-address regression

For one pair (false,true) the last output bit must be 1 in cell 8. With
W=4 the output cursor at the final store represents −8. This overwrites a
scratch cell and leaves the intended cell at its initial 0. The program
still accepts. With W=5 the same cell contains 1. Both outcomes are checked
by `decide +kernel` in Encoder.lean. A width bound covering the bit values
alone is insufficient.

The two matrix dimensions cannot in general be recovered from L=nd alone.
The same two pairs (1,1),(0,0) give negative OV as a single row of dimension
two and positive OV as two rows of dimension one. Hence any future machine
interface must supply the shape separately or restrict shapes by construction.

## Third review · broken entry contracts

The concrete `probe` checks in [Link.lean](Link.lean) use W = 6, one
bit pair, indices zero and the same budget in each test.

* Two true bits should reject. With −1 at −9, changing the dimension
  from one to zero skips the body and falsely accepts.
* A false red bit and true blue bit should accept. Replacing −1 at −9
  by zero falsely rejects. The first trial used two true bits and
  incorrectly predicted a false acceptance. The patched exit at 27
  falls through to 28, which is already the consumer entry. The real
  failure is at 54, where the loop branch falls through to reject.

The `cross` checks read both row combinations (0,0) and (0,1) of
`twoRows` at W = 10. Distances 3 and 1 differ despite shared packing.
A consumer tied to matched indices would miss this distinction.

## Fourth review · implicit rejection and shape

* The one-instruction program that writes one to cell 1 rejects at
  step two by falling off the end. Simply appending accept changes its
  answer. This holds even if all explicit rejects have been replaced
  correctly, since there are none. An explicit stub plus clamping also
  handles jumps beyond the last valid PC.
* At $W=10$, $[2,1,1,1,0,1,2]$ records two rows of one bit per color.
  The second pair is orthogonal and the machine accepts in 116 steps.
  Replacing the trailing 2 by 1 makes the machine test only the first
  pair, rejecting within 92 steps. The adapter trusts the shape.
* A cost upper bound alone cannot replace exact timing in the return
  rule. A one-step accept followed by a one-step accepting continuation
  has halted after two steps. Substituting the valid upper bound two
  for its first step predicts timeout at that same budget.

The first two failures are exercised in [Return.lean](Return.lean).
The last is a paper counterexample.
