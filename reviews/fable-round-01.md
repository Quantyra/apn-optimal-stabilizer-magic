# Three-Lens Review — Fable lens (Proofs and Quantifiers), round-01

**Paper:** `apn-optimal-stabilizer-magic` v2.0.0, frozen commit `aed55270c0226a703530c152f37abf82cea8da36`

## 1. Verdict

**GO-WITH-NOTES**

## 2. Severity tally

`BLOCKER: 0 | MAJOR: 0 | MINOR: 2`

I found no error in any theorem, lemma, proposition or corollary, and no table entry or constant that fails a hand check. Both MINOR findings concern how `verify.py` labels what it tests, not the mathematics.

## 3. Findings

### F1 — MINOR — The exact δ=4 fidelity values are labelled as checked, but only the lower bound is computed

**Where:** `verify.py:1257-1261`, `verify.py:1267`, `verify.py:1892`, `verify.py:980-983`.

- `verify.py:1257-1261` checks `Fraction(16, 4*M_inv) == Fraction(4, M_inv)`, and at m=8 `== Fraction(1, 64)` with the message "16-qubit AES inversion F_stab must equal 1/64". These are arithmetic tautologies.
- The real content of block 3e(v) is `du_inv == 4` (line 1235) and the existence of a 4-point plane (lines 1252-1256), which gives only F_stab ≥ 4/M.
- `verify.py:1892` does the same for T_{3,3} ("exact F_stab=1/2 witness").
- `verify.py:980-983` is redundant (`len(aff3) <= 8 and len(aff3) == 8`, then `36/(8·8) == 9/16`).
- The only non-trivial exhaustive instance of the δ=4 tier is swap-k³ at m=3 (`verify.py:942-950`).

The README (line 29) discloses this correctly ("with the matching upper bound 1/64 following from Lemma 1"), and the manuscript claims are true by proof. The risk is that the print at line 1267 ("incl. 16q AES F_stab=1/64 … EXACT PASS") reads as a computed exact value.

**Fix:**
- Reword those messages to "plane lower bound 4/M; upper bound by Lemma 1".
- Add a cheap exhaustive check. The maximum of |A∩T|²/|A| is always attained at A = aff(S) for some S ⊆ T, so enumerating subsets suffices: 256 subsets for T_{3,3} and 65,536 for T_{inv,4} would independently confirm 1/2 and 1/4 at n=8.
- In `manuscript.tex` Section 4 Property 2, cite "Theorem 2(1)" rather than "Lemma 1" for F_stab(Γ_{3,3}) = 1/2, since the lemma gives only the upper half.

### F2 — MINOR — The "127/127 killed" checks cannot fail independently

**Where:** `verify.py:1108-1119`, `verify.py:1129-1137`, print at `verify.py:1264`; manuscript version-changes item (iv) and Remark 2(2) (`rem:b22-sharpness`).

- Once line 1083 (`two_D == s - 4 - delta0`) passes, the Case 1 check (line 1110) and the Case 2 check (lines 1115-1118) are algebraic identities.
- The d ≡ 0 (mod 4) loop (lines 1131-1137) is likewise pure arithmetic.
- These re-derive the final contradiction of Lemma 1; they do not test its combinatorial premises (the "≥1" and "≥2" bounds from identities `eq:b22-id1` and `eq:b22-id2`).
- Those identities are tested only in F_2^4 (lines 1139-1195), and the s=8 exclusion there is the one computed instance where Lemma 1 beats plain Sidon counting.
- The first strict improvement of part (1), at (d,s) = (7,23), is out of exhaustive reach, so the all-d statement rests entirely on the proof.

The real computational content of block 3e(i) is the enumeration itself: 127 pairs, all at odd d, the 88/39 split, and the 42 secant survivors.

**Fix:**
- Relabel the checks as "arithmetic of Lemma 1's contradiction re-derived".
- Change changelog item (iv), "checks for all new results", to "finite-instance checks".
- Optionally test both identities on randomly grown B_2[2] sets in F_2^5 to F_2^8.

### N1 — NOTE — Remark 2 lead sentence

"Highlight the sharpness of Lemma 1" does not describe either item. Item 1 shows the pattern F_stab ≤ δ·2^{-m} stops at δ=4; item 2 shows two specific relaxations fail. Sharpness of Lemma 1 is in Lemma 1(2). Suggested wording: "Two features delimit Theorem 2(1) and motivate the proof technique of Lemma 1".

### N2 — NOTE — Free strengthening of Lemma 1

Case 1 never uses Δ>0. It proves |S|² ≤ 4·2^d − 4 whenever |S| ≢ 1 (mod 3), which is tight at d=1, S=F_2. Worth one sentence if you want it.

### N3 — NOTE — Naming and numbering residue

- The title, the abstract's first sentence (`manuscript.tex:46`), the Section 3 heading (line 200) and the Theorem 2 heading still say "dichotomy" for what is now a three-tier result.
- The changelog's "numbering unchanged" does not mention that the unlabeled remark on even-dimension APN permutations moves from Remark 2 to Remark 3. I infer this from the insertion point; I did not see v1.

### N4 — NOTE — README text to rewrite at release assembly

- `README.md:46` says v1.0.0 review files are "currently retained" in `review.md`, `review-evidence.json` and `reviews/`. `review.md` is absent from the frozen copy (I confirmed by a failed read), as your governance note anticipates.
- `README.md:45` says "current draft" and "Pending v2.0.0 Three-Lens freeze".
- `.zenodo.json` has an `isSupplementedBy` link to `tree/v2.0.0`, which presupposes the tag.

### N5 — NOTE — Lean plan

The §3 "first falsifier" list names the (9/4, 4) gap and the δ=4 value but not the third tier or the (4, 9/2) gap. There is no overclaim; `formal_coverage = 0` is stated.

