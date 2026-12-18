I'll start with targeted literature searches on the cited arXiv IDs, theorem attributions, and title versions, using snippets only.

The first pass confirmed several core citations and left the companion paper, the December 2026 retitle, and a few lemma numbers unchecked. I'll run those alternate queries and read the omitted theorem section.

**Verdict: GO-WITH-NOTES**

`BLOCKER: 0 | MAJOR: 0 | MINOR: 1`

Ordinary BPP versus BQP is stated as strictly open in the abstract, Section 5, `README.md`, `CITATION.cff`, `.zenodo.json`, and `lean-certification-plan.md`, with the informal AI-assisted, non-Lean, non-peer-reviewed status (`formal_coverage = 0`). Those disclosures match the theorems. No overclaim separates BPP from BQP, even-dimensional APN permutations for \(m\ge 8\) stay open, and the quantifiers of Theorems 1–3 and Corollary 1 survived the edge checks below.

## Findings

### 1. MINOR — Arunachalam–Dutt “Lemma 3.2” of v3 is not confirmed

**Where:** abstract; Proposition 1 (`prop:gowers-u3`); Section 5 attribution; bibliography item `ad24`. Same locator in `README.md`, `.zenodo.json`, and `lean-certification-plan.md`.

The manuscript attributes the quantum-state Gowers-\(U^3\) fourth-moment identity to arXiv:2408.06289**v3**, Lemma 3.2. Search confirms the paper: Srinivasan Arunachalam and Arkopal Dutt, “Polynomial-time tolerant testing stabilizer states”; v1 on 12 Aug 2024; v3 on 12 Nov 2024, described as combining v2 with arXiv:2410.22220. In the v1 PDF, Lemma 3.2 is the scalar identity \(\|f\|_{U^3}^8=\mathbb{E}_y\sum_\alpha|\hat f_y(\alpha)|^4\) for \(f:\{0,1\}^n\to\mathbb{C}\). That is the right Fourier ancestor of the subset-state scaling. The retrieved page is not a numbered qubit-state lemma equating \(2^{-M_2(|\psi\rangle)}\) to a state Gowers norm. v3 snippets show later labels (Lemma 4.1) and do not repeat “Lemma 3.2”.

Proposition 1 is proved from scratch, and the manuscript says later results do not depend on external lemma numbers. Authors, year, title, and arXiv id are right.

**Fix:** Cite the identity by statement, and either drop the v3 lemma number or re-pin it after checking the post-2410.22220 numbering.

### 2. NOTE — v3 retitle of arXiv:2608.22017 and companion id arXiv:2609.06177 were not surfaced

**Where:** items `lx26`, `lx26b`; Section 5; abstract and introduction; `.zenodo.json`.

**Confirmed from v1 PDF/HTML:** Yuan Liu and Ke-Mi Xu, “Quantifying Nonstabilizerness of Codeword-Stabilized Codes”, arXiv:2608.22017v1 (22 Aug 2026). An aggregator records a 19 Oct 2026 v2 under that same CWS title. Theorem 1: for \(|C|=2^k\), \(M_2(|C\rangle)\le 3k-\log_2(7\cdot 2^k-6)\), equality iff \(C\) is Sidon, with \(E=3m^2-2m\) and \(E^{(1)}=7m^2-6m\). This rewrites as \(2m-\log_2(7-6\cdot 2^{-m})\). The cube graph \(\{(x,x^3)\}\) is the Sidon example. Theorem 2 in that HTML is the phase-optimized capacity \(3k-\log_2(6\cdot 2^k-6)\), exceeding the flat benchmark by \(\log_2(7/6)+O(2^{-k})\). That matches the manuscript’s v1 Theorem 1 and v1 Theorem 2 pins.

**Not surfaced, and not treated as nonexistent:** the December 2026 retitle “Quantifying nonstabilizerness of quantum codes from difference structure and cubic phases”; a v3 abstract summarizing Dicke, twisted quantum-double, and group-multiplication states; any hit on arXiv:2609.06177 or “removing the inert background”. An aggregator paragraph on the 2608.22017 page does describe a paper whose main families are Dicke states, cubic-phase / twisted quantum doubles (saturated by \(D_4\)), and group-multiplication states, and which calls the CWS/Sidon paper its companion. That matches the manuscript’s separation of integer ripple-carry \(|\Gamma_{r_0,m}\rangle\) from those families. The id and the v3 title string did not appear.

**Fix:** Open the live abs pages and pin v3’s date, title, and theorem numbers, and the companion’s id and title. Keep the v1 theorem pins.

