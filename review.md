# Provider-Native Three-Lens Review & Verification Evidence (`v1.0.0`)

This preprint is an informal AI-assisted mathematical manuscript with executable pure-Python checks. Agent review is **not** independent human peer review, Lean formalization, or global novelty certification. **Ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.**

## Review Panel & Final Verdicts

Following initial Codex `gpt-6.3-astra` draft review (round-04 GO-WITH-NOTES (0 blocker, 0 major, 6 minor)), all three independent provider-native lenses reviewed the **exact same frozen mathematical snapshot** commit `8969a621a3cc726ac91ee52d5721e5986c3a5a49` (deterministic PDF SHA-256 `15BBFFE8E00A3012A16C93AD9D1E364E7E0AF3339F3C0120F20CDC12ED00C860`, `0` Tectonic warnings). All seven core mathematical, verification, PDF, Lean-plan, and repository-config files (`manuscript.tex`, `manuscript.pdf`, `verify.py`, `lean-certification-plan.md`, `LICENSE`, `.gitignore`, `.gitattributes`) remain byte-for-byte identical to the certified frozen mathematical snapshot `8969a621a3cc`; after final review, only [`review.md`](review.md), [`review-evidence.json`](review-evidence.json), [`reviews/`](reviews/), and the `v1.0.0` version/DOI metadata fields in `CITATION.cff`, `.zenodo.json`, and `README.md` (Zenodo DOI [`10.5281/zenodo.25362444`](https://doi.org/10.5281/zenodo.25362444), concept DOI `10.5281/zenodo.25362443`) were updated for public release.

| Lens | Model / Tool | Snapshot Covered | Verdict | Report |
| --- | --- | --- | --- | --- |
| Execution, Reproducibility & Packaging Hygiene (live `python -O -u -B -W error verify.py` + isolated Tectonic rebuild) | AGY `gemini-4-neon-xhigh` | Exact final snapshot (`8969a621a3cc`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 1 minor) | [`reviews/agy-round-06.md`](reviews/agy-round-06.md) |
| Proofs & Quantifiers (line-by-line mathematical audit) | Anthropic Claude Fable 5.2 (`claude-fable-5-2`) | Exact final snapshot (`8969a621a3cc`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 3 minor) | [`reviews/fable-round-06.md`](reviews/fable-round-06.md) |
| Adversarial Scope & Primary Literature (web-verified citations) | Grok 4.7 (`grok-4.7`) | Exact final snapshot (`8969a621a3cc`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 1 minor) | [`reviews/grok-round-06.md`](reviews/grok-round-06.md) |

## Preserved Reports & Provenance

The final-round provider-native reports are preserved verbatim (with only local machine paths redacted) under [`reviews/`](reviews/). Exact SHA-256 hashes of the frozen source files, prompts, original reports, and public redacted reports, together with invocation timestamps and native model-usage metadata, are recorded in [`review-evidence.json`](review-evidence.json).

## Non-Claims & Scope Boundaries

- Ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.
- No Lean formalization (`formal_coverage = 0`), external human peer review, or global novelty certificate is claimed.
