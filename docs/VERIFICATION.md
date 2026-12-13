# Reproduction and trust boundaries

Use Python 3.11+, Git and elan. Start from a reviewed Git commit, in a
disposable checkout. Check the Mathlib SHA and inherited pins against the
upstream lock. Do not run untrusted elaborators on machines with secrets.

1. For routine builds run `lake exe cache get` once and `lake build`.
2. For project replay use `python scripts/verify.py --cold --cache`.
   This removes only .lake/build and disables Lake artifact reuse during
   the run. Mathlib and its dependencies can come from official caches.
   To rebuild dependencies from source use a fresh checkout with no package
   build outputs, set MATHLIB_NO_CACHE_ON_UPDATE=1 and LAKE_NO_CACHE=1,
   disable LAKE_ARTIFACT_CACHE and omit --cache. Budget this separately.
3. The policy scan is a lint. Lean compiles all modules and the API examples.
   The audit walks declarations by owning module in the imported environment,
   including generated declarations, and fails on any nonstandard axiom.
   logs/targets lists named noninternal ResearchMath theorems. Lean exports
   their proof closures, then leanchecker --from-export replays these in an
   empty kernel and Nanoda independently checks the same JSONL with a strict
   allowlist. A printer diagnostic alone is distinct from type checking.
   Review statements and modeling separately. No external solver is trusted.
4. Verify the consumer with `python scripts/consumer.py` on a committed tree.
   CI uses the PR head SHA over HTTPS, resolves a fresh Git dependency and
   shares only preexisting third-party packages on the disposable runner.
   The consumer has no direct Mathlib requirement.
5. To stage a release run `python scripts/verify.py --cold --pack`.
   Linux uses Lake's archive name. Windows uses quiet bsdtar and compares
   every member to the cold build. The workflow attaches Linux artifacts
   only to an already published release after verifying tag identity.
   Lake looks up the default platform filename within the release.
   Use immutable tags containing the Lean version and commit. Check the
   corresponding build info, platform, commit, lock digests and SHA256.
   Never infer availability from a configured workflow.

## Index protocol

Run `python scripts/verify.py --index` to regenerate, then review the diff.
The regular verification command requires exact equality. Add a short
editorial note for each new public theorem in scripts/index.py and link
the method and example. The audit supplies pretty-printed Lean types,
module, direct constants of type and proof, and transitive axioms.
module_sha256 is the LF-normalized source hash. editorial.introduced records
the introducing Git commit, independent of the current working branch.
Generated equation and constructor lemmas are audited but excluded from
the curated search surface. Upgrade PRs fail closed when Lean output changes.

```sh
python scripts/index.py 联合 --module Joint
python scripts/index.py --type feasible --method Separation
python scripts/index.py coverage --method Cover
```
