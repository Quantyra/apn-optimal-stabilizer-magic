# Stabilizer-Fidelity Dichotomy, Strengthened Difference-Energy Bounds, and Zero-Gap Carry-Automaton Magic Certificates for Boolean Graph States

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md)

## Summary

This standalone preprint package establishes a sharp cryptographic dichotomy for stabilizer fidelity $F_{\mathrm{stab}}$, strengthened per-difference additive-energy bounds for stabilizer Rényi-$2$ magic $M_2$, partition-agnostic Clifford block-product and factor-count exclusions, and zero-gap all-$n$ carry-automaton integer certificates on computational subset states:

1. **Subset-state $\mathrm{RM}(1,3)$ formulation, partition-agnostic Clifford block ceilings, and additive-energy extent bounds (Propositions 1–3):** Building on the quantum Gowers-$U^3$ fourth-moment identity of Arunachalam and Dutt (arXiv:2408.06289, Lemma 3.3) and the subset-state intersection-energy framework of Liu and Xu (arXiv:2608.22017v3, eqs. 10, 40), records the equivalent Reed–Muller $\mathrm{RM}(1,3)$ bit-plane characterization of $N_8(T)=|T|^4 2^{-M_2(|T\rangle)}$ and its $O(E_\oplus(T))$ word-RAM / $O((1+\delta)M^2)$ evaluation cost; proves via strict convexity of $h(x)=\ln((2^x+1)/2)$ ($h(0)=0$) that $M_2(C\bigotimes_{j=1}^r|\phi_j\rangle)\le \frac{n}{b}\log_2((2^b+1)/2)$ for arbitrary non-dividing partitions of block size $\le b$ alongside the universal factor-count lower bound $2^{-M_2}\ge(2/(1+2^{-b_{\min}}))^r 2^{-n}\ge(4/3)^r 2^{-n}$; and proves $F_{\mathrm{stab}}(|T\rangle)\le E_\oplus(T)^{1/3}/|T|$ over all complex stabilizer states $\mathrm{Stab}_n$.
2. **Strengthened per-difference energy bound and APN magic specialization (Theorem 1):** Proves for every $m\ge 1$ ($M=2^m, n=2m$) and every $f\colon\mathbb{F}_2^m\to\mathbb{F}_2^m$ the tightened involution-symmetry bound $E_\oplus(T_{f,a})\ge 6s(a)^2-8s(a)$ (exact $64$ at $s(a)=4$), independently recovering as a specialization of Liu–Xu's Sidon extremality theorem (arXiv:2608.22017v3, Theorem 1) and Carlet's APN–Sidon equivalence (Definition 80) that $M_2(|\Gamma_f\rangle)\le 2m-\log_2(7-6\cdot 2^{-m})$ with equality iff $f$ is Almost Perfect Nonlinear (APN, $\delta(f)=2$).
3. **Sharp APN stabilizer-fidelity dichotomy and near-tight extent (Theorem 2):** Proves for every $m\ge 2$ that $F_{\mathrm{stab}}(|\Gamma_f\rangle)=\frac{9}{4}\cdot 2^{-m}$ if $f$ is APN whereas $F_{\mathrm{stab}}(|\Gamma_f\rangle)\ge 4\cdot 2^{-m}$ (a universal factor-$16/9$ spectral gap) whenever $f$ is not APN, pinning $\frac{4}{9}\cdot 2^{n/2}\le \xi(|\Gamma_f\rangle)\le 2^{n/2}$ for every APN map (exact at $m=2$ for $k^3$, where $(I\otimes HX\otimes X\otimes X)|\Gamma_{k^3,2}\rangle = |0\rangle\otimes|\mathrm{CCZ}\rangle$ has $\xi=16/9$).
4. **Closed-form Gold and finite-field inversion families and all-$b$ / uniform linear-fraction / factor-count exclusions (Theorem 3):** Evaluates Gold power maps $k^{2^i+1}$ ($\gcd(i,m)=1$, all $m\ge 2$) and zero-preserving finite-field inversion $f_{\mathrm{inv}}$ (including exact $\mathbb{F}_4$-coset formulas $E_\oplus=3M^2+6M-8$ and $N_8=7M^2+50M-56$ for all even $m\ge 2$, and the $16$-qubit AES field-inversion component over $\mathbb{F}_2[x]/(x^8+x^4+x^3+x+1)$ at $m=8$). Proves unique zero-gap thresholds $n_0(b)=2m_0(b)\ge 2b+2$ beating every fixed-$b$ and uniform linear-fraction ($1\le b\le cn$, $c<1/\log_2 7$) Clifford block ceiling, and excludes $r\ge 7$ Clifford tensor factors of arbitrary sizes for all APN graph states and all even-dimensional inversion states with $m\ge 6$ (using the partition-sensitive bound $\frac{8}{5}(4/3)^6 > 31{,}816/64^2$ at $m=6$).
5. **Zero-gap all-$n$ carry-automaton integer certificates on periodic multiplication-graph states $|\Gamma_{r_0,m}\rangle$ (Theorems 4–5):** Constructs exact $S_4$-lumped ($B_{r_0}$: $11,42,104,361,592$ states) and $1{,}344$-element $\mathrm{AGL}(3,2)$-lumped ($C_{r_0}$: $12,55,145,595,1{,}128$ states) carry-automaton transfer matrices for $r_0\in\{3,5,7,11,13\}$ and pairs them with pure-integer Neumann-series certificates ($S_0=10^6$) and exact bigint sweeps to prove simultaneously for all $m\to\infty$: maximal Schmidt rank $2^m$ across the $(m+c)\mid m$ output/input register cut, exponential stabilizer extent ($\xi\ge\Omega(2^{0.10590n})$ at $r_0=13$), and zero-gap global Clifford block-product impossibility for $b=1$ ($r_0=7, m\ge 29$; $r_0=11, m\ge 14$; $r_0=13, m\ge 15$) and $b\le 2$ ($r_0=11, m\ge 94$; $r_0=13, m\ge 75$).

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Our explicit Gold, finite-field inversion (given an explicit irreducible polynomial $p_m$), and fixed-multiplier families admit uniform polynomial-size classical reversible circuits and efficient classical computational-basis sampling, demonstrating that large register-cut Schmidt rank, exponential stabilizer extent, and large $M_2$ alone do not imply classical sampling hardness. Efficient preparation and sampling claims do not extend to arbitrary Boolean functions. Nothing in this package proves unconditional classical simulation or circuit lower bounds, nor resolves the existence of APN permutations in even dimensions $m\ge 8$.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; this package is **not** Lean-formalized (see [`lean-certification-plan.md`](lean-certification-plan.md)) and has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages; tested on Python 3.14.10 and Python 3.13.7; runtime is machine-dependent, typically ~10–35 seconds):

