# CompactLRAT · Failures and limits

* **Fewer records do not guarantee faster validation.** On prime65537, the
  number of deletion records fell from 2,362 to 2 and the same 272,309
  hints still had to be processed. Total median time increased from 95.891
  to 178.172 ms. The Python pass pays for parsing and serialization. A
  high initial CNF count also makes the peak constraint comparatively loose.
* **Fewer records do not ensure a smaller file than the raw proof.** The
  six-vertex example used 699 LF bytes before trimming and 740 after
  batching. Compare to raw output even when the trimmed proof shrinks.
* **RAT counterexample.** With the sole clause (¬x), delete it and add (x).
  The pivot x now has no opposite candidates. Delaying the deletion creates
  the resolvent ⊥, which is not RUP against the satisfiable singleton (¬x).
  Thus delaying an unreferenced deletion can break a RAT step. The filter
  excludes negative and empty hint lists.
* **Build portability.** The original C tool requires POSIX resource headers
  missing in MinGW. Disable its resource reporting on Windows and measure
  externally. An initial four-case smoke test also exposed different line
  endings. The recorded six-case run normalizes byte counts to LF.
* The empirical sample consists of short ASCII certificates. Timings include
  Windows launch noise. No large archive, real RSS, public competition-wide
  generalization or reduction in Lean checking time has been established.
