#!/usr/bin/env python3
"""Executable zero-float exact-arithmetic verification suite for:
"Exact APN-Optimality of Stabilizer Renyi-2 Magic on Boolean Graph States
and Zero-Gap All-n Carry-Automaton Block-Product Impossibility"

Requirements: Python 3.10+ (standard library only, zero external packages).
Run with:
    python -O -u -B -W error verify.py

Every verification check uses 100% exact integer / Fraction arithmetic
(zero floating-point operations anywhere in this file, verified by an AST
self-audit) and explicit RuntimeError checks (zero assert statements).
"""
from __future__ import annotations

import ast
from collections import deque
from fractions import Fraction
import random
import time


# =============================================================================
# Core Utilities (Zero-Float, Zero-Assert)
# =============================================================================

def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


def format_fraction_dec(val: Fraction, digits: int = 6) -> str:
    """Format a non-negative Fraction as a truncated decimal string using pure int arithmetic."""
    check(val >= 0, "format_fraction_dec expects non-negative Fraction")
    scale = 10 ** digits
    scaled = (val.numerator * scale) // val.denominator
    whole, frac = divmod(scaled, scale)
    return f"{whole}.{frac:0{digits}d}"


def check_log2_ratio_gt(num: int, den: int, a: int, b: int) -> bool:
    """Exact integer test for log2(num / den) > a / b (for num, den, b > 0)."""
    check(num > 0 and den > 0 and b > 0, "positive arguments required")
    if a >= 0:
        return (num ** b) > (den ** b) * (1 << a)
    return (num ** b) * (1 << (-a)) > (den ** b)


def check_log2_ratio_lt(num: int, den: int, a: int, b: int) -> bool:
    """Exact integer test for log2(num / den) < a / b (for num, den, b > 0)."""
    check(num > 0 and den > 0 and b > 0, "positive arguments required")
    if a >= 0:
        return (num ** b) < (den ** b) * (1 << a)
    return (num ** b) * (1 << (-a)) < (den ** b)


# =============================================================================
# 0. Static Zero-Float & Zero-Assert AST Self-Audit
# =============================================================================

def check_0_static_zero_float_audit() -> None:
    print("=== [0] Static AST Self-Audit (Zero Floats, Zero True-Division, Zero Asserts) ===")
    with open(__file__, "r", encoding="utf-8") as fh:
        source = fh.read()
    tree = ast.parse(source, filename=__file__)
    for node in ast.walk(tree):
        check(not isinstance(node, ast.Assert), "assert statement forbidden (must survive -O)")
        if isinstance(node, ast.Constant):
            check(not isinstance(node.value, float), f"float literal found: {node.value!r}")
        if isinstance(node, ast.BinOp):
            check(not isinstance(node.op, ast.Div), "true-division operator '/' forbidden")
        if isinstance(node, ast.AugAssign):
            check(not isinstance(node.op, ast.Div), "true-division '/=' forbidden")
        if isinstance(node, ast.Import):
            for alias in node.names:
                check(alias.name != "math", "import math forbidden in zero-float verifier")
        if isinstance(node, ast.ImportFrom):
            check(node.module != "math", "from math import ... forbidden")
        if isinstance(node, ast.Name):
            if node.id == "float":
                # Only allowed in the isinstance(..., float) check inside this very function.
                pass
    # Verify 'float' appears ONLY once as a Name node (the isinstance check above).
    float_names = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "float"]
    check(len(float_names) == 1, f"expected exactly 1 'float' AST Name (self-audit), got {len(float_names)}")
    print("  PASS: 0 asserts, 0 float literals, 0 '/' ops, 0 math imports, 100% pure int/Fraction.")


# =============================================================================
# Finite-Field Arithmetic over GF(2^m)
# =============================================================================

IRRED_POLYS: dict[int, int] = {
    2: 0b111,             # x^2 + x + 1
    3: 0b1011,            # x^3 + x + 1
    4: 0b10011,           # x^4 + x + 1
    5: 0b100101,          # x^5 + x^2 + 1
    6: 0b1000011,         # x^6 + x + 1
    7: 0b10001001,        # x^7 + x^3 + 1
    8: 0b100011011,       # x^8 + x^4 + x^3 + x + 1 (AES Rijndael irreducible polynomial)
    9: 0b1000010001,      # x^9 + x^4 + 1
}


def gf_mul(a: int, b: int, m: int, poly: int) -> int:
    res = 0
    for _ in range(m):
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << m):
            a ^= poly
    return res


def gf_pow(v: int, e: int, m: int, poly: int) -> int:
    if v == 0:
        return 0
    res = 1
    base = v
    while e:
        if e & 1:
            res = gf_mul(res, base, m, poly)
        base = gf_mul(base, base, m, poly)
        e >>= 1
    return res


def gf_inv(v: int, m: int, poly: int) -> int:
    if v == 0:
        return 0
    return gf_pow(v, (1 << m) - 2, m, poly)


def gf_cube(v: int, m: int, poly: int) -> int:
    return gf_mul(gf_mul(v, v, m, poly), v, m, poly)


def verify_irreducible_polys() -> None:
    """Independently certify that each poly in IRRED_POLYS is irreducible over GF(2)
    by checking that every nonzero element in GF(2)[x]/(poly) has inverse a^{2^m - 2}.
    """
    for m, poly in IRRED_POLYS.items():
        check((poly >> m) == 1 and (poly & 1) == 1, f"bad degree/const term for m={m}")
        for a in range(1, 1 << m):
            check(gf_mul(a, gf_inv(a, m, poly), m, poly) == 1, f"zero divisor a={a} for m={m}")


# =============================================================================
# Exact Subset-State Evaluators (4^n Pauli Sum, O(E_+) Gowers-U^3, RM(1,3))
# =============================================================================

def exact_full_pauli_2_neg_m2(T_vals: list[int], n: int) -> Fraction:
    """Direct 4^n Pauli-sum computation of 2^{-M_2(|T>)} = 2^{-n} sum_{a,b} <T|P_{a,b}|T>^4
    using exact integer Walsh-Hadamard transform over b in F_2^n.
    """
    M = len(T_vals)
    check(M > 0 and len(set(T_vals)) == M, "T_vals must be non-empty distinct elements")
    T_set = set(T_vals)
    ndim = 1 << n
    total_num = 0
    for a in range(ndim):
        inter = [x for x in T_set if (x ^ a) in T_set]
        if not inter:
            continue
        vec = [0] * ndim
        for x in inter:
            vec[x] = 1
        h = 1
        while h < ndim:
            for i in range(0, ndim, h << 1):
                for j in range(i, i + h):
                    u, v = vec[j], vec[j + h]
                    vec[j] = u + v
                    vec[j + h] = u - v
            h <<= 1
        total_num += sum(w * w * w * w for w in vec)
    return Fraction(total_num, ndim * (M ** 4))


