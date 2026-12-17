# Measurement contract

Record the exact source revision or the PR commit containing the runner, runtime,
machine class, seed or generator, parameters, clock, repetitions, dispersion and
command. Save summaries only. For a third-party input give the public URL, revision,
license and hash. Never commit solver files, local paths or account identifiers.

Separate discovery from evaluation. Freeze the comparator and its tuning on
development instances, then use held-out families. Keep setup, conversion and
indexing inside end-to-end time. Use separate runs for diagnostic instrumentation.
For a minimization of time, report baseline / candidate per paired instance. A
geometric mean across a declared set of positive ratios cannot establish a
per-family improvement. Keep timeouts visible. Check answers independently,
including rejected inputs, before timing.
