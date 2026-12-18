Audit complete; the report follows. I worked read-only from the packet, plus a direct read of lines 1–269 of the frozen `manuscript.tex` and a check that `LICENSE` exists. No plan file was written: this session has no write or plan-exit tool, and the task changes nothing.

# Round-06 prepublication review — `apn-optimal-stabilizer-magic` — lens: PROOFS AND QUANTIFIERS (fable)

Frozen commit `8969a621a3cc726ac91ee52d5721e5986c3a5a49`.

## 1. Verdict

**GO-WITH-NOTES**

I found no error in any theorem, lemma, proposition, corollary, constant or quantifier. Two conditions sit outside this lens:

- **Theorem 5 is computer-assisted.** Its state counts, certificate vectors and exact thresholds (`m_ex` = 29, 14, 15, 94, 75) exist only as outputs of `verify.py`, which I did not execute.
- **Four citations post-date my knowledge (June 2026).** I could not check arXiv:2608.22017, 2609.06177, 2611.08586, or the companion Zenodo DOI.

## 2. Severity tally

`BLOCKER: 0 | MAJOR: 0 | MINOR: 3`

(Plus 7 NOTE items, not counted.)

## 3. Findings

**1. MINOR — the m=3 case of "upper endpoint attained for 2≤m≤4" has no witness where the theorem says it does.**
- Where: `manuscript.tex` L46 (abstract), L66 (intro), Theorem 2(1) and its proof (`thm:fid-dichotomy`, the parenthetical after the δ=2 case check).
- The proof correctly shows every δ=4 map with 2≤m≤4 has F_stab = 4·2^{-m}, because s ≤ M ≤ 16 ≤ 22. Attainment also needs a δ=4 map to exist at each m.
- m=2 and m=4 are covered by inversion. The m=3 witness (the transposed k³) appears only in Remark 2, as a `verify.py` result.
- Fix: add one clause to the proof, e.g. "δ=4 maps exist at m=2,4 (f_inv, Theorem 3(2)) and at m=3 (k³ with f(0),f(1) swapped; Remark 2)".

**2. MINOR — specific gate counts are asserted with no construction or citation.**
- Where: `manuscript.tex` L67 ("single O(m)-gate ripple-carry constant multiplier"), §4 Property 1, and §5 ("O(m²) gates for k³, O(m³) for f_inv, O(m) for r₀k").
- The counts are standard and plausible, and the efficient-sampling point in §5 needs only "polynomial size". But the exponents are stated as facts, and the Lean plan §2 excludes them from formalization.
- Fix: cite a reversible-arithmetic reference, or soften to "polynomial-size (e.g. O(m²)/O(m³) by schoolbook field arithmetic)", and say O(m) holds for fixed r₀.

**3. MINOR — the Lean plan misdescribes the Gold proof.**
- Where: `lean-certification-plan.md` §1 item 4: "APN proofs for k^{2^i+1} … and odd-dimensional f_inv … via additive Artin–Schreier trace theory".
- The manuscript's Gold proof uses the kernel of z^{2^i}+z, which is F_{2^{gcd(i,m)}} = F₂. Only the inversion proof uses the Artin–Schreier trace criterion.
- Fix: "…Gold maps via the kernel of z^{2^i}+z, and odd-dimensional f_inv via the Artin–Schreier trace criterion".

**4. NOTE — the m≥5 bracket can be tightened (optional).**
- Where: Theorem 2(1), Theorem 3(2), README item 3, `.zenodo.json`.
- By hand: under 4·2^d ≥ s²−s+4, the only pair with s²/2^d > 4 and s < 5793 is (s,d) = (23,7). Even d never fails; odd d first fails again at (5793, 23).
- So for δ=4 and 5≤m≤12 the bracket improves from 64/15 ≈ 4.267 to 529/128 ≈ 4.133. The open question reduces to whether a δ=4 graph can put 23 points in a 7-dimensional affine subspace.
- This is a hand computation; machine-check it before use. The current "left open" wording is accurate as it stands.

**5. NOTE — the sign factor in the Proposition 1 display is correct but redundant.**
- Where: `manuscript.tex` L99–100.
- Since T_a = T_a⊕a, the sum equals (−1)^{b·a} times itself, so it vanishes when b·a=1. That is exactly why i^{w(a,b)} keeps the expectation real. The identity is correct as written; no change needed.

**6. NOTE — the "operator-level" Pauli check is only partly independent of the Walsh check.**
- Where: `verify.py` `exact_operator_pauli_2_neg_m2`; README Reproducibility; Table 1 caption.
- Both routines start from the same overlap sum. The operator version adds the i^{w} phase and an Im=0 check.
- What it confirms is the Hermitian phase convention. The independent evidence for the N₈ identity is the literal T⁸ enumeration ({0,1,2}→45, {0,5,6,7}→88). The wording is not an overclaim.

**7. NOTE — δ(f) is defined only for square maps but used for the rectangular multiplier.**
- Where: definition at L218; uses at L46, L67 and §4 Property 2 ("δ ≥ 2^{m−c+1}").
- The extension is obvious. One defining clause in §4 would close it.

**8. NOTE — symbols are overloaded.**
- δ is differential uniformity, the Proposition 1 bound on max|T_a|, and δ_x/δ_y.
- c is ⌈log₂r₀⌉, the carries c_j, and the extent coefficients c_j.
- b is block size, the Pauli index, and the bit slices.
- C is a Clifford, C_{r₀}, and the subscript in d_C/K_C.
- Nothing is ambiguous in context.