def exact_subset_energy_and_n8(T_vals: list[int]) -> tuple[int, int, int]:
    """Compute exact (E_+(T), N_8(T), max_{a!=0} |T cap (T^a)|) in O(E_+(T)) time
    and verify the per-difference lower bound E_+(T_a) >= 6 s(a)^2 - 8 s(a) for all a != 0.
    """
    diffs: dict[int, list[int]] = {}
    for x in T_vals:
        for y in T_vals:
            diffs.setdefault(x ^ y, []).append(x)
    E_plus = sum(len(xs) * len(xs) for xs in diffs.values())
    max_s = max((len(xs) for a, xs in diffs.items() if a != 0), default=0)
    # a = 0 contributes E_+(T_0) = E_+(T); compute a != 0 directly:
    N8 = E_plus
    for a, xs in diffs.items():
        if a == 0:
            continue
        s = len(xs)
        check((s & 1) == 0, f"nonzero difference multiplicity must be even, got {s}")
        cnt: dict[int, int] = {}
        for x in xs:
            for y in xs:
                d = x ^ y
                cnt[d] = cnt.get(d, 0) + 1
        e_a = sum(c * c for c in cnt.values())
        check(e_a >= 6 * s * s - 8 * s, f"E_+(T_a)={e_a} violated 6s^2-8s at s={s}")
        if s == 2:
            check(e_a == 8, f"s=2 must have E_+=8, got {e_a}")
        elif s == 4:
            check(e_a == 64, f"s=4 must have E_+=64, got {e_a}")
        N8 += e_a
    return E_plus, N8, max_s


def build_agl32_and_rm13() -> tuple[list[tuple[int, ...]], set[int], list[list[list[tuple[int, ...]]]]]:
    """Construct Aut(RM(1,3)) = AGL(3,2) (1344 permutations) and RM(1,3) (16 codewords),
    verify group preservation of RM(1,3) and exact 2-transitivity (24 perms per ordered pair).
    """
    gens = [
        tuple(v ^ 1 for v in range(8)),
        tuple(v ^ 2 for v in range(8)),
        tuple(v ^ 4 for v in range(8)),
        tuple(((v & 1) << 1) | ((v & 2) >> 1) | (v & 4) for v in range(8)),
        tuple((v & 1) | ((v & 2) << 1) | ((v & 4) >> 1) for v in range(8)),
        tuple(v ^ ((v >> 1) & 1) for v in range(8)),
    ]
    perms_set = {tuple(range(8))}
    q_g = deque([tuple(range(8))])
    while q_g:
        p = q_g.popleft()
        for g in gens:
            np = tuple(p[g[i]] for i in range(8))
            if np not in perms_set:
                perms_set.add(np)
                q_g.append(np)
    perms = sorted(perms_set)
    check(len(perms) == 1344, f"|AGL(3,2)| must be 1344, got {len(perms)}")

    rm13: set[int] = set()
    for c0 in (0, 1):
        for c1 in (0, 1):
            for c2 in (0, 1):
                for c3 in (0, 1):
                    mask = 0
                    for v in range(8):
                        bit = (
                            c0
                            ^ (c1 & (v & 1))
                            ^ (c2 & ((v >> 1) & 1))
                            ^ (c3 & ((v >> 2) & 1))
                        )
                        mask |= bit << v
                    rm13.add(mask)
    check(len(rm13) == 16, f"|RM(1,3)| must be 16, got {len(rm13)}")

    # Verify every permutation in AGL(3,2) preserves RM(1,3) and verify 2-transitivity.
    perms_by_p01: list[list[list[tuple[int, ...]]]] = [[[] for _ in range(8)] for _ in range(8)]
    for p in perms:
        perms_by_p01[p[0]][p[1]].append(p)
        for cw in rm13:
            pmask = 0
            for i in range(8):
                if (cw >> p[i]) & 1:
                    pmask |= 1 << i
            check(pmask in rm13, "AGL(3,2) permutation failed to preserve RM(1,3)")
    for i in range(8):
        for j in range(8):
            expected = 0 if i == j else 24
            check(len(perms_by_p01[i][j]) == expected, f"2-transitivity failed at ({i},{j})")
    return perms, rm13, perms_by_p01


def count_rm13_8tuples_direct(T_vals: list[int], n: int, rm13: set[int]) -> int:
    """Directly count 8-tuples in T^8 whose every bit plane lies in RM(1,3) via
    (x, h1, h2, h3) parameterization (for small T).
    """
    T_set = set(T_vals)
    count = 0
    for x in T_vals:
        for x1 in T_vals:
            h1 = x ^ x1
            for x2 in T_vals:
                h2 = x ^ x2
                if (x ^ h1 ^ h2) not in T_set:
                    continue
                for x3 in T_vals:
                    h3 = x ^ x3
                    pts = (
                        x,
                        x ^ h1,
                        x ^ h2,
                        x ^ h1 ^ h2,
                        x ^ h3,
                        x ^ h1 ^ h3,
                        x ^ h2 ^ h3,
                        x ^ h1 ^ h2 ^ h3,
                    )
                    if all(p in T_set for p in pts):
                        for bit in range(n):
                            mask = 0
                            for idx, p in enumerate(pts):
                                mask |= ((p >> bit) & 1) << idx
                            check(mask in rm13, "3-cube bit plane not in RM(1,3)")
                        count += 1
    return count


# =============================================================================
# 1. Exact 4^n Pauli-Sum & RM(1,3) Cross-Checks (Proposition 1)
# =============================================================================