### 3. NOTE — Shen–Yin–Zhang appendix heading is unverified; the mathematical attribution is supported

**Where:** Remark 1; Section 5; item `syz26`, which adds the heading “Global maximality of the \(M_2\) maximizers”.

arXiv:2611.08586, Zhi-Heng Shen, Zhewei Yin, Hao-Lin Zhang, “Magic Is in the Eye of the Measure”, submitted 5 Nov 2026. PDF text: \(M_2^{\max}=\log_2(16/7)\approx 1.193\) on 480 states, proved in Appendix C to be the global maximum, with those 480 states the only maximizers. The exact appendix title string was not in the snippets.

**Fix:** Cite “Appendix C” without a subtitle unless the heading is checked.

### 4. NOTE — Liu–Xu also state an extent lower bound \(2^{M_2/2}\)

**Where:** Proposition 3(2); Section 5 attribution of Haug–Piroli eq. (41) plus Bravyi et al.

Liu–Xu v1 HTML says that by their Eq. (43) no state of nonstabilizerness \(M_2\) has extent below \(2^{M_2/2}\), and that a codeword decomposition attains \(2^{M_2/2}\sqrt{7}\) on Sidon codes. Hypotheses were not visible (all pure states, subset states only, or another extent). It does not contradict Corollary 1: for large Sidon \(M\), \(2^{M_2/2}\sim M/\sqrt{7}\approx 0.378M < 4M/9\approx 0.444M\).

Haug–Piroli, Quantum 7, 1092 (2023), arXiv:2303.10152v2, equation (41) is \(M_n\le\frac{2n}{n-1}D_{\min}\) with \(D_{\min}=-\log F_{\mathrm{STAB}}\). At index 2 the factor is 4, matching \(F_{\mathrm{stab}}^4\le 2^{-M_2}\) when \(\log\) is base 2. Their Jensen proof stands on its own. Bravyi, Browne, Calpin, Campbell, Gosset, and Howard, Quantum 3, 181 (2019), arXiv:1808.00128, is the right extent paper; snippets emphasize stabilizer rank. “Definition 3” was not on the retrieved pages. The MPS paper (arXiv:2207.13076) is not swapped with the monotone paper.

**Fix:** One sentence distinguishing Liu–Xu Eq. (43) from the Haug–Piroli plus \(\xi\ge 1/F_{\mathrm{stab}}\) route. Re-check “Definition 3”.

### 5. NOTE — Zenodo 10.5281/zenodo.25136196 did not resolve

**Where:** item `fredriksen26`. Used as a see-also for multi-controlled and overlapping-CCZ extent. The \(m=2\) values \(F_{\mathrm{stab}}(|\mathrm{CCZ}\rangle)=9/16\) and \(\xi=16/9\) are re-derived in Theorem 2(3) and Corollary 1. Search returned an unrelated record (25143635). A miss on a mid-December 2026 deposit is not non-existence.

**Fix:** Confirm the public record and title before relying on the DOI.

### 6. NOTE — Search silence is not a novelty certificate

Liu–Xu v1 snippets give flat Sidon \(M_2\), the phase-optimized maximum, coset invariance, Kerdock, and a transversal-gate tradeoff. They do not state \(F_{\mathrm{stab}}(|T\rangle)=9/(4|T|)\) or \(\xi(|T\rangle)=4|T|/9\). The inequality \(E_\oplus(T_{f,a})\ge 6s(a)^2-8s(a)\) does not appear there. The manuscript’s “to our knowledge” and “closely related to the affine-plane counting framework” are appropriately hedged. Silence, especially on a December 2026 v3, does not prove those statements are new.

## Prior-work checks that matched