**9. NOTE — the paired-site MPS has unstated leftover sites.**
- Where: §4 Property 1.
- There are m pairs (k_t,y_t) plus c unpaired high output qubits. The ≤r₀ and ≤2r₀ bounds still hold, because the residual carry is below r₀. This is asserted with a one-line justification only.

**10. NOTE — environment and build claims are for the AGY lens.**
- Where: README Reproducibility.
- I could not confirm "Python 3.14.10", the "~15–45 s" runtime, the 21-page count, or the PDF SHA-256.
- Two cost centres worth timing: the 8,000-step Neumann loops on C₁₃ (1,128 states) and the two `7 ** 3_562_0xx` powers (about 10⁷ bits each).
- The Python 3.14.10 patch number looks ahead of the normal release cadence for December 2026; confirm with `python --version`.

## 4. Verification scope, operations, limitations

**Performed (read-only):**
- Line-by-line audit of the packet text of all seven supplied files.
- `Read` of frozen `manuscript.tex` lines 1–269, which matched the packet.
- `Read` of `LICENSE`, which exists (CC BY 4.0 text).

**Not performed:**
- I did **not** execute `verify.py` or any shell command.
- No PDF rebuild, no hashing, no web or literature lookup, no subagents, no edits, no git.
- Frozen `manuscript.tex` lines 270–712 were not re-read (file size); I used the packet text. References there are by label, not line number.

**Re-derived by hand, all correct:**

| Item | What I checked |
|---|---|
| Definitions (L55–62) | P_{a,b} Hermitian with P²=I; both forms of M₂ agree; ξ ≥ 1/F_stab |
| Proposition 1 | character-orthogonality step; cube bijection; RM(1,3) image; both complexity counts including M=1 |
| Proposition 2 | Cauchy–Schwarz constant 2^{k+1}/(2^k+1); product identities; h″; monotone g; (4/3)^r |
| Remark 1 | S² = 15I + 2√5·S |
| Proposition 3 | exact max formula; E^{1/3} chain; Jensen step |
| Theorem 1 | four-pair involution (all six distinctness conditions); 6s²−8s; 0/8/64; both iff directions; m=1 edge |
| Theorem 2 | generalized Sidon inequality; (s−2δ)² identity; δ=2 cases s=4,5 and (s−3)(s−6)≥0; δ=4 table for s≤23; CCZ amplitudes and bit order; ancilla invariance |
| Corollary 1 | ℓ₁ = 2√M/3; collapse 8→6; values 1, 9/5, 3025/882; M=3 edge |
| Theorem 3 | Gold kernel; inversion trace counts and both closed forms; R_b ratio ≤ 99/152 (Bernoulli step); m≤b cases; linear-fraction limit; all factor-count integers including the m=6 partition argument |
| Tables 1–2 | every integer; every M₂ and g(b) to 4 decimals; all 20 thresholds, including the near-miss R₃(5) ≈ 1.0026 |
| Theorem 4 | carry range; high bits equal final carry; lumpability; Aut(RM(1,3)) = AGL(3,2), order 1,344 |
| Lemma 1 | induction |
| Theorem 5 / Table 3 | α, β, d_C to 5 decimals; τ₁=64/9, τ₂=32/5; all five `m0_cert` values (204, 76, 75, 1123, 583) from K and μ; n-parities; K roundings |
| §4 Property 1 | hand-confirmed {k₀,y₀,y₁} has rank 3 on T₃,₃; the "two disjoint triples" argument gives minimum bond dimension 4 |

**`verify.py` versus manuscript:**
- No hardcoded value substitutes for a computation. Every fixture is compared against a recomputed value.
- The fast AGL canonicalization is logically exact and is cross-checked against all 1,344 permutations.
- The rounding and log₂ predicates are algebraically correct.
- The AST "float" count of 1 is right.
- All-n claims are extrapolated legitimately: analytic Theorem 4 and Lemma 1, a finite coordinatewise check, analytic monotone propagation, and a gap-free sweep.
- Analytic-only claims, disclosed as such in the manuscript:
  - Proposition 2 beyond b≤30.
  - The N(κ) existence claim.
  - F_stab(Γ_inv,4) = 1/4.
  - The MPS upper bounds.
  - All circuit-size claims.
- F_stab maximization rests on Proposition 3(1) (Dehaene–De Moor), not on an independent enumeration of stabilizer states. The README says so.

**Wrappers:**
- `README.md`, `.zenodo.json`, `CITATION.cff` and `lean-certification-plan.md` match the manuscript on every number, threshold, hypothesis range and non-claim I compared. I found no overclaim.
- Title, version and date are consistent across all files.
- The BPP vs BQP "strictly open" disclaimer and the "informal, AI-assisted, not Lean, not peer-reviewed" disclaimer appear in all files.
- The bibliography has 20 entries, all cited.

**Literature:**
- Consistent with my recollection:
  - Leone–Oliviero–Hamma.
  - Gross–Nezami–Walter.
  - Grewal–Iyer–Kretschmer–Liang (both papers).
  - Bravyi et al. (ξ(CCZ) = 16/9).
  - Dehaene–De Moor.
  - Haug–Piroli (the α=2 form M₂ ≤ 4·D_min).
  - Cuffaro–Fuchs.
  - Liu–Low–Yin (ln(16/7), 480 states).
  - Shoup, Nyberg, Gold, and Browning et al.
- Not confirmed by this lens:
  - Exact internal numbering: "Lemma 3.2", "eq. (41)", "Definition 3", Carlet "§11.3".
  - Everything about Liu–Xu, including the v1/v2/v3 titles, Theorems 1–2 and the companion paper.
  - Shen–Yin–Zhang Appendix C.
  - The QST journal reference.
  - Zenodo 10.5281/zenodo.25136196.