```bash
python -O -u -B -W error verify.py
python -u -B -W error verify.py
```

`verify.py` uses exact integer and rational (`Fraction`) arithmetic across all mathematical verification predicates, deterministic pure-integer sampling (`IntPRNG`), and carry-automaton certificates, backed by a syntactic AST safeguard confirming zero bare `assert` statements, zero `float` literals, zero `/` true-division operators, zero negative-exponent literals, and zero `math`/`random` imports or `.sample` calls. It reproduces every direct $4^n$ Pauli-sum cross-check, the exact 16-amplitude $(I\otimes HX\otimes X\otimes X)|\Gamma_{k^3,2}\rangle=|0\rangle\otimes|\mathrm{CCZ}\rangle$ check, every $\mathrm{RM}(1,3)$ $8$-tuple cross-check, exhaustive $m=2$ ($256\times 307$) and $m=3$ ($26{,}387$ affine subspaces, including exact expected fidelities $1/2$ and $49/64$) checks, every displayed entry and rounding interval in Tables 1, 2, and 3 (including all ten exact certificate numerators $v_0$), the $m=6$ seven-factor inversion exclusion, all ten carry automata and integer Neumann-series certificates, and all zero-gap bigint sweeps up to $m_0^{\mathrm{cert}}=1{,}123$ ($n=2{,}250$ qubits).

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0 (`SOURCE_DATE_EPOCH=1797465600`, corresponding to `2026-12-17T00:00:00Z`; 16 pages; SHA-256 `43A4DF5E5C33E717BCD460ECA470C68809BFC7921DDC9A27942752726F1A4279`, reproducible bit-for-bit on the same TeX bundle):

```bash
SOURCE_DATE_EPOCH=1797465600 tectonic manuscript.tex
```

On Windows PowerShell:

```powershell
$env:SOURCE_DATE_EPOCH="1797465600"; tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).
