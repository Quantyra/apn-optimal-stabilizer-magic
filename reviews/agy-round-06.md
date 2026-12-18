# Independent Prepublication Review — Resources & Reproducibility (AGY Lens, Round 06)

- **Paper slug:** `apn-optimal-stabilizer-magic`
- **Frozen candidate commit:** `8969a621a3cc726ac91ee52d5721e5986c3a5a49`
- **Immutable frozen copy:** `<FROZEN_SNAPSHOT>`
- **Lens role:** Resources and Reproducibility (AGY — Gemini 4 Neon XHigh)
- **Verdict:** `GO-WITH-NOTES`
- **Severity Tally:** `BLOCKER: 0 | MAJOR: 0 | MINOR: 1`

> **Epistemic & Scope Notice:** Ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains **strictly open**. This package is an informal AI-assisted mathematical preprint accompanied by exact-arithmetic pure-Python executable checks (`formal_coverage = 0`), not Lean 4 formalization or external human peer review.

---

## Executive Summary

All 10 frozen files match the candidate manifest SHA-256 digests identically before and after audit (zero writes or stray artifacts created in the frozen directory). Both documented invocations of [`verify.py`](../verify.py) (`python -O -u -B -W error verify.py` and `python -u -B -W error verify.py`) passed 100% of exact-arithmetic checks with exit code `0` and zero warnings on Python `3.14.10`. Isolated deterministic rebuild of [`manuscript.tex`](../manuscript.tex) via Tectonic `0.17.0` with `SOURCE_DATE_EPOCH=1797465600` in an external temporary directory produced a **21-page PDF with 0 TeX warnings** and a **bit-for-bit SHA-256 match** (`15bbffe8e00a3012a16c93ad9d1e364e7e0af3339f3c0120f20cdc12ed00c860`) against the frozen [`manuscript.pdf`](../manuscript.pdf). File hygiene (UTF-8 no-BOM, LF-only, single trailing LF, 0 trailing whitespace), leak scans across all text files and all 81 FlateDecode-decompressed PDF streams, cross-file metadata/table/fixture consistency, and line-by-line mathematical verification of Propositions 1–3, Remark 1, Theorems 1–5, Corollary 1, and Lemma 1 found **zero blockers and zero major defects**, with one minor documentation timing understatement in `README.md`.

---

## Numbered Findings