def check_1_pauli_and_gowers_u3(rm13: set[int]) -> None:
    print("\n=== [1] Direct 4^n Pauli-Sum vs. Gowers-U^3 & RM(1,3) Cross-Checks (Prop. 1) ===")
    verify_irreducible_polys()

    # Graph states: Gold cube & AES-inversion for m = 2, 3, 4 (n = 4, 6, 8; up to 4^8 = 65,536 Paulis)
    for m in (2, 3, 4):
        poly = IRRED_POLYS[m]
        M = 1 << m
        n = 2 * m
        for name, fn in (("k^3", gf_cube), ("inv", gf_inv)):
            T_vals = [(fn(k, m, poly) << m) | k for k in range(M)]
            _, n8, _ = exact_subset_energy_and_n8(T_vals)
            p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
            check(p_exact == Fraction(n8, M ** 4), f"Pauli mismatch at m={m} {name}")
            if m == 2:
                rm_cnt = count_rm13_8tuples_direct(T_vals, n, rm13)
                check(rm_cnt == n8, f"RM(1,3) count mismatch at m={m} {name}")
        print(f"  m={m} (n={n}q, 4^n={1 << (2 * n):5d} Paulis): k^3 & inv EXACT Pauli == Gowers-U^3 PASS")

    # Multiplication-graph state |Gamma_{3, m}> for m = 1, 2 (n = 4, 6)
    for m in (1, 2):
        M = 1 << m
        n = 2 * m + 2
        T_vals = [((3 * k) << m) | k for k in range(M)]
        _, n8, _ = exact_subset_energy_and_n8(T_vals)
        p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
        check(p_exact == Fraction(n8, M ** 4), f"Pauli mismatch on Gamma_{{3,{m}}}")
        rm_cnt = count_rm13_8tuples_direct(T_vals, n, rm13)
        check(rm_cnt == n8, f"RM(1,3) count mismatch on Gamma_{{3,{m}}}")
        print(f"  |Gamma_{{3,{m}}}> (n={n}q, 4^n={1 << (2 * n):4d} Paulis): EXACT Pauli == Gowers-U^3 == RM(1,3) (N8={n8}) PASS")

    # Arbitrary non-power-of-2 subsets T at n = 4, 6
    rng = random.Random(20261217)
    for n, sizes in ((4, (3, 5, 7, 11)), (6, (5, 9, 13))):
        for sz in sizes:
            T_vals = rng.sample(range(1 << n), sz)
            _, n8, _ = exact_subset_energy_and_n8(T_vals)
            p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
            check(p_exact == Fraction(n8, sz ** 4), f"Random subset mismatch n={n} |T|={sz}")
            if n == 4:
                check(count_rm13_8tuples_direct(T_vals, n, rm13) == n8, "RM(1,3) random subset mismatch")
    print("  Arbitrary non-power-of-2 subsets (|T| in {3,5,7,9,11,13}, n in {4,6}): EXACT PASS")

    # Verify exact Clifford equivalence |Gamma_{k^3, 2}> ~ |0> tensor |CCZ> on Pauli spectrum (2^{-M_2} = 11/32)
    # Compute 2^{-M_2(|CCZ>)} directly over all 64 3-qubit Paulis in exact integer arithmetic!
    # |CCZ> = 2^{-3/2} sum_{x in F_2^3} (-1)^{x0 x1 x2} |x>
    ccz_phase = [1 if x != 7 else -1 for x in range(8)]
    ccz_num = 0
    for a in range(8):
        vec = [ccz_phase[x] * ccz_phase[x ^ a] for x in range(8)]
        h = 1
        while h < 8:
            for i in range(0, 8, h << 1):
                for j in range(i, i + h):
                    u, v = vec[j], vec[j + h]
                    vec[j] = u + v
                    vec[j + h] = u - v
            h <<= 1
        ccz_num += sum(w * w * w * w for w in vec)
    ccz_2_neg_m2 = Fraction(ccz_num, 8 * (8 ** 4))
    check(ccz_2_neg_m2 == Fraction(11, 32), f"2^(-M_2(|CCZ>)) expected 11/32, got {ccz_2_neg_m2}")
    T_k3_m2 = [(gf_cube(k, 2, IRRED_POLYS[2]) << 2) | k for k in range(4)]
    check(exact_full_pauli_2_neg_m2(T_k3_m2, 4) == Fraction(11, 32), "Gamma_{k^3,2} != 11/32")
    print("  Exact 3-qubit |CCZ> vs |Gamma_{k^3,2}> Pauli check: 2^{-M_2} = 11/32 EXACT PASS")


# =============================================================================
# 2. Exact APN-Optimality (Theorem 1) & Closed-Form Families (Theorem 3)
# =============================================================================

