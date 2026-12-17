# Prospective Full-Manuscript Lean 4 Certification Plan (`P032` / `S044`)

This document defines the prospective formalization target for *Exact APN-Optimality of Stabilizer Rényi-$2$ Magic on Boolean Graph States and Zero-Gap All-$n$ Carry-Automaton Block-Product Impossibility*. **Formal coverage is currently zero (`formal_coverage = 0`).** Nothing in this repository is Lean-verified or externally human peer-reviewed; ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open. This plan is a C1-first scope specification for PaperMill story `S044`.

## 1. Theorem-to-Target Map

1. **Propositions 1–3 (Subset-state Gowers-$U^3$/$\mathrm{RM}(1,3)$ identity, partition-agnostic Clifford block ceilings, and additive-energy extent bound):**
   - Formalize $M_2(|\psi\rangle) = -\log_2(2^{-n}\sum_{P\in\mathcal{P}_n}\langle\psi|P|\psi\rangle^4)$ over $\mathbb{F}_2^n\times\mathbb{F}_2^n$, the character-orthogonality proof of $2^{-M_2(|T\rangle)}=|T|^{-4}N_8(T)=2^{4n}|T|^{-4}\|1_T\|_{U^3(\mathbb{F}_2^n)}^8$, and the bijection between $3$-cubes in $T^8$ and $8$-tuples with all bit planes in $\mathrm{RM}(1,3)$.
   - Formalize the single-block Cauchy–Schwarz bound $2^{-M_2(|\phi\rangle)}\ge 2/(2^b+1)$, Clifford invariance and tensor additivity of $M_2$, strict convexity of $h(x)=\ln((2^x+1)/2)$ with $h(0)=0$ yielding $M_2(C\bigotimes_{j=1}^r|\phi_j\rangle)\le\frac{n}{b}\log_2((2^b+1)/2)$ for arbitrary partitions of block size $\le b$, and the universal factor-count lower bound $2^{-M_2}\ge(2/(1+2^{-b_{\min}}))^r 2^{-n}\ge(4/3)^r 2^{-n}$.
   - Formalize $F_{\mathrm{stab}}(|T\rangle)=\max_{A\text{ affine}}|A\cap T|^2/(|A||T|)\le E_\oplus(T)^{1/3}/|T|$ via Dehaene–De Moor's affine-quadratic stabilizer characterization and Bravyi et al.'s convex duality $\xi\ge 1/F_{\mathrm{stab}}$.
2. **Theorem 1 (Exact APN-optimality of $E_\oplus$, $N_8$, and $M_2$ on reversible Boolean graph states):**
   - Formalize $T_f=\{(f(k),k):k\in\mathbb{F}_2^m\}$, evenness of $s(a)=|T_f\cap(T_f\oplus a)|$ for $a\neq 0$, the four-pair bound $E_\oplus(T_{f,a})\ge 6s(a)^2-8s(a)\ge 4s(a)$ (exact $8$ at $s=2$ and $64$ at $s=4$), and the iff characterizations $E_\oplus(T_f)\ge 3M^2-2M$, $N_8(T_f)\ge 7M^2-6M$, and $M_2(|\Gamma_f\rangle)\le 2m-\log_2(7-6\cdot 2^{-m})$ with equality iff $\delta(f)=2$.
3. **Theorem 2 (Exact APN stabilizer-fidelity dichotomy and near-tight extent):**
   - Formalize the $2$-plane lower bounds $F_{\mathrm{stab}}(|\Gamma_f\rangle)\ge\frac{9}{4}\cdot 2^{-m}$ (every $f$, $m\ge 2$) and $F_{\mathrm{stab}}(|\Gamma_f\rangle)\ge 4\cdot 2^{-m}$ (non-APN $f$).
   - Formalize the generalized Sidon inequality $\binom{s}{2}\le\frac{\delta}{2}(2^d-1)$, the algebraic identity $4\delta(s^2-s+\delta)-(4\delta-1)s^2=(s-2\delta)^2\ge 0$, the power-of-$2$ tightening at $\delta=2$ ($s=4,5$) yielding exact $F_{\mathrm{stab}}(|\Gamma_f\rangle)=\frac{9}{4}\cdot 2^{-m}$ iff $f$ is APN, the near-tight extent bounds $\frac{4}{9}\cdot 2^{n/2}\le\xi(|\Gamma_f\rangle)\le 2^{n/2}$, and exact equality $\xi(|\Gamma_{k^3,2}\rangle)=16/9$ via Clifford equivalence to $|0\rangle\otimes|\mathrm{CCZ}\rangle$.