### 1. `[MINOR]` Understated `verify.py` runtime estimate on Python 3.14.10
- **Location:** [`README.md#L22`](../README.md#L22)
- **Details:** `README.md` states: *"tested on Python 3.14.10 and Python 3.13.7; runtime is machine-dependent, typically ~15–45 seconds"*. On this Windows host running Python `3.14.10`, solo execution of `python -u -B -W error verify.py` took **87,087 ms** internal timer (**87,950 ms** wall clock), and `python -O -u -B -W error verify.py` (concurrent with the Tectonic build) took **97,200 ms** internal timer (**97,950 ms** wall clock)—roughly $2\times$ the stated upper bound. This is likely driven by the thorough additions of full 1,344-permutation `AGL(3,2)` canonicalization across all 1,935 $C_{r_0}$ states (`cross_check_full_1344=True`), direct subset evaluation through $m=9$ for all five multipliers, and exact bigint iteration up to $m_0^{\mathrm{cert}}=1{,}123$ on $C_{11}$. While already hedged as "machine-dependent," readers running Python 3.14.10 may wonder if the script stalled past 45 seconds.
- **Recommended fix:** Update [`README.md#L22`](../README.md#L22) to a wider range such as `typically ~30–100 seconds` (or `~15–100 seconds, depending on CPU`).

### 2. `[NOTE]` Pre-release `v1.0.0` GitHub tag dependency in Zenodo metadata
- **Location:** [`.zenodo.json#L101-L104`](../.zenodo.json#L101-L104)
- **Details:** `related_identifiers` links `https://github.com/Quantyra/apn-optimal-stabilizer-magic/tree/v1.0.0` with `"relation": "isSupplementedBy"`. This is consistent with `"version": "1.0.0"` in [`.zenodo.json#L14`](../.zenodo.json#L14) and [`CITATION.cff#L9`](../CITATION.cff#L9), and standard for a release-ready bundle.
- **Recommended fix:** As a release-pipeline step (no source edit needed), ensure tag `v1.0.0` is published on GitHub prior to or simultaneously with Zenodo deposition so the URL resolves cleanly.

### 3. `[NOTE]` Minor optional metadata/LaTeX polish (non-defective)
- **Locations:** [`manuscript.tex#L75`](../manuscript.tex#L75), [`manuscript.tex#L200`](../manuscript.tex#L200), [`manuscript.tex#L226`](../manuscript.tex#L226); [`.zenodo.json#L50-L54`](../.zenodo.json#L50-L54)
- **Details:** Three LaTeX labels (`eq:energy-def`, `sec:apn`, `eq:per-a-energy`) are defined without being `\ref`/`\eqref`-cited in the manuscript (all 42 labels are unique and all citations/references resolve with zero warnings). In `.zenodo.json`, all 14 arXiv-hosted citations plus the companion Zenodo DOI (`10.5281/zenodo.25136196`) are listed under `related_identifiers`; the published journal DOI of Liu–Low–Yin (`10.1088/2058-9565/ae3028`, cited in [`manuscript.tex#L681`](../manuscript.tex#L681)) is represented via its arXiv DOI (`10.48550/arXiv.2502.17550`) and named in the HTML description—consistent with how the other journal-published arXiv papers are represented.
- **Recommended fix:** No change required; optionally add `10.1088/2058-9565/ae3028` to `.zenodo.json` only if you choose to list journal DOIs alongside arXiv DOIs uniformly.

---

## Audit Matrix: Core Contributions, Attribution, and Code-to-Manuscript Fidelity

| Area | Audited Sources | Status | Notes |
|---|---|---|---|
| **Prior-work attribution & non-claims** | [`manuscript.tex#L45-L70`](../manuscript.tex#L45-L70), [`manuscript.tex#L154-L156`](../manuscript.tex#L154-L156), [`manuscript.tex#L598-L708`](../manuscript.tex#L598-L708), [`README.md#L7-L18`](../README.md#L7-L18), [`.zenodo.json#L5`](../.zenodo.json#L5) | **PASS** | Cleanly distinguishes Liu & Xu `arXiv:2608.22017` (v1/v2 CWS title & v3 Dec 2026 retitling; v1 Theorems 1 & 2), companion `arXiv:2609.06177` (Sep 2026; Dicke/twisted quantum-double/group-multiplication states vs. integer ripple-carry $|\Gamma_{r_0,m}\rangle$), Arunachalam & Dutt `arXiv:2408.06289v3` Lemma 3.2, Cuffaro–Fuchs `arXiv:2412.21083` (qudit WH-SIC $\log_2(5/2)$ at $d=4$) vs. Liu–Low–Yin QST 2026 (`arXiv:2502.17550`, numerical $\ln(16/7)$) and Shen–Yin–Zhang `arXiv:2611.08586` Appendix C (exact base-2 $\log_2(16/7)$ proof on all 2-qubit pure states), Haug–Piroli `arXiv:2303.10152` Eq. (41), Bravyi et al., Dehaene–De Moor, Shoup 1990, Nyberg 1993/1994, Carlet 2021, and prior companion `10.5281/zenodo.25136196`. All 20 `\bibitem` entries are cited and strictly alphabetized. |
| **Prop. 1–3 & Remark 1** | [`manuscript.tex#L86-L198`](../manuscript.tex#L86-L198), [`verify.py#L229-L541`](../verify.py#L229-L541) | **PASS** | Word-RAM $O(E_\oplus(T))$ / deterministic $O(n E_\oplus(T)\log(2M))$ costs, strict convexity of $h(x)=\ln((2^x+1)/2)$, Remark 1 $S^2=15I+2\sqrt{5}S$ non-attainability at $b=2$, Dehaene–De Moor affine-subspace fidelity formula, and Haug–Piroli $\alpha=2$ Jensen derivation $\Fstab^4 \le 2^{-M_2} \implies \xi \ge 2^{M_2/4}$ are all mathematically sound and cross-checked by Walsh, direct Hermitian operator $P_{a,b}$, affine-cube, and literal $T^8$ $\mathrm{RM}(1,3)$ enumeration. |
| **Thm. 1, Thm. 2 & Cor. 1** | [`manuscript.tex#L222-L357`](../manuscript.tex#L222-L357), [`verify.py#L548-L990`](../verify.py#L548-L990) | **PASS** | Four-pair involution bound $E_\oplus(T_{f,a}) \ge 6s(a)^2 - 8s(a)$ ($a\neq 0$), APN fidelity dichotomy $\frac{9}{4}\cdot 2^{-m}$ vs. $\ge 4\cdot 2^{-m}$ (with $m\ge 5$ upper-endpoint attainment explicitly left open), exact 16-amplitude $(I\otimes HX\otimes X\otimes X)|\Gamma_{k^3,2}\rangle = |0\rangle|\mathrm{CCZ}\rangle$, universal triple-plane stabilizer decomposition $\xi(|T\rangle)\le 4M/9$ ($M\ge 3$), and 4-triple affine-plane collapse yielding exact iff $\xi(|T\rangle)=4M/9 \iff T$ Sidon and $\xi(|\Gamma_f\rangle)=\frac{4}{9}2^m \iff f$ APN are airtight and verified on exact finite instances (including $4^n$ Pauli stabilizer checks for $n\le 4$). |
| **Thm. 3 & Tables 1–2** | [`manuscript.tex#L361-L456`](../manuscript.tex#L361-L456), [`verify.py#L551-L659`](../verify.py#L551-L659), [`verify.py#L996-L1085`](../verify.py#L996-L1085) | **PASS** | Exact even-$m$ $\mathbb{F}_4$-coset formulas ($E_\oplus = 3M^2+6M-8$, $N_8 = 7M^2+50M-56$), zero-calculus decay ratio $\le 99/152$, uniform linear-fraction $\kappa < 1/\log_2 7$ bound, $m=6$ partition-sensitive $r\ge 7$ exclusion ($\frac{8}{5}(4/3)^6 > 31{,}816/64^2$), and 100% of Table 1 (8 rows $\times$ 2 families) and Table 2 (10 $b$-values) entries match `verify.py` literal fixtures with 0 mismatches. |
| **Thm. 4–5, Lemma 1 & Table 3** | [`manuscript.tex#L458-L586`](../manuscript.tex#L458-L586), [`verify.py#L1092-L1620`](../verify.py#L1092-L1620) | **PASS** | Exact $S_4$ ($B_{r_0}$) and $\mathrm{Aut}(\mathrm{RM}(1,3))=\mathrm{AGL}(3,2)$ ($C_{r_0}$) carry automata, full 1,344-permutation canonicalization (1,935 states), direct lumpability checks, end-to-end brute-force agreement past BFS depths (`4,6,6,8,8` through `m=9`), exact $m=1$ boundary ($N_8=16$), all 10 exact integer certificate numerators $v_0$ and full-vector SHA-256 digests, all zero-gap sweeps ($b=1$ and $b\le 2$, up to $m_0^{\mathrm{cert}}=1{,}123$), and the 8-qubit $|\Gamma_{3,3}\rangle$ open-boundary MPS rank witness (ranks `(2,2,3,3,4,3,2)`, unique rank-$\le 3$ triple `{k0,y0,y1}`) all match Table 3 and prose with 0 mismatches. |
| **Metadata, Lean plan & AST safeguard** | [`.zenodo.json`](../.zenodo.json), [`CITATION.cff`](../CITATION.cff), [`lean-certification-plan.md`](../lean-certification-plan.md), [`verify.py#L123-L161`](../verify.py#L123-L161) | **PASS** | Exact title/author/ORCID (`0009-0002-9123-7435`)/version (`1.0.0`)/date (`2026-12-17`)/license (`CC-BY-4.0`) alignment across all files; valid JSON and well-formed HTML description in `.zenodo.json` (0 unclosed tags, 0 unescaped `<`/`>`/`&`); CFF 1.2.0 schema-conformant fields; `lean-certification-plan.md` accurately states `formal_coverage = 0`; AST safeguard matches every enumerated form documented in `README.md`/`manuscript.tex`/`verify.py`, and `verify.py` uses zero runtime floats (even `time.perf_counter_ns()` uses `//`). |

---

## Actual Verification Scope, Commands, Outputs, and Limitations

### 1. Frozen Manifest Integrity (Verified Pre- and Post-Audit)
All 10 files in `<FROZEN_SNAPSHOT>` matched the expected SHA-256 hashes identically before and after all verification commands (0 modified files, 0 stray files/directories such as `__pycache__`):

| File | Size (bytes) | Verified SHA-256 |
|---|---:|---|
| [`.gitattributes`](../.gitattributes) | 32 | `3131783d82f971e1a661deab7c0888410a6cdf225968b5a0989816e70a1878c6` |
| [`.gitignore`](../.gitignore) | 37 | `b2c0e0e54979e75cc2929ab14d3cd72c06cdd84c0f781455889a54f0fa8ac9c6` |
| [`.zenodo.json`](../.zenodo.json) | 9,333 | `4ad7296e62a15dfa8823a92970625c9015c63e7836e0c05cdbdf00bc21020515` |
| [`CITATION.cff`](../CITATION.cff) | 1,232 | `0dd0ad00efd3e958d0863de34c22fdb512d1dce977b14c19e32c556fec32b8a5` |
| [`LICENSE`](../LICENSE) | 18,656 | `9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94` |
| [`README.md`](../README.md) | 13,912 | `3e33ff11c16cf3ea07e4402b6424ef8ce3ec7ccd5a29043a4e87f23b2634cc00` |
| [`lean-certification-plan.md`](../lean-certification-plan.md) | 11,473 | `81b9afb0608761f0932f920c762d6d09d043604b362af46f8ae319932569ba39` |
| [`manuscript.pdf`](../manuscript.pdf) | 268,599 | `15bbffe8e00a3012a16c93ad9d1e364e7e0af3339f3c0120f20cdc12ed00c860` |
| [`manuscript.tex`](../manuscript.tex) | 98,478 | `91082014976841da12272f5d874659093f97b47a0359f42dfb401fdfbaaf2fe6` |
| [`verify.py`](../verify.py) | 75,843 | `1f2c5c1a8af29f629120bd2ffe3f77b5e2548b3ff40f72ea969273f22699e5bf` |

### 2. Live Exact Python Verification (`Python 3.14.10`)
- **Command 1 (required, optimized mode):** `python -O -u -B -W error verify.py` (working directory: frozen copy)
  - **Exit code:** `0`
  - **Runtime:** `97200 ms` (internal script timer) / `97950 ms` (wall clock; ran concurrently with Tectonic)
- **Command 2 (second documented mode, solo):** `python -u -B -W error verify.py` (working directory: frozen copy)
  - **Exit code:** `0`
  - **Runtime:** `87087 ms` (internal script timer) / `87950 ms` (wall clock)
- **Key verified stdout lines (identical across both runs):**
  - `PASS: 0 asserts, 0 float literals, 0 '/' or '/=' ops, 0 negative pow literals, 0 math/random/operator imports.`
  - `Exact 16-amplitude check (I tensor HX tensor X tensor X)|Gamma_{k^3,2}> == |0>|CCZ> & 2^{-M_2}=11/32: PASS`
  - `Exhaustive m=2 (all 256 funcs x 307 affine subspaces of F_2^4): exact 9/16 vs 1 dichotomy PASS`
  - `Corollary 1 triple-plane decomposition & non-Sidon collapse (Sidon/APN exact xi=4M/9; non-Sidon strict: m=2 inv<=1, M=5<=9/5, m=3 swap<=3025/882<32/9): EXACT PASS`
  - `Universal factor-count bounds: APN r<=6 (all even n), b_min>=2 => r<=4, b_min>=5 => r<=2; even-inv r<=6 for ALL even m>=6 (m=6 exact: 32768/3645 > 3977/512) PASS`
  - `B_13: states=592 (depth=8), direct m=0..9 + S_4 lumpability EXACT, mu=103/20, v_0=642350073 (sha256=dd2878802584.., K~642.35, t*=1551), xi = Omega(2^(0.10590 n)) PASS`
  - `C_11: states= 595 (depth=8), direct m=0..9 + AGL(3,2) 1344 & lumpability EXACT, mu=127/20 < 32/5, v_0=1063285555 (sha256=d5dfa55f3f41.., K~1063.29, t*= 947), C-xi = Omega(2^(0.16665 n)), ZERO-GAP b<=2 for ALL m>=94 (n=2m+4>=192; sweep 94..1123, cert >=1123) [also zero-gap b=1: m>=14 (n>=32; cert >=76)] PASS`
  - `C_13: states=1128 (depth=8), direct m=0..9 + AGL(3,2) 1344 & lumpability EXACT, mu=63/10 < 32/5, v_0=1553809249 (sha256=fa9fd0ffb7bf.., K~1553.81, t*= 950), C-xi = Omega(2^(0.16808 n)), ZERO-GAP b<=2 for ALL m>=75 (n=2m+4>=154; sweep 75..583, cert >=583) [also zero-gap b=1: m>=15 (n>=34; cert >=75)] PASS`
  - `Exact 8q open-boundary MPS witness |Gamma_{3,3}>: interleaved (y0,k0,...,y4) ranks=[2,2,3,3,4,3,2]; unique rank<=3 3-qubit subset={k0,y0,y1} => min open-boundary single-qubit bond dim = 4 > r_0=3 PASS`
  - `ALL EXACT VERIFICATION CHECKS PASSED (97200 ms).` / `ALL EXACT VERIFICATION CHECKS PASSED (87087 ms).`

### 3. Isolated Deterministic PDF Rebuild (`Tectonic 0.17.0`)
- **Tool:** `tectonic` (`Tectonic 0.17.0`)
- **Environment:** `SOURCE_DATE_EPOCH=1797465600` (`2026-12-17T00:00:00Z`), executed in isolated temp directories under `%TEMP%` (cleaned up afterward) with only `manuscript.tex` copied in.
- **Run 1 (`tectonic manuscript.tex`):**
  - **Exit code:** `0` | **Wall time:** `18,358 ms` | **Size:** `268,599 bytes` (`21 pages`)
  - **Rebuilt SHA-256:** `15bbffe8e00a3012a16c93ad9d1e364e7e0af3339f3c0120f20cdc12ed00c860`
  - **Bit-for-bit match with frozen `manuscript.pdf`:** `True`
- **Run 2 (`tectonic --keep-logs manuscript.tex`):**
  - **Exit code:** `0` | **Wall time:** `18,384 ms` | **Rebuilt SHA-256 match:** `True`
  - **Full `manuscript.log` inspection (421 lines):** **0 TeX warnings**, **0 Overfull/Underfull hbox/vbox warnings**, **0 undefined references/citations**, **0 rerun warnings** (`Output written on manuscript.xdv (21 pages, 199652 bytes)`).
  - *(Note: Windows Tectonic emits a benign local host stderr line `Fontconfig error: Cannot load default config file: No such file: (null)` while still exiting 0 and producing the identical PDF.)*

### 4. Hygiene, PDF Stream Inspection, and Leak Scan
- **Text hygiene (all 9 text files):** `utf8=True`, `no_bom=True`, `lf_only=True`, `ends_lf=True`, `ends_2lf=False`, `trail_ws_lines=0` across all 9 files.
- **Leak scan (all 9 text files):** **0 hits** for local paths (`<local-path-and-token-leak-pattern>`, `<macos-home-prefix>`, `/home/`, `<local-path-and-token-leak-pattern>`, `QuantyraTools`, `SpaceProofs`, `bqp-standalone-release`, `round-0`, `scratch`), AI tool/vendor names, tokens/secrets, `TODO`/`FIXME`, or private email addresses.
- **PDF raw & FlateDecode inspection (`manuscript.pdf`):** All **81/81** FlateDecode streams decompressed cleanly; verified `/Type /Page` count = `21`, `/CreationDate(D:20261217000000-00'00')`, `/Creator(LaTeX with hyperref)`, `/Producer(xdvipdfmx (0.1))`, UTF-16BE `/Title` and `/Author` match `manuscript.tex`, and all 17 embedded `/URI` links match the manuscript's ORCID/arXiv/DOI links. **0 leak hits** in non-stream PDF objects and all 81 decompressed streams (and 0 in UTF-16BE metadata strings).

### 5. Explicit Limitations (Not Performed in This Lens)
- **Primary-literature web verification** (live lookup of external arXiv PDFs/abstracts/appendices such as `arXiv:2608.22017`, `arXiv:2609.06177`, `arXiv:2611.08586`, `arXiv:2408.06289v3`, `arXiv:2502.17550`) was intentionally not performed here, as external literature verification is assigned to the Grok lens; citations were audited for internal consistency across all 6 files only.
- **Multi-version Python testing:** Only `Python 3.14.10` was executed locally (`Python 3.10`–`3.13` were audited statically for stdlib/syntax compatibility, including `int.bit_count()` introduced in 3.10, `from __future__ import annotations`, and integer string-conversion limits, rather than executed live).
- **YAML parser validation:** `PyYAML` is not installed in the system Python environment, so [`CITATION.cff`](../CITATION.cff) was validated by manual line-by-line inspection against the CFF 1.2.0 schema rather than an automated `cffconvert` validator.
- **Visual page rendering & formal theorem proving:** PDF pages were audited via TeX log box/warning inspection and stream/metadata extraction rather than rasterized visual inspection; no Lean 4 formalization exists (`formal_coverage = 0`).
