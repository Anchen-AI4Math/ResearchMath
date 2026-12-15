# Rejected shortcuts

* A call on size 1 can cost 100 while size 2 costs 1. Bounding every call of size at most 2 by T(2) fails. Use the maximum over permitted inputs or prove monotonicity. The spike example in Reduction.lean checks this.
* Unequal row lengths invalidate the distance identity because both list recursions stop at the shorter input. The checked counterexample uses [true] and []. Vectors carries the missing invariant.
* The encoding of true collides with false at zero bits and reads as −1 at one signed bit. Machine.lean checks both and the two-bit correction.
* The nine-step program halts. Concatenating copies does not implement iteration. A callable, relocatable fragment needs a continuation, a frame and explicit data movement.
* Calling a size-N solver whose time saving depends on the dimension constant does not give a uniform saving for all CNFs. Materializing N rows may already exceed the entire positive address range of an O(log k)-bit source machine.
