# Exact APN-Optimality of Stabilizer Rényi-2 Magic on Boolean Graph States and Zero-Gap All-$n$ Carry-Automaton Block-Product Impossibility

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md)

## Summary

This standalone preprint package establishes exact cryptographic characterizations of stabilizer Rényi-$2$ magic $M_2$ and stabilizer fidelity $F_{\mathrm{stab}}$ on reversible Boolean computational-graph states, together with zero-gap all-$n$ carry-automaton integer certificates ruling out global Clifford block-product factorizations on periodic multiplication-graph states:

1. **Subset-state Gowers-$U^3$ / $\mathrm{RM}(1,3)$ identity, partition-agnostic Clifford block ceilings, and additive-energy extent bounds (Propositions 1–3):** Proves $2^{-M_2(|T\rangle)} = |T|^{-4} N_8(T) = 2^{4n}|T|^{-4}\|1_T\|_{U^3(\mathbb{F}_2^n)}^8$ computable in $O(E_\oplus(T))$ operations, establishes the strict convexity of $h(x)=\ln((2^x+1)/2)$ ($h(0)=0$) to prove $M_2(C\bigotimes_{j=1}^r|\phi_j\rangle)\le \frac{n}{b}\log_2((2^b+1)/2)$ for arbitrary non-dividing partitions of block size $\le b$ along with the universal factor-count lower bound $2^{-M_2}\ge(2/(1+2^{-b_{\min}}))^r 2^{-n}\ge(4/3)^r 2^{-n}$, and proves $F_{\mathrm{stab}}(|T\rangle)\le E_\oplus(T)^{1/3}/|T|$ over all complex stabilizer states $\mathrm{Stab}_n$.
2. **Exact APN-optimality of $M_2$ on reversible Boolean graph states (Theorem 1):** Proves for every $m\ge 1$ ($M=2^m, n=2m$) and every function $f\colon\mathbb{F}_2^m\to\mathbb{F}_2^m$ (bijective or not) that $E_\oplus(T_f)\ge 3M^2-2M$, $N_8(T_f)\ge 7M^2-6M$, and $M_2(|\Gamma_f\rangle)\le 2m-\log_2(7-6\cdot 2^{-m})$, with equality in all three bounds if and only if $f$ is Almost Perfect Nonlinear (APN, $\delta(f)=2$).
3. **Sharp APN stabilizer-fidelity dichotomy and near-tight extent (Theorem 2):** Proves for every $m\ge 2$ that $F_{\mathrm{stab}}(|\Gamma_f\rangle)=\frac{9}{4}\cdot 2^{-m}$ if $f$ is APN whereas $F_{\mathrm{stab}}(|\Gamma_f\rangle)\ge 4\cdot 2^{-m}$ (a universal factor-$16/9$ spectral gap) whenever $f$ is not APN, pinning $\frac{4}{9}\cdot 2^{n/2}\le \xi(|\Gamma_f\rangle)\le 2^{n/2}$ for every APN function (attained with exact equality $\xi=16/9$ at $m=2$ for $k^3$, where $|\Gamma_{k^3,2}\rangle\cong |0\rangle\otimes|\mathrm{CCZ}\rangle$).
4. **Closed-form Gold and AES-inversion families and all-$b$ / linear-fraction / factor-count Clifford impossibility (Theorem 3):** Derives exact APN equality for Gold power maps $k^{2^i+1}$ ($\gcd(i,m)=1$, all $m\ge 2$) and odd-dimensional AES inversion $k^{2^m-2}$, plus exact $\mathbb{F}_4$-coset formulas $E_\oplus=3M^2+6M-8$ and $N_8=7M^2+50M-56$ for all even $m\ge 2$ (including the literal $16$-qubit AES-$8$-bit S-box polynomial $x^8+x^4+x^3+x+1$). Proves unique zero-gap thresholds $n_0(b)=2m_0(b)\ge 2b+2$ beating every fixed-$b$ and linear-fraction ($b\le cn$, $c<1/\log_2 7\approx 0.3562$) Clifford block-product ceiling, and forbids any global Clifford factorization into $r\ge 7$ non-empty factors of arbitrary sizes (or $r\ge 5$ of size $\ge 2$, or $r\ge 3$ of size $\ge 5$).
5. **Zero-gap all-$n$ carry-automaton integer proofs on periodic multiplication-graph states $|\Gamma_{r_0,m}\rangle$ (Theorems 4–5):** Constructs exact $S_4$-lumped ($B_{r_0}$: $11,42,104,361,592$ states) and $1{,}344$-element $\mathrm{AGL}(3,2)$-lumped ($C_{r_0}$: $12,55,145,595,1{,}128$ states) carry-automaton transfer matrices for $r_0\in\{3,5,7,11,13\}$ and pairs them with $100\%$ zero-float pure-integer Neumann-series certificates ($S_0=10^6$) and exact bigint sweeps to prove simultaneously for all $m\to\infty$: exact middle-cut Schmidt rank $2^m$, exponential stabilizer extent ($\xi\ge\Omega(2^{0.10590n})$ at $r_0=13$), and zero-gap global Clifford block-product impossibility for $b=1$ ($r_0=7$, all $m\ge 29$, $n\ge 61$; $r_0=11$, $m\ge 14$, $n\ge 32$; $r_0=13$, $m\ge 15$, $n\ge 34$) and $b\le 2$ ($r_0=11$, all $m\ge 94$, $n\ge 192$; $r_0=13$, all $m\ge 75$, $n\ge 154$).

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Because all states studied here are prepared by polynomial-size classical reversible circuits acting on $|0\dots 0\rangle|+\dots +\rangle$, they sharpen the *state-complexity meta-barrier*: static intermediate-state entanglement, stabilizer extent, and stabilizer Rényi-$2$ magic lower bounds alone cannot separate $\mathrm{BPP}$ from $\mathrm{BQP}$. Nothing in this package proves unconditional classical simulation or circuit lower bounds, nor resolves the existence of APN permutations in even dimensions $m\ge 8$.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; this package is **not** Lean-formalized (see [`lean-certification-plan.md`](lean-certification-plan.md)) and has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages; tested on Python 3.14.10 and Python 3.13.7; runtime ~7–10 seconds):