4. **Theorem 3 (Gold and AES-inversion closed forms and all-$b$/linear-fraction/factor-count Clifford impossibility):**
   - Formalize the finite-field APN proofs for $k^{2^i+1}$ ($\gcd(i,m)=1$) and odd-dimensional $k^{2^m-2}$ via additive Artin–Schreier trace theory, and the even-dimensional $\mathbb{F}_4$-coset formulas $E_\oplus(T_{\mathrm{inv}})=3M^2+6M-8$ and $N_8(T_{\mathrm{inv}})=7M^2+50M-56$.
   - Formalize the zero-calculus decay proof $R_b(m+1)/R_b(m)\le 99/152<1$ ($m\ge b+1$), the sharp integer threshold table $n_0(b)$, linear-fraction block impossibility $b(n)\le cn$ ($c<1/\log_2 7$), and the integer factor-count bounds ($4^7>7\cdot 3^7$, $8^5>7\cdot 5^5$, $64^3>7\cdot 33^3$, and even AES inversion at $m\ge 8$).
5. **Theorems 4–5 & Lemma 1 (Carry-automaton transfer matrices, zero-float integer Neumann-series certificates, and zero-gap all-$n$ sweeps):**
   - Formalize carry-automaton exactness and orbit lumpability under $S_4$ ($B_{r_0}$) and $\mathrm{Aut}(\mathrm{RM}(1,3))=\mathrm{AGL}(3,2)$ ($C_{r_0}$).
   - Formalize Lemma 1 (induction from $v_i\ge S_0 e_{\mathrm{end},i}$ and $q(Av)_i\le p v_i$ to $e_0^\top A^m e_{\mathrm{end}}\le (v_0/S_0)(p/q)^m$ for all $m\ge 0$).
   - Verify the ten finite integer certificate vectors $v$ and finite bigint sweeps ($r_0\in\{3,5,7,11,13\}$) by kernel reflection (`decide`/computable sparse integer arithmetic in Lean 4) to certify maximal Schmidt rank $2^m$, all-$n$ exponential stabilizer extent, and zero-gap all-$n$ Clifford impossibility for $b=1$ ($r_0=7, m\ge 29$; $r_0=11, m\ge 14$; $r_0=13, m\ge 15$) and $b\le 2$ ($r_0=11, m\ge 94$; $r_0=13, m\ge 75$).

## 2. First Falsifier & Stop Conditions

- First falsifier: any subset violating Proposition 1–3, any function $f\colon\mathbb{F}_2^m\to\mathbb{F}_2^m$ violating the Theorem 1 APN bounds or the Theorem 2 spectral gap $(\frac{9}{4}\cdot 2^{-m}, 4\cdot 2^{-m})$, any failure of $\mathrm{AGL}(3,2)$-invariance of $\mathrm{RM}(1,3)$ or exact orbit lumpability in Theorem 4, or any coordinate violating $v_i\ge S_0 e_{\mathrm{end},i}$ or $q(Av)_i\le p v_i$ in Lemma 1 / Theorem 5.
- Allowed axioms: standard Lean 4 / Mathlib axioms (`propext`, `Classical.choice`, `Quot.sound`) only; zero `sorry`/`admit`.
- Execution status: `QUEUED (C1 first, unranked)` in PaperMill; no compiler job is dispatched from manuscript preparation.