| Source | Manuscript claim | Snippet result |
| --- | --- | --- |
| Leone, Oliviero, Hamma | \(M_2\), PRL 128, 050402 (2022), arXiv:2106.12587 | Title, authors, journal, year, and arXiv match. |
| Liu, Low, Yin | Numerical \(\ln(16/7)\approx 0.827\), 480 WH-MUB fiducials; QST 11 (2026) 015035; arXiv:2502.17550; DOI 10.1088/2058-9565/ae3028 | Journal abstract matches. Numerical evidence only. The manuscript does not attribute the proof to them. \(\log_2(16/7)\approx 1.193\) is the same quantity in base 2. |
| Cuffaro, Fuchs, arXiv:2412.21083 | Qudit WH entropy, maximizers are WH-SICs, \(\log_2((d+1)/2)\) (\(\log_2(5/2)\) at \(d=4\)) | Their Theorem 1 is that \(\alpha\ge 2\) bound, equality iff WH-SIC. Distinct from the two-qubit Pauli maximum. The manuscript’s separation is right. |
| Haug, Piroli | Eq. (41); Quantum 7, 1092 (2023) | Confirmed on the v2 HTML. |
| Gross, Nezami, Walter | CMP 385 (2021), 1325–1393, arXiv:1712.08628 | Journal reference on the abs page matches. |
| Shoup | Math. Comp. 54, no. 189 (1990), 435–447; deterministic polynomial time in small characteristic | Matches. Over \(\mathbb{F}_2\) that is the case the circuit discussion uses. |
| Nyberg | EUROCRYPT ’93, LNCS 765, 1994, pp. 55–64 | Conference 1993, publication year 1994, pages and volume match. |
| Carlet | Cambridge, 2021, Chapter 11, §11.3 | §11.3 is “Almost perfect nonlinear and almost bent functions”. APN graphs are the Sidon sets that meet every vertical line once. |
| Gold | APN of \(k^{2^i+1}\) when \(\gcd(i,m)=1\) | The kernel argument only claims APN, not almost-bentness for even \(m\). |
| Bravyi et al. | Extent, \(\xi\ge 1/F_{\mathrm{stab}}\), \(\xi(|\mathrm{CCZ}\rangle)=16/9\) | Paper identity confirmed. The CCZ numbers are re-derived at \(m=2\). |

Grewal–Iyer–Kretschmer–Liang (ITCS 2023, arXiv:2209.14530; STOC 2024, arXiv:2304.13915), Dehaene–De Moor (PRA 68, 042318, 2003), Gold 1968 pages, and Browning–Dillon–McQuistan–Wolfe, Contemp. Math. 518 (2010), pp. 33–42, were not given dedicated queries. Nothing retrieved contradicts those lines. The \(m=6\) APN permutation is cited, and \(m\ge 8\) is left open.

## Adversarial quantifier and scope checks

No counterexample found.

- **\(m=1\).** \(|T_f|=2\) is an affine line, so \(F_{\mathrm{stab}}=1\) and \(M_2=0\). Theorem 2 starts at \(m\ge 2\). The carry boundary \(N_8=16\), \(M_2=0\) matches \(M^4=16\).
- **Sidon iff extent, \(M=3\).** A 3-set is Sidon. The fourth point of its 2-flat lies outside \(T\). The triple-plane \(\ell_1\) norm gives \(\xi\le 4M/9\), and \(F_{\mathrm{stab}}=9/(4M)\) matches from below. For a non-Sidon set, one 4-point plane replaces eight unit coefficients by one coefficient 6. Each of the four points lies in three triples, so the unnormalized sum is \(6|A\rangle\). The relative \(\xi\) gap tends to 1; the paper refuses a size-independent multiplicative \(\xi\) gap.
- **APN fidelity gap.** \((9/4)2^{-m}\) versus \(\ge 4\cdot 2^{-m}\) is a factor \(16/9\). The \(\delta=4\) cap \(4\delta^2/(4\delta-1)=64/15\) is the real relaxation of \(4\delta(s^2-s+\delta)-(4\delta-1)s^2=(s-2\delta)^2\). Leaving \(F=4\cdot 2^{-m}\) open for \(m\ge 5\), after a power-of-two check only through \(s\le 22\), is the right scope. For \(m\le 4\), \(|T|\le 16\le 22\). That finite check lives in `verify.py`, which was not run.
- **Even inversion.** One \(s=4\) slice and \(M/2-2\) slices of \(s=2\) per \(\delta_x\neq 0\) closes \(\sum_{a\neq 0}s(a)=M(M-1)\), and gives \(E_\oplus=3M^2+6M-8\), \(N_8=7M^2+50M-56\). Table 1 matches at \(m=2,4,6,8\) (\(E=64,856\); \(N_8=256,2536,31816,471496\)). At \(m=2\), \(M_2=0\) and \(F_{\mathrm{stab}}=\xi=1\); the \(\delta=4\) fidelity bracket starts at even \(m\ge 4\). The displayed \(M_2=3.3561\) at \(m=3\) equals \(\log_2(256/25)\).
- **Factor count, including \(m=6\).** \((4/3)^7>7\), \((8/5)^5>7\), and \((64/33)^3>7\) match \(4^7=16384>15309\), \(8^5=32768>21875\), and \(64^3=262144>251559\). At \(m=6\), \((8/5)(4/3)^6=32768/3645\) and \(31816/4096=3977/512\), with \(32768\cdot 512=16777216>3977\cdot 3645=14496165\). That lower bound holds for every 7-tuple of positive integers with one part at least 2, hence for every partition of 12. Grouping \(r>7\) into 7 nonempty factors preserves the exclusion. The coarse \((4/3)^7\) test fails at \(m=4\) (\(2536/256\approx 9.91\)), and the theorem does not claim \(r\ge 7\) there. Section 5’s “every even \(n\)” sentence is only for APN graphs, where \(2^n 2^{-M_2}=7-6\cdot 2^{-m}<7\).
- **Analytic ceiling versus the real two-qubit maximum.** Exceeding \(n\,g(b)\) is a sufficient impossibility test. Remark 1 says \(\log_2(5/2)\) is unattainable at \(b=2\) and that \(\log_2(16/7)\) is a stronger available test. Thresholds are not claimed to be optimal for actual Clifford decomposability. The \(b\nmid n\) step is the secant of \(h(x)=\ln((2^x+1)/2)\). The ratio bound \(R_b(m+1)/R_b(m)\le 99/152\) uses \(bx\le 3/22\) and \((1-x)^b\ge 1-bx\). The linear-fraction limit \(n(1-g(B_n))\to 1/\kappa>\log_2 7\) is the right comparison with the APN deficit.
- **Carry family.** Schmidt rank \(2^m\) is only across the output/input cut. Paired-site bond dimension \(\le r_0\) and split-qubit bond dimension \(\le 2r_0\) are stated. The \(n=8\), \(r_0=3\) witness is one open-boundary lower bound of 4. The abstract does not claim exponential MPS bond dimension in every ordering, and \(n\ge 154\) for \(b\le 2\) is only \(r_0=13\) (\(r_0=11\) is \(n\ge 192\)). The displayed exponents are consistent with \(\mu_B=103/20\) and \(\mu_C=63/10\) at the printed truncation. Neumann vectors and bigint sweeps were not re-verified.
- **Sampling versus hardness.** Gold, inversion (Shoup, Rijndael at \(m=8\), clean ancillas), and fixed multipliers have uniform polynomial reversible circuits and classical randomized polynomial-time computational-basis sampling. The meta-barrier paragraph draws only the negative conclusion those facts support.

