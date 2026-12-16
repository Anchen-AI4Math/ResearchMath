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