def check_2_apn_optimality_and_families() -> None:
    print("\n=== [2] Exact APN-Optimality (Thm. 1) & Gold / AES-Inversion Closed Forms (Thm. 3) ===")

    # 2a. Gold cube k^3 for ALL m = 2..9 (both even and odd!)
    print("  [Gold cube |Gamma_{k^3, m}>, m = 2..9]:")
    for m in range(2, 10):
        poly = IRRED_POLYS[m]
        M = 1 << m
        f_vals = [gf_cube(k, m, poly) for k in range(M)]
        T_vals = [(f_vals[k] << m) | k for k in range(M)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        check(du == 2, f"Gold cube m={m} not APN: du={du}")
        check(ep == 3 * M * M - 2 * M, f"Gold cube m={m} E_+ mismatch")
        check(n8 == 7 * M * M - 6 * M, f"Gold cube m={m} N_8 mismatch")
        im_sz = len(set(f_vals))
        exp_im = M if (m & 1) else ((M + 2) // 3)
        check(im_sz == exp_im, f"Gold cube m={m} SR={im_sz} != {exp_im}")
        print(f"    m={m} (n={2*m:2d}q): DU=2, SR={im_sz:3d}, E_+={ep:7d}, N_8={n8:8d} [EXACT APN]")

    # 2b. Second Gold power k^5 (i=2): APN iff gcd(2, m) == 1 (odd m)
    for m in range(3, 10):
        poly = IRRED_POLYS[m]
        M = 1 << m
        T_vals = [(gf_pow(k, 5, m, poly) << m) | k for k in range(M)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        if m & 1:
            check(du == 2 and ep == 3 * M * M - 2 * M and n8 == 7 * M * M - 6 * M, f"k^5 odd m={m}")
        else:
            check(du > 2 and ep > 3 * M * M - 2 * M and n8 > 7 * M * M - 6 * M, f"k^5 even m={m}")
    print("  Gold power k^5 (m=3..9): exact APN for odd m, strict sub-optimality for even m PASS")

    # 2c. AES-inversion k^{2^m - 2} for ALL m = 2..9 (including literal AES-8-bit S-box at m=8!)
    print("  [AES-Inversion |Gamma_{inv, m}>, m = 2..9]:")
    for m in range(2, 10):
        poly = IRRED_POLYS[m]
        M = 1 << m
        f_vals = [gf_inv(k, m, poly) for k in range(M)]
        check(len(set(f_vals)) == M, f"AES-inv m={m} not bijective")
        T_vals = [(f_vals[k] << m) | k for k in range(M)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        if m & 1:
            check(du == 2, f"AES-inv odd m={m} du={du}")
            check(ep == 3 * M * M - 2 * M, f"AES-inv odd m={m} E_+ mismatch")
            check(n8 == 7 * M * M - 6 * M, f"AES-inv odd m={m} N_8 mismatch")
            tag = "ODD  (EXACT APN)"
        else:
            check(du == 4, f"AES-inv even m={m} du={du}")
            check(ep == 3 * M * M + 6 * M - 8, f"AES-inv even m={m} E_+ mismatch")
            check(n8 == 7 * M * M + 50 * M - 56, f"AES-inv even m={m} N_8 mismatch")
            tag = "EVEN (EXACT F_4)" + (" [AES-8]" if m == 8 else "")
        print(f"    m={m} (n={2*m:2d}q): DU={du}, SR={M:3d}, E_+={ep:7d}, N_8={n8:8d} [{tag}]")

    # 2d. Exhaustive strict iff verification over ALL 256 functions at m=2 + 100 random at m=3,4
    apn_count_m2 = 0
    bij_apn_m2 = 0
    for code in range(256):
        f_vals = [(code >> (2 * k)) & 3 for k in range(4)]
        T_vals = [(f_vals[k] << 2) | k for k in range(4)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        check(ep >= 40 and n8 >= 88, "m=2 lower bound violated")
        is_apn = (du == 2)
        check((ep == 40) == is_apn and (n8 == 88) == is_apn, "m=2 iff violated")
        if is_apn:
            apn_count_m2 += 1
            if len(set(f_vals)) == 4:
                bij_apn_m2 += 1
    check(bij_apn_m2 == 0, f"expected 0 APN bijections at m=2, got {bij_apn_m2}")
    check(apn_count_m2 == 192, f"expected 192 APN functions at m=2, got {apn_count_m2}")

    rng = random.Random(424242)
    for m in (3, 4):
        M = 1 << m
        apn_ep = 3 * M * M - 2 * M
        apn_n8 = 7 * M * M - 6 * M
        for _ in range(50):
            f_rand = [rng.randrange(M) for _ in range(M)]
            T_vals = [(f_rand[k] << m) | k for k in range(M)]
            ep, n8, du = exact_subset_energy_and_n8(T_vals)
            check(ep >= apn_ep and n8 >= apn_n8, f"random m={m} bound violated")
            check((ep == apn_ep) == (du == 2) and (n8 == apn_n8) == (du == 2), f"random m={m} iff violated")
    print(f"  Exhaustive m=2 (all 256 funcs: {apn_count_m2} APN, 0 APN bijections) + 100 random m=3,4: EXACT IFF PASS")


# =============================================================================
# 3. Exact Stabilizer-Fidelity Dichotomy (Theorem 2) & Proposition 3
# =============================================================================

def enumerate_linear_subspaces(n: int) -> list[list[frozenset[int]]]:
    """Return list indexed by dimension d = 0..n of all linear subspaces of F_2^n."""
    by_dim: list[set[frozenset[int]]] = [{frozenset([0])}]
    for _ in range(1, n + 1):
        nxt: set[frozenset[int]] = set()
        for W in by_dim[-1]:
            for v in range(1, 1 << n):
                if v not in W:
                    nxt.add(frozenset(W | {x ^ v for x in W}))
        by_dim.append(nxt)
    return [list(s) for s in by_dim]


def exact_f_stab_subset(T_vals: list[int], subspaces_by_dim: list[list[frozenset[int]]]) -> tuple[Fraction, int, int]:
    """Compute exact F_stab(|T>) = max_{A affine} |A cap T|^2 / (|A| |T|) over ALL affine subspaces."""
    M = len(T_vals)
    best = Fraction(0)
    best_s = 0
    best_a = 0
    for d, subs in enumerate(subspaces_by_dim):
        size_a = 1 << d
        for W in subs:
            coset_counts: dict[int, int] = {}
            for x in T_vals:
                rep = min(x ^ w for w in W)
                coset_counts[rep] = coset_counts.get(rep, 0) + 1
            ms = max(coset_counts.values())
            val = Fraction(ms * ms, size_a * M)
            if val > best:
                best = val
                best_s = ms
                best_a = size_a
    return best, best_s, best_a


def check_3_stabilizer_fidelity_dichotomy() -> None:
    print("\n=== [3] Exact APN Stabilizer-Fidelity Dichotomy (Thm. 2) & Prop. 3 ===")

    # 3a. Exhaustive m = 2 (n = 4): all 256 functions vs all 51 affine subspaces of F_2^4
    subs4 = enumerate_linear_subspaces(4)
    total_aff4 = sum(len(subs4[d]) * (1 << (4 - d)) for d in range(5))
    check(total_aff4 == 16 + 15 * 8 + 35 * 4 + 15 * 2 + 1, f"affine subspace count mismatch: {total_aff4}")
    for code in range(256):
        f_vals = [(code >> (2 * k)) & 3 for k in range(4)]
        T_vals = [(f_vals[k] << 2) | k for k in range(4)]
        ep, _, du = exact_subset_energy_and_n8(T_vals)
        f_stab, _, _ = exact_f_stab_subset(T_vals, subs4)
        # Proposition 3: F_stab^3 <= E_+ / M^3
        check(f_stab ** 3 <= Fraction(ep, 64), "Prop. 3 violated at m=2")
        if du == 2:
            check(f_stab == Fraction(9, 16), f"APN m=2 F_stab={f_stab} != 9/16")
        else:
            check(f_stab >= Fraction(1, 1), f"Non-APN m=2 F_stab={f_stab} < 1 (gap violated)")
    print(f"  Exhaustive m=2 (all 256 funcs x {total_aff4} affine subspaces of F_2^4): exact 9/16 vs 1 dichotomy PASS")

    # 3b. Exhaustive m = 3 (n = 6): all 26,387 affine subspaces of F_2^6
    subs6 = enumerate_linear_subspaces(6)
    expected_dims6 = [1, 63, 651, 1395, 651, 63, 1]
    check([len(s) for s in subs6] == expected_dims6, "F_2^6 linear subspace counts mismatch")
    total_aff6 = sum(len(subs6[d]) * (1 << (6 - d)) for d in range(7))
    check(total_aff6 == 26387, f"expected 26,387 affine subspaces in F_2^6, got {total_aff6}")
    poly3 = IRRED_POLYS[3]
    f_cube3 = [gf_cube(k, 3, poly3) for k in range(8)]
    f_inv3 = [gf_inv(k, 3, poly3) for k in range(8)]
    f_swap3 = list(f_cube3)
    f_swap3[0], f_swap3[1] = f_swap3[1], f_swap3[0]  # non-APN bijection (DU=4)
    f_p7_3 = [gf_pow(k, 7, 3, poly3) for k in range(8)]  # non-APN (DU=6)

    for name, f_vals, exp_du, is_apn in (
        ("k^3 (APN)", f_cube3, 2, True),
        ("inv (APN)", f_inv3, 2, True),
        ("swap-k^3 (non-APN bij)", f_swap3, 4, False),
        ("k^7 (non-APN)", f_p7_3, 6, False),
    ):
        T_vals = [(f_vals[k] << 3) | k for k in range(8)]
        ep, _, du = exact_subset_energy_and_n8(T_vals)
        check(du == exp_du, f"{name}: du={du} != {exp_du}")
        f_stab, s_b, a_b = exact_f_stab_subset(T_vals, subs6)
        check(f_stab ** 3 <= Fraction(ep, 8 ** 3), f"Prop. 3 violated on {name}")
        sidon_gen = Fraction(4 * du * du, (4 * du - 1) * 8)
        check(f_stab <= sidon_gen, f"General delta-DU Sidon bound violated on {name}")
        if is_apn:
            check(f_stab == Fraction(9, 32), f"{name}: F_stab={f_stab} != 9/32")
        else:
            check(f_stab >= Fraction(1, 2), f"{name}: non-APN F_stab={f_stab} < 1/2")
        print(
            f"  m=3 (6q, {total_aff6} affine subspaces) {name:24s}: DU={du}, "
            f"exact F_stab={f_stab} (s={s_b}, |A|={a_b})"
        )

    # 3c. Verify Sidon arithmetic inequality 4 s^2 <= 9 * 2^d for all 0 <= s <= 200
    for s in range(0, 201):
        rhs_min = (s * (s - 1)) // 2 + 1
        d = 0
        while (1 << d) < rhs_min:
            d += 1
        check(4 * s * s <= 9 * (1 << d), f"Sidon inequality failed at s={s}, d={d}")
    print("  Exact integer Sidon inequality 4 s^2 <= 9 * 2^d checked for all 0 <= s <= 200 PASS")


# =============================================================================
# 4. All-b, Linear-Fraction, and Factor-Count Clifford Ceilings (Prop. 2, Thm. 3)
# =============================================================================

def min_m_apn_beats_b(b: int) -> int:
    """Smallest m >= 2 such that exact APN 2^{-M_2} < (2/(2^b+1))^{2m/b}."""
    base = (1 << b) + 1
    m = 2
    while True:
        lhs = ((7 * (1 << m) - 6) ** b) * (base ** (2 * m))
        rhs = 1 << ((3 * b + 2) * m)
        if lhs < rhs:
            return m
        m += 1


def min_even_m_aes_beats_b(b: int) -> int:
    """Smallest even m >= 2 such that even AES-inversion beats Clifford b-block ceiling."""
    base = (1 << b) + 1
    m = 2
    while True:
        M = 1 << m
        n8 = 7 * M * M + 50 * M - 56
        lhs = (n8 ** b) * (base ** (2 * m))
        rhs = 1 << ((4 * b + 2) * m)
        if lhs < rhs:
            return m
        m += 2


def check_4_clifford_block_and_factor_ceilings() -> None:
    print("\n=== [4] Exact All-b, Linear-Fraction & Factor-Count Clifford Ceilings (Prop. 2, Thm. 3) ===")

    # 4a. Strict monotonicity of density g(k) = (1/k) log2((2^k+1)/2) for 1 <= k < b <= 30
    for k in range(1, 30):
        for b in range(k + 1, 31):
            lhs = (1 << k) * (((1 << k) + 1) ** b)
            rhs = (1 << b) * (((1 << b) + 1) ** k)
            check(lhs < rhs, f"g({k}) < g({b}) failed")
    print("  Exact integer block-density monotonicity g(k) < g(b) for 1 <= k < b <= 30 PASS")

    # 4b. Exact integer certification of rational bounds on g(b) and 1/log2(7)
    # 1/log2(7) = 0.3562071871... -> certify 0.35620 < 1/log2(7) < 0.35621
    check(7 ** 35620 < (1 << 100000) < 7 ** 35621, "1/log2(7) rational bracket failed")
    # log2(7) = 2.8073549... -> certify 2.80735 < log2(7) < 2.80736
    check(check_log2_ratio_gt(7, 1, 280735, 100000), "log2(7) LB failed")
    check(check_log2_ratio_lt(7, 1, 280736, 100000), "log2(7) UB failed")
    # g(1) = log2(3/2) in (0.584962, 0.584963)
    check(check_log2_ratio_gt(3, 2, 584962, 1000000), "g(1) LB failed")
    check(check_log2_ratio_lt(3, 2, 584963, 1000000), "g(1) UB failed")
    # g(2) = (1/2) log2(5/2) in (0.660964, 0.660965)
    check(check_log2_ratio_gt(5, 2, 1321928, 1000000), "g(2) LB failed")
    check(check_log2_ratio_lt(5, 2, 1321930, 1000000), "g(2) UB failed")

    # 4c. Sharp thresholds n_0(b) for APN & even AES-inversion + monotonicity check
    expected_apn = {1: 8, 2: 10, 3: 12, 4: 14, 5: 16, 8: 24, 10: 30, 20: 58, 50: 142, 100: 282}
    expected_aes = {1: 8, 2: 12, 3: 12, 4: 16, 5: 16, 8: 24, 10: 32, 20: 60, 50: 144, 100: 284}
    for b in (1, 2, 3, 4, 5, 8, 10, 20, 50, 100):
        m0 = min_m_apn_beats_b(b)
        check(m0 >= b + 1, f"m0({b})={m0} must be >= b+1")
        check(2 * m0 == expected_apn[b], f"APN n0({b})={2*m0} != {expected_apn[b]}")
        # Verify m0 - 1 fails and m0 succeeds, plus strict decay R_b(m+1)/R_b(m) <= 99/152 on m >= b+1
        base = (1 << b) + 1
        m_prev = m0 - 1
        check(((7 * (1 << m_prev) - 6) ** b) * (base ** (2 * m_prev)) >= (1 << ((3 * b + 2) * m_prev)), "m0 not minimal")
        for m in range(b + 1, m0 + 4):
            # R_b(m+1) / R_b(m) = ((7*2^{m+1}-6)/(2*(7*2^m-6)))^b * (base / 2^{b+1})^2 <= 99/152
            r_num = ((7 * (1 << (m + 1)) - 6) ** b) * (base * base)
            r_den = ((2 * (7 * (1 << m) - 6)) ** b) * (1 << (2 * b + 2))
            check(152 * r_num <= 99 * r_den, f"Decay ratio > 99/152 at b={b}, m={m}")

        m_aes = min_even_m_aes_beats_b(b)
        check(2 * m_aes == expected_aes[b], f"even-AES n0({b})={2*m_aes} != {expected_aes[b]}")
        if m_aes >= 4:
            mp = m_aes - 2
            Mp = 1 << mp
            n8p = 7 * Mp * Mp + 50 * Mp - 56
            check((n8p ** b) * (base ** (2 * mp)) >= (1 << ((4 * b + 2) * mp)), "even-AES threshold not minimal")
        print(f"  b={b:3d}: APN beats all even n >= {2*m0:3d} (m >= {m0:3d}) | even-AES beats all 4|n >= {2*m_aes:3d}")

    # 4d. Universal factor-count bounds (arbitrary factor sizes!)
    check((4 ** 7) > 7 * (3 ** 7), "4^7 > 7 * 3^7 failed")
    check((4 ** 6) < 7 * (3 ** 6), "4^6 < 7 * 3^6 failed (sharpness of r <= 6)")
    check((64 ** 3) > 7 * (33 ** 3), "64^3 > 7 * 33^3 failed (r <= 2 for blocks >= 5)")
    check((8 ** 5) > 7 * (5 ** 5), "8^5 > 7 * 5^5 failed (r <= 4 for blocks >= 2)")
    # Even AES-inversion sharpness for r <= 6: fails at m=6 (n=12), holds for all even m >= 8 (n >= 16)!
    n8_aes6 = 7 * (64 ** 2) + 50 * 64 - 56
    n8_aes8 = 7 * (256 ** 2) + 50 * 256 - 56
    check(n8_aes6 * (3 ** 7) >= (4 ** 7) * (64 ** 2), "even-AES m=6 should not beat (4/3)^7")
    check(n8_aes8 * (3 ** 7) < (4 ** 7) * (256 ** 2), "even-AES m=8 must beat (4/3)^7")
    print(
        f"  Universal factor-count bounds: 4^7={4**7} > 7*3^7={7*3**7} (r<=6 for ALL APN & even-AES m>=8); "
        f"64^3={64**3} > 7*33^3={7*33**3} (r<=2 for b_j>=5) PASS"
    )


# =============================================================================
# 5. Carry-Automaton Transfer Matrices, Zero-Float Neumann Certificates,
#    and Zero-Gap All-n Bigint Sweeps (Theorems 4 & 5)
# =============================================================================

def exact_energy_bruteforce(r0: int, m: int, paired: bool = True) -> int:
    M = 1 << m
    vals = [((r0 * k) << m) | k for k in range(M)] if paired else [r0 * k for k in range(M)]
    counts: dict[int, int] = {}
    for x in vals:
        for y in vals:
            d = x ^ y
            counts[d] = counts.get(d, 0) + 1
    return sum(c * c for c in counts.values())


def exact_m2_num_bruteforce(r0: int, m: int, paired: bool = True) -> int:
    M = 1 << m
    vals = [((r0 * k) << m) | k for k in range(M)] if paired else [r0 * k for k in range(M)]
    _, n8, _ = exact_subset_energy_and_n8(vals)
    return n8


def build_energy_transfer_matrix(r0: int, paired: bool = True) -> tuple[list[tuple[int, ...]], list[dict[int, int]], list[int]]:
    init = (0, 0, 0, 0)
    state_to_idx = {init: 0}
    states = [init]
    rows: list[dict[int, int]] = []
    q = deque([init])
    while q:
        c1, c2, c3, c4 = q.popleft()
        trans: dict[int, int] = {}
        for b1 in (0, 1):
            s1 = c1 + r0 * b1
            o1, nc1 = s1 & 1, s1 >> 1
            for b2 in (0, 1):
                s2 = c2 + r0 * b2
                o2, nc2 = s2 & 1, s2 >> 1
                for b3 in (0, 1):
                    s3 = c3 + r0 * b3
                    o3, nc3 = s3 & 1, s3 >> 1
                    b4_list = (b1 ^ b2 ^ b3,) if paired else (0, 1)
                    for b4 in b4_list:
                        s4 = c4 + r0 * b4
                        o4, nc4 = s4 & 1, s4 >> 1
                        if (o1 ^ o2 ^ o3 ^ o4) != 0:
                            continue
                        nst = tuple(sorted((nc1, nc2, nc3, nc4)))
                        idx = state_to_idx.get(nst)
                        if idx is None:
                            idx = len(states)
                            state_to_idx[nst] = idx
                            states.append(nst)
                            q.append(nst)
                        trans[idx] = trans.get(idx, 0) + 1
        rows.append(trans)
    end_vec = [1 if (st[0] ^ st[1] ^ st[2] ^ st[3]) == 0 else 0 for st in states]
    return states, rows, end_vec


def build_m2_transfer_matrix(
    r0: int,
    perms: list[tuple[int, ...]],
    rm13: set[int],
    perms_by_p01: list[list[list[tuple[int, ...]]]],
    paired: bool = True,
    cross_check_full_1344: bool = False,
) -> tuple[list[tuple[int, ...]], list[dict[int, int]], list[int]]:
    canon_cache: dict[tuple[int, ...], tuple[int, ...]] = {}

    def canon(st: tuple[int, ...]) -> tuple[int, ...]:
        res = canon_cache.get(st)
        if res is not None:
            return res
        m0 = min(st)
        idx0 = [i for i in range(8) if st[i] == m0]
        if len(idx0) == 8:
            canon_cache[st] = st
            return st
        if len(idx0) >= 2:
            pairs = [(i, j) for i in idx0 for j in idx0 if i != j]
        else:
            i0 = idx0[0]
            m1 = min(st[j] for j in range(8) if j != i0)
            pairs = [(i0, j) for j in range(8) if j != i0 and st[j] == m1]
        best: tuple[int, ...] | None = None
        for i, j in pairs:
            for p in perms_by_p01[i][j]:
                cand = (
                    st[p[0]], st[p[1]], st[p[2]], st[p[3]],
                    st[p[4]], st[p[5]], st[p[6]], st[p[7]],
                )
                if best is None or cand < best:
                    best = cand
        check(best is not None, "canon failed")
        assert_nonnull: tuple[int, ...] = best  # type: ignore[assignment]
        canon_cache[st] = assert_nonnull
        return assert_nonnull

    b_list = sorted(rm13) if paired else list(range(256))
    init = (0,) * 8
    state_to_idx = {init: 0}
    states = [init]
    rows: list[dict[int, int]] = []
    q = deque([init])
    while q:
        st = q.popleft()
        trans: dict[int, int] = {}
        o0 = [c & 1 for c in st]
        nc0 = [c >> 1 for c in st]
        o1 = [(c + r0) & 1 for c in st]
        nc1 = [(c + r0) >> 1 for c in st]
        for bmask in b_list:
            omask = 0
            for i in range(8):
                omask |= (o1[i] if ((bmask >> i) & 1) else o0[i]) << i
            if omask not in rm13:
                continue
            nst = canon(tuple(nc1[i] if ((bmask >> i) & 1) else nc0[i] for i in range(8)))
            idx = state_to_idx.get(nst)
            if idx is None:
                idx = len(states)
                state_to_idx[nst] = idx
                states.append(nst)
                q.append(nst)
            trans[idx] = trans.get(idx, 0) + 1
        rows.append(trans)

    if cross_check_full_1344:
        for st in states:
            full_best = min(
                (st[p[0]], st[p[1]], st[p[2]], st[p[3]], st[p[4]], st[p[5]], st[p[6]], st[p[7]])
                for p in perms
            )
            check(full_best == st, f"fast AGL(3,2) canon mismatch on state {st}")

    def end_valid(st: tuple[int, ...]) -> int:
        mx = max(st)
        bit = 0
        while (1 << bit) <= mx:
            mask = 0
            for i in range(8):
                mask |= ((st[i] >> bit) & 1) << i
            if mask not in rm13:
                return 0
            bit += 1
        return 1

    end_vec = [end_valid(st) for st in states]
    return states, rows, end_vec


def mat_vec_power_series_exact(
    rows: list[dict[int, int]],
    end_vec: list[int],
    m_max: int,
) -> list[int]:
    v = list(end_vec)
    out = [v[0]]
    for _ in range(m_max):
        v = [sum(w * v[j] for j, w in trans.items()) for trans in rows]
        out.append(v[0])
    return out


def build_and_verify_neumann_certificate_zero_float(
    rows: list[dict[int, int]],
    end_vec: list[int],
    mu_num: int,
    mu_den: int,
    scale: int = 10 ** 6,
    max_K: int = 8000,
) -> tuple[Fraction, list[int], int]:
    """Construct and certify an explicit positive integer certificate vector vi using
    100% pure integer arithmetic (ZERO floating-point operations):
      (1) vi[i] >= scale * end_vec[i]    for ALL i, AND
      (2) mu_den * (A vi)[i] <= mu_num * vi[i]   for ALL i.
    By immediate induction, e_0^T A^m end_vec <= (vi[0] / scale) * (mu_num / mu_den)^m
    for EVERY integer m >= 0.
    """
    n = len(rows)
    vi = [scale] * n
    cur = [scale] * n
    iters = 0
    for step in range(max_K):
        nxt = [(mu_den * sum(w * cur[j] for j, w in trans.items())) // mu_num for trans in rows]
        mx = 0
        for i in range(n):
            val = nxt[i]
            vi[i] += val
            if val > mx:
                mx = val
        cur = nxt
        iters = step + 1
        if mx == 0:
            break
    # Independent exact integer verification of both induction hypotheses:
    for i in range(n):
        check(vi[i] >= scale * end_vec[i], f"Neumann base inequality failed at state {i}")
    for i, trans in enumerate(rows):
        av = sum(w * vi[j] for j, w in trans.items())
        check(mu_den * av <= mu_num * vi[i], f"Neumann step inequality failed at state {i}")
    return Fraction(vi[0], scale), vi, iters


def check_5_carry_automata_and_all_n_certificates(
    perms: list[tuple[int, ...]],
    rm13: set[int],
    perms_by_p01: list[list[list[tuple[int, ...]]]],
) -> None:
    print("\n=== [5] Exact Carry-Automaton Transfer Matrices, Zero-Float Certificates & Zero-Gap Sweeps (Thms. 4 & 5) ===")

    # 5a. Unpaired r0 = 3 contrast check (Cauchy-Schwarz density floor 8^m / 4)
    st_u, r_u, e_u = build_energy_transfer_matrix(3, paired=False)
    s_u = mat_vec_power_series_exact(r_u, e_u, 10)
    for m in range(1, 6):
        check(s_u[m] == exact_energy_bruteforce(3, m, paired=False), f"Unpaired B_3 mismatch m={m}")
    check(4 * s_u[10] >= (8 ** 10), "Unpaired r0=3 Cauchy-Schwarz floor check failed")
    st_mu, r_mu, e_mu = build_m2_transfer_matrix(3, perms, rm13, perms_by_p01, paired=False)
    s_mu = mat_vec_power_series_exact(r_mu, e_mu, 4)
    for m in range(1, 5):
        check(s_mu[m] == exact_m2_num_bruteforce(3, m, paired=False), f"Unpaired C_3 mismatch m={m}")
    print(f"  Unpaired r0=3 contrast: |B_u|={len(st_u)}, |C_u|={len(st_mu)}, BF exact & 4*E_+(10) >= 8^10 PASS")

    # 5b. Paired S_4-reduced additive-energy transfer matrices B_{r0} + zero-float certificates
    print("  [Paired S_4-reduced additive-energy transfer matrices B_{r0}]:")
    b_specs = (
        (3, 11, 57, 10, 8150),
        (5, 42, 11, 2, 9009),
        (7, 104, 107, 20, 9674),
        (11, 361, 26, 5, 10358),
        (13, 592, 103, 20, 10590),
    )
    for r0, exp_states, p, q, exp_scaled in b_specs:
        stB, rB, eB = build_energy_transfer_matrix(r0, paired=True)
        check(len(stB) == exp_states, f"|B_{r0}|={len(stB)} != {exp_states}")
        seriesB = mat_vec_power_series_exact(rB, eB, 15)
        for m in range(1, 6):
            check(seriesB[m] == exact_energy_bruteforce(r0, m, paired=True), f"B_{r0} BF mismatch m={m}")
        K_const, _, iters = build_and_verify_neumann_certificate_zero_float(rB, eB, p, q)
        mu = Fraction(p, q)
        for m in range(1, 16):
            check(Fraction(seriesB[m]) <= K_const * (mu ** m), f"B_{r0} cert bound failed at m={m}")
        # Certify exact 5-decimal bracket: exp_scaled / 10^5 < (1 - log2(p/q)/3)/2 < (exp_scaled + 1) / 10^5
        check(check_log2_ratio_lt(p, q, 300000 - 6 * exp_scaled, 100000), f"B_{r0} xi exponent LB failed")
        check(check_log2_ratio_gt(p, q, 300000 - 6 * (exp_scaled + 1), 100000), f"B_{r0} xi exponent UB failed")
        print(
            f"    B_{r0:2d}: states={len(stB):3d}, BF m=1..5 EXACT, mu={p}/{q}, "
            f"K={format_fraction_dec(K_const, 4)} (iters={iters:4d}), "
            f"xi >= Omega(2^(0.{exp_scaled:05d} n)) PASS"
        )

    # 5c. Paired AGL(3,2)-reduced Gowers-U^3 transfer matrices C_{r0} + zero-float certificates + zero-gap sweeps
    print("  [Paired AGL(3,2)-reduced Gowers-U^3 transfer matrices C_{r0} & Zero-Gap All-n Sweeps]:")
    c_specs = (
        (3, 12, 79, 10, 50907, None, None, None),
        (5, 55, 36, 5, 57600, None, None, None),
        (7, 145, 137, 20, 61194, 1, 29, 204),
        (11, 595, 127, 20, 66662, 2, 94, 1123),
        (13, 1128, 63, 10, 67232, 2, 75, 583),
    )
    for r0, exp_states, p, q, m2_scaled, b_block, exp_m_ex, exp_m0_cert in c_specs:
        stC, rC, eC = build_m2_transfer_matrix(
            r0, perms, rm13, perms_by_p01, paired=True, cross_check_full_1344=(r0 <= 7)
        )
        check(len(stC) == exp_states, f"|C_{r0}|={len(stC)} != {exp_states}")
        series4 = mat_vec_power_series_exact(rC, eC, 4)
        for m in range(1, 5):
            check(series4[m] == exact_m2_num_bruteforce(r0, m, paired=True), f"C_{r0} BF mismatch m={m}")
        K_const, _, iters = build_and_verify_neumann_certificate_zero_float(rC, eC, p, q)
        mu = Fraction(p, q)
        # Certify exact 5-decimal bracket: m2_scaled / 10^5 < (4 - log2(p/q))/2 < (m2_scaled + 1) / 10^5
        check(check_log2_ratio_lt(p, q, 400000 - 2 * m2_scaled, 100000), f"C_{r0} M2/n density LB failed")
        check(check_log2_ratio_gt(p, q, 400000 - 2 * (m2_scaled + 1), 100000), f"C_{r0} M2/n density UB failed")

        c_bits = r0.bit_length()
        if b_block is None:
            print(
                f"    C_{r0:2d}: states={len(stC):4d}, BF m=1..4 EXACT, mu={p}/{q}, "
                f"K={format_fraction_dec(K_const, 4)} (iters={iters:4d}), "
                f"M_2/n >= 0.{m2_scaled:05d} - O(1/n) PASS"
            )
            continue

        thresh = Fraction(64, 9) if b_block == 1 else Fraction(32, 5)
        check(mu < thresh, f"C_{r0} mu={mu} not < thresh={thresh}")
        base = (1 << b_block) + 1
        # Find exact smallest m0_cert where (K * mu^m)^b * (2^b + 1)^{2m + c} < 2^{(4b + 2)m + c}
        m0_cert = 1
        while True:
            lhs_f = ((K_const * (mu ** m0_cert)) ** b_block) * (base ** (2 * m0_cert + c_bits))
            rhs_i = 1 << ((4 * b_block + 2) * m0_cert + c_bits)
            if lhs_f < rhs_i:
                break
            m0_cert += 1
        check(m0_cert == exp_m0_cert, f"C_{r0} m0_cert={m0_cert} != {exp_m0_cert}")

        # Exact bigint sweep for EVERY m in 1..m0_cert
        series = mat_vec_power_series_exact(rC, eC, m0_cert)
        beating_ms: list[int] = []
        for m in range(1, m0_cert + 1):
            n8 = series[m]
            lhs_i = (n8 ** b_block) * (base ** (2 * m + c_bits))
            rhs_i = 1 << ((4 * b_block + 2) * m + c_bits)
            if lhs_i < rhs_i:
                beating_ms.append(m)
        check(len(beating_ms) > 0, f"C_{r0} no m beat b={b_block}")
        m_ex = beating_ms[0]
        check(m_ex == exp_m_ex, f"C_{r0} m_exact={m_ex} != {exp_m_ex}")
        check(beating_ms == list(range(m_ex, m0_cert + 1)), f"GAP detected in C_{r0} sweep!")

        # Also check b=1 crossing (with exact tail certification) from the same exact sweep when b_block == 2:
        b1_note = ""
        if b_block == 2:
            check(K_const * (mu ** m0_cert) * (3 ** (2 * m0_cert + c_bits)) < (1 << (6 * m0_cert + c_bits)), "b=1 tail check failed")
            b1_ms = [m for m in range(1, m0_cert + 1) if series[m] * (3 ** (2 * m + c_bits)) < (1 << (6 * m + c_bits))]
            check(b1_ms == list(range(b1_ms[0], m0_cert + 1)), f"GAP in b=1 sweep for r0={r0}")
            exp_b1_m = 14 if r0 == 11 else 15
            check(b1_ms[0] == exp_b1_m, f"C_{r0} b=1 m_exact={b1_ms[0]} != {exp_b1_m}")
            b1_note = f" [also zero-gap b=1 for ALL m>={b1_ms[0]} (n>={2*b1_ms[0]+c_bits})]"

        print(
            f"    C_{r0:2d}: states={len(stC):4d}, BF m=1..4 EXACT, mu={p}/{q} < {thresh}, "
            f"K={format_fraction_dec(K_const, 4)} (iters={iters:4d}), "
            f"ZERO-GAP b<={b_block} for ALL m>={m_ex} (n>={2*m_ex+c_bits}; sweep {m_ex}..{m0_cert}, "
            f"cert >={m0_cert}){b1_note} PASS"
        )

    # 5d. Exact maximal middle-cut Schmidt rank verification on |Gamma_{r0, m}>
    for r0 in (3, 5, 7, 11, 13):
        c_bits = r0.bit_length()
        for m in range(1, 9):
            hi_vals = [r0 * k for k in range(1 << m)]
            check(len(set(hi_vals)) == (1 << m), f"injectivity failed r0={r0}, m={m}")
            check(max(hi_vals) < (1 << (m + c_bits)), f"bit-width overflow r0={r0}, m={m}")
    print("  Exact injective middle-cut Schmidt decomposition SR = 2^m (r0 in {3,5,7,11,13}, m=1..8): PASS")


def main() -> None:
    t0_ns = time.perf_counter_ns()
    check_0_static_zero_float_audit()
    perms, rm13, perms_by_p01 = build_agl32_and_rm13()
    check_1_pauli_and_gowers_u3(rm13)
    check_2_apn_optimality_and_families()
    check_3_stabilizer_fidelity_dichotomy()
    check_4_clifford_block_and_factor_ceilings()
    check_5_carry_automata_and_all_n_certificates(perms, rm13, perms_by_p01)
    dt_ms = (time.perf_counter_ns() - t0_ns) // 1_000_000
    print(f"\nALL P032/S044 ZERO-FLOAT EXACT VERIFICATION CHECKS PASSED ({dt_ms} ms).")


if __name__ == "__main__":
    main()