## Disclosure consistency

The abstract, Section 5, `README.md`, `CITATION.cff`, `.zenodo.json`, and `lean-certification-plan.md` agree: BPP versus BQP strictly open; no unconditional simulation or circuit lower bound; APN permutations for even \(m\ge 8\) open; efficient preparation only for the explicit uniform families; AI-assisted informal preprint; not Lean; not human peer review. Title, author Daniel Fredriksen, ORCID `0009-0002-9123-7435`, date 2026-12-17, and CC BY 4.0 agree.

## Verification scope

**Performed:** snippet web search only. No URL fetch, no shell, no `verify.py`, no Tectonic, no git, no subagents, no edits to the frozen tree. Queries covered arXiv:2608.22017 (v1 theorem text), arXiv:2609.06177 and the inert-background / v3 title phrases, arXiv:2408.06289 v1 Lemma 3.2 and the v3 record, arXiv:2611.08586 on \(M_2\) and Appendix C, arXiv:2502.17550 and QST 11 (2026) 015035, arXiv:2412.21083 Theorem 1, arXiv:2303.10152 equation (41), PRL 128, 050402, Shoup 1990, Nyberg LNCS 765, Carlet §11.3, Gross–Nezami–Walter CMP 385 (2021), Bravyi et al. Quantum 3 (2019), and Zenodo 10.5281/zenodo.25136196.

**Hand algebra:** Sidon \(M_2\) rewrite; inversion \(E_\oplus\) and \(N_8\); Table 1 at \(m=2,3,4,6,8\); factor-count cross-multiples including \(m=6\); \(R_b\) contraction \(99/152\); linear-fraction limit; triple-plane norm and one-plane collapse; \(|\mathrm{AGL}(3,2)|=1344\).

**Not performed:** `verify.py`; Neumann certificates, SHA-256 digests, and the numerical threshold table \(n_0(b)\); PDF rebuild; a git check that the frozen tree equals commit `8969a621a3cc726ac91ee52d5721e5986c3a5a49`; dedicated re-queries of Grewal–Iyer–Kretschmer–Liang, Dehaene–De Moor, Gold 1968, and Browning–Dillon–McQuistan–Wolfe.

**Limitation:** a search miss on a December 2026 arXiv version or Zenodo record is not evidence that the item is absent. The v3 title, companion id, Shen appendix heading, Bravyi definition number, and Zenodo companion are unverified locators, not failed mathematics.
