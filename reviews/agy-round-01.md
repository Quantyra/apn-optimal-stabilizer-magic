# Independent Prepublication Review — Resources & Reproducibility Lens (`agy`, `round-01`)

- **Paper slug:** `apn-optimal-stabilizer-magic` (v2.0.0 candidate)
- **Frozen candidate commit:** `aed55270c0226a703530c152f37abf82cea8da36`
- **Immutable frozen snapshot:** `<FROZEN_SNAPSHOT>`
- **Lens:** Resources and Reproducibility (Gemini 4 Neon)

## Verdict & Severity Tally

- **Verdict:** `GO-WITH-NOTES`
- **Severity tally:** `BLOCKER: 0 | MAJOR: 0 | MINOR: 4` (plus 2 non-blocking `NOTE` items)

No mathematical, algorithmic, reproducibility, determinism, or leak-hygiene blockers or major defects were found in either the v2.0.0 centerpiece (Lemma 1 universal $B_2[2]$ bound $|S|^2 \le 4\cdot 2^d$, $d\equiv 0\pmod 4$ equality impossibility, $d=2,6$ Maiorana–McFarland vectorial bent witnesses, Theorem 2(1) complete three-tier iff classification closing $m\ge 5$ and $F_{\mathrm{stab}}(|\Gamma_{\mathrm{inv},8}\rangle)=1/64$, Remark 2's $m=3,\delta=6$ witness $49/64>6/8$ and Parseval parity-square secant obstruction at $(29,46341)$) or the preserved v1.0.0 results (Propositions 1–3, Theorems 1–5, Corollary 1, Lemma 2, Tables 1–3). Both documented invocations of [verify.py](../verify.py) passed all `2,898,940` exact integer/`Fraction` checks, and an isolated Tectonic rebuild of [manuscript.tex](../manuscript.tex) matched [manuscript.pdf](../manuscript.pdf) bit-for-bit with zero TeX warnings.

---

## Numbered Findings

### 1. `[MINOR]` Local variable-name overload (`x`) in Lemma 1 $d=6$ witness sentence
- **Reference:** [manuscript.tex](../manuscript.tex#L311) (Proof of Lemma 1, Part (2))
- **Explanation:** The parenthetical sentence at the end of Lemma 1's proof writes:
  > Moreover, for every $w=(z,u,v)\notin S$, $w\oplus(xy,x,y)\in\mathbb{F}_4^\times\times\{0\}^2$ iff $(x,y)=(u,v)$, directly confirming $\sum_{x\in S}h(w\oplus x)=2$.
  
  Here $x$ is first an $\mathbb{F}_4$ coordinate in $(xy,x,y)\in S\subset\mathbb{F}_4^3$ and immediately afterward the summation variable $x\in S$ representing a $3$-tuple in $\mathbb{F}_4^3$. While unambiguous from the binder $x\in S$, overloading $x$ within one clause is slightly jarring to read.
- **Recommended fix:** Rename the summation dummy variable in that parenthetical to $s\in S$ or $p\in S$: `directly confirming $\sum_{p\in S}h(w\oplus p)=2$.`

### 2. `[MINOR]` Proof of Theorem 2(1) defers the general Sidon subset ($|T|\ge 3$) case to Corollary 1(2) without an inline bridge
- **Reference:** [manuscript.tex](../manuscript.tex#L336), [manuscript.tex](../manuscript.tex#L370-L380), and [manuscript.tex](../manuscript.tex#L434) (Theorem 2(1) & Proof of Corollary 1(2))
- **Explanation:** Theorem 2(1) states the three-tier iff classification for Boolean graphs $\Gamma_f$ and parenthetically extends it `(analogously for any T \subseteq \F_2^N with |T| \ge 3 according to \max_{a\neq 0} r_T(a) \in \{2, 4, \ge 6\})`. In Theorem 2's proof, tiers 2 ($\max r_T=4$) and 3 ($\max r_T\ge 6$) are explicitly proved for arbitrary $T\subseteq\mathbb{F}_2^N$ (lines 378 and 380), whereas tier 1 ($\max r_T=2$) is written for $T_f$ ($M=2^m$) on lines 356 and 370–376, with the identical argument for general Sidon $T$ ($|T|\ge 3$) stated only inside Corollary 1(2)'s proof on line 434. (There is no logical gap or circularity, and small sizes $|T|\in\{3,4,5\}$ make the unattainable tiers vacuous since Lemma 1 forces $F_{\mathrm{stab}}\le 4/|T|<9/(2|T|)$ whenever $\max r_T\le 4$.)
- **Recommended fix:** Add a one-line parenthetical at line 376 noting that the exact same $3$-point lower bound and power-of-$2$ Sidon case check give $F_{\mathrm{stab}}(|T\rangle)=\frac{9}{4|T|}$ for every Sidon subset $T\subseteq\mathbb{F}_2^N$ of size $|T|\ge 3$ (and noting vacuity of the unreachable tiers at $|T|\in\{3,4,5\}$ on line 380).

### 3. `[MINOR]` Neumann-series verifier loop omits an explicit positivity check matching Lemma 2's $v\in\mathbb{Z}_{>0}^N$ hypothesis
- **Reference:** [verify.py](../verify.py#L1692-L1697) (`build_and_verify_neumann_certificate_zero_float`) vs. [manuscript.tex](../manuscript.tex#L578-L581) (Lemma 2, eq. (20))
- **Explanation:** Lemma 2 assumes $v\in\mathbb{Z}_{>0}^N$ together with $v_i\ge S_0 e_{\mathrm{end},i}$ and $q(Av)_i\le p v_i$ for all $0\le i<N$. In `build_and_verify_neumann_certificate_zero_float`, positivity holds structurally because `vi` is initialized to `[scale] * n` (`scale = 10**6`) and only incremented by non-negative integers `nxt[i] >= 0`; however, the independent post-construction check loop at lines 1692–1696 only checks `vi[i] >= scale * end_vec[i]` (which reduces to `vi[i] >= 0` when `end_vec[i] == 0`) and `mu_den * av <= mu_num * vi[i]`.
- **Recommended fix:** Add `check(vi[i] > 0, f"Neumann positivity failed at state {i}")` inside the line 1692 loop so the coordinatewise audit enforces every hypothesis of Lemma 2 independently of how `vi` was constructed.

### 4. `[MINOR]` Missing direct `exact_f_stab_subset` regression instances for non-function-graph subsets in tiers 2 and 3 of Theorem 2(1)
- **Reference:** [verify.py](../verify.py#L904-L1268) (`check_3_stabilizer_fidelity_dichotomy`) and [verify.py](../verify.py#L1878-L1892) (`T_{3,3}`)
- **Explanation:** For Theorem 2(1)'s general-subset extension ($T\subseteq\mathbb{F}_2^N$, $|T|\ge 3$), `verify.py` executes `exact_f_stab_subset` on one non-function-graph tier-1 subset (`[0, 1, 2]` in $\mathbb{F}_2^2$, $F_{\mathrm{stab}}=3/4$) and on function graphs $T_f$ ($m=2,3$), while for $T_{3,3}\subset\mathbb{F}_2^8$ it verifies $\max r_{T_{3,3}}=4$ and a 2-plane attainment witness (relying on Lemma 1 for the upper bound). Adding a small non-graph `exact_f_stab_subset` regression check in $\mathbb{F}_2^4$ (using already-computed `subs4`) for tier 2 (e.g., $T=\{0,1,2,3,4\}$, $|T|=5$, $\max r_T=4 \Rightarrow F_{\mathrm{stab}}=4/5$) and tier 3 (e.g., $|T|=6$, $\max r_T=6 \Rightarrow F_{\mathrm{stab}}\ge 3/4$) would give direct executable coverage of all three general-$T$ tiers. (This reviewer independently verified Theorem 2(1)'s general-$T$ classification across 320 random subsets of $\mathbb{F}_2^5$ with $|T|\in\{3,\dots,10\}$: 143 tier-1, 88 tier-2, and 89 tier-3 subsets all passed with 0 discrepancies.)
- **Recommended fix:** Add a 10-line regression block in `check_3_stabilizer_fidelity_dichotomy` testing non-graph subsets of sizes 5 and 6 against `subs4` across all three tiers.

### 5. `[NOTE]` Expected pre-assembly draft/DOI/review-evidence strings to refresh at release assembly
- **Reference:** [README.md](../README.md#L3), [README.md](../README.md#L45-L46), [CITATION.cff](../CITATION.cff#L13), [CITATION.cff](../CITATION.cff#L32), and [.zenodo.json](../.zenodo.json#L102)
- **Explanation:** Consistent with the governance rules for this frozen mathematical snapshot, `review.md`, `review-evidence.json`, and `reviews/` are intentionally absent, and `README.md` / `CITATION.cff` still contain pre-assembly draft markers (`(draft)`, `Pending v2.0.0 Three-Lens freeze...`, `v2.0.0 version DOI pending archival`, and relative links to `review.md`, `review-evidence.json`, `reviews/` described as retained from v1.0.0 "prior to v2.0.0 review refresh"). Likewise, `.zenodo.json` references `https://github.com/Quantyra/apn-optimal-stabilizer-magic/tree/v2.0.0`.
- **Recommended fix:** At the post-Three-Lens release assembly step, finalize `README.md` lines 3 & 45–46, populate `review.md`/`review-evidence.json`/`reviews/`, insert the minted v2.0.0 Zenodo version DOI into `CITATION.cff`, and create the `v2.0.0` GitHub tag.

### 6. `[NOTE]` Three unused LaTeX `\label`s and benign Windows Fontconfig stderr notice during Tectonic rebuild
- **Reference:** [manuscript.tex](../manuscript.tex#L75), [manuscript.tex](../manuscript.tex#L200), [manuscript.tex](../manuscript.tex#L226)
- **Explanation:** Labels `eq:energy-def`, `sec:apn`, and `eq:per-a-energy` are defined in `manuscript.tex` without `\ref`/`\eqref` call sites (harmless; 20/20 bibitems are cited, 0/19 macros are unused, 0 undefined refs/citations). On Windows without `FONTCONFIG_FILE`, Tectonic emits a host-level `Fontconfig error: Cannot load default config file: No such file: (null)` to stderr, while TeX itself completes with exit code `0`, zero TeX warnings in `manuscript.log`, and a bit-identical PDF.
- **Recommended fix:** No action required for publication; optional cleanup of unused labels in future revisions.

---

## Verification Scope, Executed Operations & Evidence

All 8 files in the frozen directory were read completely (text files via direct read, PDF via stream decompression and metadata inspection) and audited without modifying a single byte in the frozen snapshot.

### 1. Frozen Snapshot Inventory & Immutability Verification (Pre- and Post-Audit SHA-256)

Confirmed `TOTAL_ITEMS=8` (zero hidden/untracked files or `__pycache__` artifacts) with identical SHA-256 digests before and after every command:

| File | Bytes | SHA-256 (verified pre- & post-run) |
| --- | ---: | --- |
| [.zenodo.json](../.zenodo.json) | 10,383 | `8b12e26be7c76faec244255c6d9371c3e8630995d6f572467f15f3f88844cbe0` |
| [CITATION.cff](../CITATION.cff) | 1,762 | `ba0903684298d900598aef11c1d2d62bbab0d1e0be78c835742fb88129de42ef` |
| [LICENSE](../LICENSE) | 18,656 | `9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94` |
| [README.md](../README.md) | 18,826 | `e7c8d4c01d5faf8e55f0e3fdf590003d4368a9ee97153e085eb9cfa78b083665` |
| [lean-certification-plan.md](../lean-certification-plan.md) | 13,931 | `fec542096ab5bb9f69cb23c92d79ea4b5adfd8ed0aa3c51c8f6f9aef5ce6cb22` |
| [manuscript.pdf](../manuscript.pdf) | 301,957 | `eb2b6fd5d7cf0ddf420e8d0b26f6d3e4a40a475672c43ce114757ec5268b2c07` |
| [manuscript.tex](../manuscript.tex) | 116,760 | `6223a035967cb2d7594c57bcdfa68c6024e8d99c352a24b38b30ea0598039d4f` |
| [verify.py](../verify.py) | 90,736 | `9b00406c49643792b74de87c78e2708ec5f1c0b20f510dc8ecb4fb8333affc57` |

### 2. Live Execution of `verify.py` (Python `3.14.10`, Standard Library Only)

- **Command 1 (required `-O` flag):**
  - `python -O -u -B -W error verify.py` (cwd: frozen directory)
  - **Exit code:** `0` | **Script timer:** `40,401 ms` | **Wall time:** `40,832 ms`
- **Command 2 (second documented invocation in `README.md`):**
  - `python -u -B -W error verify.py` (cwd: frozen directory)
  - **Exit code:** `0` | **Script timer:** `34,752 ms` | **Wall time:** `34,979 ms`
- **Key stdout lines (identical across both runs):**
  - `PASS: 0 asserts, 0 float literals, 0 '/' or '/=' ops, 0 negative pow literals, 0 math/random/operator imports.`
  - `Exact 16-amplitude check (I tensor HX tensor X tensor X)|Gamma_{k^3,2}> == |0>|CCZ> & 2^{-M_2}=11/32: PASS`
  - `m=3 (6q, 26387 affine subspaces, Prop. 3(1)) k^7 (non-APN, delta=6)  : DU=6, F_stab=49/64 == 49/64 (s=7, |A|=8) PASS`
  - `m=3 (6q, 26387 affine subspaces, Prop. 3(1)) 1_{k=0} (non-APN, d=6)  : DU=6, F_stab=49/64 == 49/64 (s=7, |A|=8) PASS`
  - `Lemma 1 & Theorem 2(1) universal B_2[2] closure: 127/127 Sidon pairs (d<=500) killed (88 Case 1 + 39 Case 2 vs 42 secant survivors from (29,46341)); d==0 mod 4 equality killed; exhaustive F_2^4 (17,836 B_2[2] identities + 0/12,870 at s=8); d=2 & d=6 bent witnesses; even f_{inv,m} (m=2,4,6,8 incl. 16q AES F_stab=1/64) 2-plane attainment: EXACT PASS`
  - `C_11: states= 595 (depth=8), direct m=0..9 + AGL(3,2) 1344 & lumpability EXACT, mu=127/20 < 32/5, v_0=1063285555 (sha256=d5dfa55f3f41.., K~1063.29, t*= 947), C-xi = Omega(2^(0.16665 n)), ZERO-GAP b<=2 for ALL m>=94 (n=2m+4>=192; sweep 94..1123, cert >=1123) [also zero-gap b=1: m>=14 (n>=32; cert >=76)] PASS`
  - `C_13: states=1128 (depth=8), direct m=0..9 + AGL(3,2) 1344 & lumpability EXACT, mu=63/10 < 32/5, v_0=1553809249 (sha256=fa9fd0ffb7bf.., K~1553.81, t*= 950), C-xi = Omega(2^(0.16808 n)), ZERO-GAP b<=2 for ALL m>=75 (n=2m+4>=154; sweep 75..583, cert >=583) [also zero-gap b=1: m>=15 (n>=34; cert >=75)] PASS`
  - `Exact 8q open-boundary MPS witness |Gamma_{3,3}>: interleaved (y0,k0,...,y4) ranks=[2,2,3,3,4,3,2]; unique rank<=3 3-qubit subset={k0,y0,y1} => min open-boundary single-qubit bond dim = 4 > r_0=3 PASS`
  - `ALL EXACT VERIFICATION CHECKS PASSED (2898940 checks, ...)` (matching `README.md` line 45's `2,898,940` count exactly)
- **AST & Dynamic Exactness Audit:** Inspected all imports (`__future__`, `ast`, `collections.deque`, `fractions.Fraction`, `hashlib`, `itertools`, `time`) and all 63 `**`/`pow()` call sites in `verify.py`—every exponent is a non-negative integer, confirming zero floating-point evaluation anywhere in the verifier.

### 3. Isolated Deterministic Tectonic PDF Rebuild (`Tectonic 0.17.0`)

- **Build 1 (exact documented command, external scratch directory):**
  - `$env:SOURCE_DATE_EPOCH="1797552000"; & 'tectonic' manuscript.tex`
  - **Exit code:** `0` | **Wall time:** `5,750 ms`
  - **Frozen PDF SHA-256:** `eb2b6fd5d7cf0ddf420e8d0b26f6d3e4a40a475672c43ce114757ec5268b2c07`
  - **Rebuilt PDF SHA-256:** `eb2b6fd5d7cf0ddf420e8d0b26f6d3e4a40a475672c43ce114757ec5268b2c07` (`BIT_EXACT=True`)
- **Build 2 (separate external scratch directory with `--keep-logs`):**
  - `tectonic.exe --keep-logs --chatter default manuscript.tex`
  - **Exit code:** `0` | **Rebuilt SHA-256:** `eb2b6fd5d7cf0ddf420e8d0b26f6d3e4a40a475672c43ce114757ec5268b2c07` (`BIT_EXACT2=True`)
  - **TeX log audit (`manuscript.log`, 421 lines):** `Output written on manuscript.xdv (25 pages, 237080 bytes)`, **0 TeX warnings**, **0 overfull/underfull `\hbox`/`\vbox`**, **0 undefined references/citations**, **0 hyperref warnings**.
  - **PDF metadata & epoch:** `/CreationDate(D:20261218000000-00'00')` (`1797552000` verified equal to `2026-12-18T00:00:00+00:00`), `/Type/Page` count = `25` (inside compressed object streams), `/Creator(LaTeX with hyperref)`, `/Producer(xdvipdfmx (0.1))`.

### 4. Encoding Hygiene, Metadata Cross-Check & Leak Scan

- **File hygiene:** All 7 tracked text files (`.zenodo.json`, `CITATION.cff`, `LICENSE`, `README.md`, `lean-certification-plan.md`, `manuscript.tex`, `verify.py`) are valid UTF-8, `bom=False`, `cr=False` (LF-only), single trailing `\n` (`trail_lf=True`, `dbl_lf=False`).
- **JSON & Cross-file consistency:** `.zenodo.json` parses cleanly via `json.loads`, has zero unescaped `<`/`>` inside `<p>...</p>`, and mirrors all 15 arXiv/Zenodo references from `manuscript.tex`'s 20 `\bibitem`s plus `isNewVersionOf: 10.5281/zenodo.25362444` and `isSupplementedBy`. All numerical entries in Tables 1, 2, and 3 match across `manuscript.tex`, `verify.py`, `README.md`, `.zenodo.json`, and `lean-certification-plan.md` (additionally double-checked independently in Python floating-point arithmetic for Table 3's $K_B, K_C, \alpha_{r_0}, \beta_{r_0}, d_C$).
- **Leak scan (all 7 text files + raw PDF + all `86/86` FlateDecode-decompressed PDF streams):**
  - **0** local paths, usernames, credentials, emails, TODO/FIXME markers, or AI model/vendor names in any text file or decompressed PDF stream (2 random compressed-byte substring hits in raw PDF binary streams verified absent after decompression).
  - Only workflow/review-file matches are the intentional pre-assembly strings in `README.md` lines 45–46 (Finding 5).

### 5. Independent Mathematical Checks & Explicit Limitations

- **Independent checks performed:** Line-by-line mathematical verification of Lemma 1 (identities (16)–(17), both mod-3 cases, $d\equiv 0\pmod 4$ impossibility, $d=6$ vectorial bent graph), Theorem 2(1)–(3) (including $|T|\in\{3,4,5\}$ edge cases and Remark 2's Parseval identity and secant maximizer $k$), Corollary 1, Propositions 1–3, Theorems 1, 3, 4, 5, and Lemma 2; independent Python verification of Theorem 2(1)'s general-$T$ three-tier iff over 320 random subsets in $\mathbb{F}_2^5$ (`|T|=3..10`), exhaustive $B_2[2]$ max size in $\mathbb{F}_2^3$ ($5\le\lfloor\sqrt{32}\rfloor$), and independent float check of Table 3.
- **Explicit limitations:**
  1. External web/primary-literature citation verification (e.g., arXiv metadata and exact theorem numbers in Liu–Xu, Arunachalam–Dutt, Shen–Yin–Zhang, etc.) is assigned to the Grok lens and was **not** performed here.
  2. `PyYAML` / `cffconvert` was not installed in the host Python environment; [CITATION.cff](../CITATION.cff) was verified by manual line-by-line inspection against CFF 1.2.0 rather than an automated schema validator.
  3. Consistent with [lean-certification-plan.md](../lean-certification-plan.md), Lean 4 formalization coverage is zero (`formal_coverage = 0`), this review is not external human peer review, and ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.