## 4. Verification scope, operations and limitations

### What I checked by hand, line by line (all found correct)

- **Preliminaries and Propositions 1-3:**
  - ξ ≥ 1/F_stab, and the M_2 normalisation.
  - Proposition 1: the character sum, the U³ bijection, the RM(1,3) image, and both cost bounds.
  - Proposition 2: the Cauchy-Schwarz value 2^{k+1}/(2^k+1), the product form, h″, and the monotonicity of g.
  - Remark 1: S² = 15I + 2√5·S.
  - Proposition 3: the affine maximisation, (s²/|A|)³ ≤ E, and the Jensen step.
- **Theorem 1:** the four-pair involution, 6s²−8s, the exact values 8 and 64, and the equality case.
- **Lemma 1:**
  - D = 2(X−1) − C(s,2), and 2D = s−4−Δ.
  - Both 3-subset identities, including disjointness and the factor 3.
  - The aggregates 2n₁ and sD−2n₁.
  - Case 1 gives 4+Δ ≤ 0; Case 2 gives (s−1)Δ ≤ 0.
  - Equality analysis: s = 2^{k+1} ≡ (−1)^{k+1} (mod 3), n₁=0, pointwise saturation.
  - The d=2 witness, and the d=6 witness (βx+αy = c+αβ, giving n₀=3, n₂=60, D=6).
  - Small cases d ≤ 4.
- **Theorem 2:**
  - The 3-point and 4-point plane lower bounds.
  - The generalized Sidon inequality and the (s−2δ)² identity.
  - The APN case split at s=4,5.
  - The translation reduction to Lemma 1, and the 6-point affine 3-space bound.
  - Disjointness of the three tiers, including the vacuous third tier at m=2.
  - The CCZ equivalence, amplitude by amplitude.
- **Remark 2:** δ(k⁷)=6 and 49/64; the Parseval identity (expanded); the E ≤ 5s²−4s−4 parity refinement; the first pairs (7,23), (23,5793), (29,46341), with near-misses at d=1,3,11; the "m ≤ 15" claim.
- **Corollary 1:** the triple-plane ℓ₁ norm 2√M/3, the collapse 8 → 6, and both iff directions.
- **Theorem 3:**
  - Gold kernel, and the image size of k³.
  - Inversion trace analysis, and the counts M/2−2 and 2^{m−1}−1.
  - Both F_4-coset formulas.
  - R_b(m) and the 99/152 decay.
  - The κ limit.
  - All factor-count integers.
- **Theorems 4-5, Lemma 2:**
  - The carry range and the high-bits-equal-final-carry argument.
  - Lumpability, and both inclusions of Aut(RM(1,3)) = AGL(3,2).
  - The Neumann induction.
  - τ₁ = 64/9, τ₂ = 32/5, and the algebra of the block inequality (`eq:exact-int-block`).
  - The MPS prefix/suffix-triple argument.
  - The s(r₀,1) ≥ 2^{m−c+1} bound.

### Numbers recomputed by hand

- Every entry of Table 1, including the M_2 decimals.
- Every g(b) and both threshold rows of Table 2, including the near-misses at b=2, m=4 and b=3, m=5.
- All fifteen exponents α, β, d_C of Table 3, and the K roundings.
- The five certified thresholds 204, 1123, 583, 76, 75. The value 583 is within 0.015 of the boundary (582.985); only the exact run settles it.
- The affine-subspace counts 307 and 26,387.
- The F_2^4 count 7168 = 8008 − 840.
- The m=2 count of 192 APN functions.
- The epoch 1797552000 = 2026-12-18T00:00:00Z.

### Code-to-claim correspondence

Every "verified in `verify.py`" statement in the manuscript and README maps to a real check, apart from the labelling issues in F1 and F2. Table fixtures are compared against computed values, not only against themselves. All-n statements rest on proofs plus `m0_cert` propagation, with contiguous exact sweeps.

### Wrapper files

`README.md`, `CITATION.cff`, `.zenodo.json` and `lean-certification-plan.md` match the manuscript's claims, hedges and non-claims. I found no overclaim; BPP vs BQP is stated as open in all four.

### Not performed

- **I did not execute `verify.py`.** I ran no shell commands, no Tectonic build, no web or literature lookup, and used no subagents. I edited nothing and wrote no files, including no plan file; this report is the only output.
- The README's "2,898,940 exact checks", runtime, PDF hash and 25-page count are unverified.
- The 127/88/39/42 counts, the automaton state counts, v₀ numerators, SHA-256 digests and exact sweep thresholds (29, 14, 15, 94, 75) are unverified by execution. I checked them only for plausibility and consistency.
- Packet SHA-256 values were not checked; I had no hashing tool.
- Line anchors come from read-only reads of the frozen copy: `manuscript.tex:1-252`, `verify.py:1-1004`, `1048-1272`, `1868-1929`, and `README.md` in full. Everything else was audited from the packet text and is cited by label. I noticed no difference between disk and packet in the overlapping parts, but this was not a byte-level comparison.

### Literature limits

- arXiv:2608.22017, 2609.06177, 2611.08586 and the 2026 QST reference post-date my knowledge. I could not confirm their existence, version history, or theorem and equation numbers.
- The internal numbering of Arunachalam-Dutt Lemma 3.2, Haug-Piroli eq. (41) and Carlet §11.3 is likewise unconfirmed.
- As a consistency check, I re-derived the flat phase-balanced value N_8 = 6M² − 6M quoted from Liu-Xu v1 Theorem 2; it is self-consistent.
- Novelty of Lemma 1 is not something I can attest.

This is an AI audit of informal AI-assisted mathematics. It is not a Lean formalization and not human peer review.