```bash
python -O -u -B -W error verify.py
```

`verify.py` runs in **100% zero-float pure integer / `Fraction` arithmetic** (verified by an internal AST self-audit confirming zero `assert` statements, zero `float` literals, zero `/` true-division operators, and zero `math` imports). It independently reproduces every direct $4^n$ Pauli-sum cross-check ($m=2,3,4$ and $|\Gamma_{3,1}\rangle,|\Gamma_{3,2}\rangle$), every $\mathrm{RM}(1,3)$ $8$-tuple cross-check, exhaustive $m=2$ ($256$ functions $\times$ $307$ affine subspaces) and $m=3$ ($26{,}387$ affine subspaces) fidelity checks, all Gold and AES-inversion identities for $m=2\dots 9$, all sharp integer thresholds $n_0(b)$ and factor-count inequalities, all ten $S_4$/$\mathrm{AGL}(3,2)$ carry-automaton transfer matrices and brute-force checks, all ten zero-float integer Neumann-series certificates, and all zero-gap bigint sweeps up to $m_0^{\mathrm{cert}}=1{,}123$ ($n=2{,}250$ qubits).

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0 (`SOURCE_DATE_EPOCH=1797465600`, corresponding to `2026-12-17T00:00:00Z`; 14 pages; SHA-256 `3C454C5CDA607762EBB5E08AA763E5553F508826E6959F8D131C0CA0E4BAF8C9`, reproducible bit-for-bit on the same TeX bundle):

```bash
SOURCE_DATE_EPOCH=1797465600 tectonic manuscript.tex
```

On Windows PowerShell:

```powershell
$env:SOURCE_DATE_EPOCH="1797465600"; tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).
