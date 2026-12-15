# Failed variants

Each two-bit mutant is run in full-width mode. The values below are
reproduced by [pilot.py](pilot.py).

| Lost operation | Pattern | Text | Exact | Mutant |
| --- | --- | --- | ---: | ---: |
| Addition carry-in | aab | a | 2 | 3 |
| Positive shift between limbs | aaa | aaaa | 1 | 0 |
| Negative shift between limbs | aaa | aa | 1 | 2 |
| Top +1 injection | a | aa | 1 | 0 |
| Selecting the final valid bit instead of the physical high bit | a | a | 0 | 1 |

In the last row the mutant reads the physical high bit. Suppressing the
arithmetic carry cannot be justified merely by retaining the shift carry.
A negative incoming delta must also influence Xh. The equivalence theorem
identifies one way to encode that dependency. Generic banding already
appears in the implementations surveyed in [LITERATURE](LITERATURE.md).
