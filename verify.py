#!/usr/bin/env python3
"""Executable exact-arithmetic verification suite for:
"Stabilizer-Fidelity Dichotomy, Strengthened Difference-Energy Bounds,
and Zero-Gap Carry-Automaton Magic Certificates for Boolean Graph States"

Requirements: Python 3.10+ (standard library only, zero external packages).
Run with:
    python -O -u -B -W error verify.py
    python -u -B -W error verify.py

All mathematical verification predicates, sampling, and carry-automaton
certificates use exact integer / Fraction arithmetic with explicit
RuntimeError checks (zero bare assert statements), accompanied by a
syntactic AST regression safeguard covering the enumerated forms
(bare assert statements, float literals and names, true-division '/' and '/=',
unary-negative exponent literals in '**', '**=', and pow(), and
math/random/operator imports or .sample/.truediv attribute accesses).
"""
from __future__ import annotations

import ast
from collections import deque
from fractions import Fraction
import hashlib
import itertools
import time


# =============================================================================
# Core Utilities (Pure Integer / Fraction, Zero Bare Asserts)
# =============================================================================

class IntPRNG:
    """Deterministic pure-integer SplitMix64 PRNG (no stdlib random/math floats)."""

    def __init__(self, seed: int) -> None:
        self.state = seed & 0xFFFFFFFFFFFFFFFF

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

    def getrandbits(self, k: int) -> int:
        check(0 <= k <= 64, "k out of range for SplitMix64")
        return self.next_u64() & ((1 << k) - 1)

def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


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


def check_rounded_4dec_m2(m: int, n8: int, d_scaled_1e4: int) -> None:
    """Certify in exact integer arithmetic that M_2 = 4m - log2(n8) rounds to d_scaled_1e4 / 10^4.
    Handles both exact integers (when n8 is a power of 2) and non-integer strict rounding intervals:
        (2d - 1) / 20000 < 4m - log2(n8) < (2d + 1) / 20000.
    """
    check(n8 > 0, "N8 must be strictly positive")
    if (n8 & (n8 - 1)) == 0:
        exact_m2 = 4 * m - (n8.bit_length() - 1)
        check(exact_m2 * 10000 == d_scaled_1e4, f"exact M_2 mismatch at m={m}, n8={n8}")
        return
    # 80000*m - (2d + 1) < 20000 * log2(n8) < 80000*m - (2d - 1)
    lo_exp = 80000 * m - (2 * d_scaled_1e4 + 1)
    hi_exp = 80000 * m - (2 * d_scaled_1e4 - 1)
    p = pow(n8, 20000)
    check(lo_exp >= 0 and (1 << lo_exp) < p < (1 << hi_exp), f"4-dec M_2 rounding check failed m={m}, n8={n8}")


def check_rounded_4dec_gb(b: int, d_scaled_1e4: int) -> None:
    """Certify in exact integer arithmetic that g(b) = (1/b) log2((2^b + 1)/2)
    lies strictly inside the 4-decimal rounding interval ((2d - 1)/20000, (2d + 1)/20000).
    """
    # 2^{20000 + b*(2d - 1)} < (2^b + 1)^{20000} < 2^{20000 + b*(2d + 1)}
    p = pow((1 << b) + 1, 20000)
    lo_exp = 20000 + b * (2 * d_scaled_1e4 - 1)
    hi_exp = 20000 + b * (2 * d_scaled_1e4 + 1)
    check((1 << lo_exp) < p < (1 << hi_exp), f"4-dec g({b}) rounding check failed")


def check_rounded_2dec_fraction(val: Fraction, d_scaled_100: int) -> None:
    """Certify in exact Fraction arithmetic that val rounds strictly to d_scaled_100 / 100."""
    lo = Fraction(2 * d_scaled_100 - 1, 200)
    hi = Fraction(2 * d_scaled_100 + 1, 200)
    check(lo < val < hi, f"2-dec rounding check failed: {val} not in ({lo}, {hi})")


def sample_distinct(rng: IntPRNG, n_bits: int, size: int) -> list[int]:
    """Pure-integer distinct sampling from {0, ..., 2^{n_bits}-1} using IntPRNG (zero floats)."""
    check(0 <= size <= (1 << n_bits), "invalid sample size")
    seen: set[int] = set()
    result: list[int] = []
    while len(result) < size:
        x = rng.getrandbits(n_bits)
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result


# =============================================================================
# 0. Syntactic AST Safeguard
# =============================================================================

def check_0_static_ast_safeguard() -> None:
    print("=== [0] Syntactic AST Regression Safeguard (Enumerated Non-Exact Forms) ===")
    with open(__file__, "r", encoding="utf-8") as fh:
        source = fh.read()
    tree = ast.parse(source, filename=__file__)
    for node in ast.walk(tree):
        check(not isinstance(node, ast.Assert), "bare assert statement forbidden (must survive -O)")
        if isinstance(node, ast.Constant):
            check(not isinstance(node.value, float), f"float literal found: {node.value!r}")
        if isinstance(node, ast.BinOp):
            check(not isinstance(node.op, ast.Div), "true-division operator '/' forbidden")
            if isinstance(node.op, ast.Pow) and isinstance(node.right, ast.UnaryOp):
                check(not isinstance(node.right.op, ast.USub), "negative exponent literal forbidden")
        if isinstance(node, ast.AugAssign):
            check(not isinstance(node.op, ast.Div), "true-division '/=' forbidden")
            if isinstance(node.op, ast.Pow):
                check(
                    not (
                        isinstance(node.value, ast.UnaryOp)
                        and isinstance(node.value.op, ast.USub)
                    ),
                    "negative augmented exponent forbidden",
                )
        if isinstance(node, ast.Import):
            for alias in node.names:
                check(alias.name not in ("math", "random", "operator"), f"import {alias.name} forbidden")
        if isinstance(node, ast.ImportFrom):
            check(node.module not in ("math", "random", "operator"), f"from {node.module} import ... forbidden")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "pow":
            check(len(node.args) >= 2, "pow() requires at least 2 args")
            check(
                not (isinstance(node.args[1], ast.UnaryOp) and isinstance(node.args[1].op, ast.USub)),
                "negative exponent literal in pow() forbidden",
            )
        if isinstance(node, ast.Attribute):
            check(node.attr not in ("sample", "truediv"), f"attribute {node.attr} forbidden")
    float_names = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "float"]
    check(len(float_names) == 1, f"expected 1 'float' AST Name (this audit), got {len(float_names)}")
    print("  PASS: 0 asserts, 0 float literals, 0 '/' or '/=' ops, 0 negative pow literals, 0 math/random/operator imports.")


# =============================================================================
# Finite-Field Arithmetic over GF(2^m) = GF(2)[x] / (poly)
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
    """Certify that each poly in IRRED_POLYS is irreducible over GF(2) by checking that
    every nonzero element in GF(2)[x]/(poly) has multiplicative inverse a^{2^m - 2}.
    """
    for m, poly in IRRED_POLYS.items():
        check((poly >> m) == 1 and (poly & 1) == 1, f"bad degree/const term for m={m}")
        for a in range(1, 1 << m):
            check(gf_mul(a, gf_inv(a, m, poly), m, poly) == 1, f"zero divisor a={a} for m={m}")


# =============================================================================
# Exact Subset-State Evaluators (4^n Pauli Sum, O(E_+) Gowers-U^3, RM(1,3))
# =============================================================================

def exact_full_pauli_2_neg_m2(T_vals: list[int], n: int) -> Fraction:
    """Evaluate 2^{-M_2(|T>)} = 2^{-n} sum_{a,b} <T|P_{a,b}|T>^4 via the reduced Walsh
    character formula |<T|P_{a,b}|T>| = (1/M) |sum_{x in T_a} (-1)^{b.x}| using exact
    integer Walsh-Hadamard transforms over b in F_2^n.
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


def exact_operator_pauli_2_neg_m2(T_vals: list[int], n: int) -> Fraction:
    """Operator-level evaluation of 2^{-M_2(|T>)} = 2^{-n} sum_{a,b} <T|P_{a,b}|T>^4
    directly from Hermitian Pauli operators P_{a,b} = i^{w(a,b)} X^a Z^b acting on |T>
    in exact Gaussian-integer arithmetic (confirming Im(<T|P_{a,b}|T>) == 0 for every (a,b)).
    """
    M = len(T_vals)
    check(M > 0 and len(set(T_vals)) == M, "T_vals must be non-empty distinct elements")
    T_set = set(T_vals)
    ndim = 1 << n
    i_pows = ((1, 0), (0, 1), (-1, 0), (0, -1))
    total_num = 0
    for a in range(ndim):
        for b in range(ndim):
            w = (a & b).bit_count()
            pr, pi = i_pows[w & 3]
            s = 0
            for y in T_vals:
                if (y ^ a) in T_set:
                    s += -1 if ((b & y).bit_count() & 1) else 1
            re = pr * s
            im = pi * s
            check(im == 0, f"Hermitian Pauli expectation had nonzero imaginary part at a={a}, b={b}")
            total_num += re * re * re * re
    return Fraction(total_num, ndim * (M ** 4))


def exact_subset_energy_and_n8(T_vals: list[int]) -> tuple[int, int, int]:
    """Compute exact (E_+(T), N_8(T), max_{a!=0} |T cap (T^a)|) in O(E_+(T)) dictionary ops,
    and verify the strengthened per-difference bound E_+(T_a) >= 6 s(a)^2 - 8 s(a) for all a != 0.
    """
    check(
        len(T_vals) > 0 and len(set(T_vals)) == len(T_vals),
        "T_vals must be non-empty distinct elements",
    )
    diffs: dict[int, list[int]] = {}
    for x in T_vals:
        for y in T_vals:
            diffs.setdefault(x ^ y, []).append(x)
    E_plus = sum(len(xs) * len(xs) for xs in diffs.values())
    max_s = max((len(xs) for a, xs in diffs.items() if a != 0), default=0)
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
    """Count affine 3-cubes in T^8 and verify every bit plane lies in RM(1,3)."""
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


def count_rm13_8tuples_literal(T_vals: list[int], n: int, rm13: set[int]) -> int:
    """Literally enumerate all |T|^8 tuples in T^8 and filter solely by RM(1,3) bit-plane membership."""
    count = 0
    for tup in itertools.product(T_vals, repeat=8):
        ok = True
        for bit in range(n):
            mask = (
                (((tup[0] >> bit) & 1) << 0)
                | (((tup[1] >> bit) & 1) << 1)
                | (((tup[2] >> bit) & 1) << 2)
                | (((tup[3] >> bit) & 1) << 3)
                | (((tup[4] >> bit) & 1) << 4)
                | (((tup[5] >> bit) & 1) << 5)
                | (((tup[6] >> bit) & 1) << 6)
                | (((tup[7] >> bit) & 1) << 7)
            )
            if mask not in rm13:
                ok = False
                break
        if ok:
            count += 1
    return count


# =============================================================================
# 1. Exact 4^n Pauli-Sum, RM(1,3) & Exact CCZ Amplitude Cross-Checks
# =============================================================================

def check_1_pauli_gowers_and_ccz_clifford(rm13: set[int]) -> None:
    print("\n=== [1] Pauli Fourth-Moment (Operator & Walsh), RM(1,3) & Exact CCZ Checks (Prop. 1, Thm. 2(3)) ===")
    verify_irreducible_polys()

    # Graph states: Gold cube & field inversion for m = 2, 3, 4 (n = 4, 6, 8; up to 4^8 = 65,536 Paulis)
    for m in (2, 3, 4):
        poly = IRRED_POLYS[m]
        M = 1 << m
        n = 2 * m
        for name, fn in (("k^3", gf_cube), ("inv", gf_inv)):
            T_vals = [(fn(k, m, poly) << m) | k for k in range(M)]
            _, n8, _ = exact_subset_energy_and_n8(T_vals)
            p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
            check(p_exact == Fraction(n8, M ** 4), f"Pauli Walsh mismatch at m={m} {name}")
            if m == 2:
                op_exact = exact_operator_pauli_2_neg_m2(T_vals, n)
                check(op_exact == p_exact, f"Direct operator P_{{a,b}} mismatch at m={m} {name}")
                rm_cnt = count_rm13_8tuples_direct(T_vals, n, rm13)
                check(rm_cnt == n8, f"RM(1,3) count mismatch at m={m} {name}")
        op_note = " + direct operator P_{a,b}" if m == 2 else ""
        print(f"  m={m} (n={n}q, 4^n={1 << (2 * n):5d} Paulis): k^3 & inv Walsh{op_note} == Gowers-U^3 PASS")

    # Multiplication-graph state |Gamma_{3, m}> for m = 0, 1, 2 (n = 2, 4, 6)
    for m in (0, 1, 2):
        M = 1 << m
        n = 2 * m + 2
        T_vals = [((3 * k) << m) | k for k in range(M)]
        _, n8, _ = exact_subset_energy_and_n8(T_vals)
        p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
        check(p_exact == Fraction(n8, M ** 4), f"Pauli Walsh mismatch on Gamma_{{3,{m}}}")
        check(exact_operator_pauli_2_neg_m2(T_vals, n) == p_exact, f"Operator P_{{a,b}} mismatch on Gamma_{{3,{m}}}")
        rm_cnt = count_rm13_8tuples_direct(T_vals, n, rm13)
        check(rm_cnt == n8, f"RM(1,3) count mismatch on Gamma_{{3,{m}}}")
        print(f"  |Gamma_{{3,{m}}}> (n={n}q, 4^n={1 << (2 * n):4d} Paulis): Walsh + operator P_{{a,b}} == Gowers-U^3 == RM(1,3) (N8={n8}) PASS")

    # Arbitrary non-power-of-2 subsets T at n = 4, 6 using pure-integer sample_distinct (ZERO floats!)
    rng = IntPRNG(20261217)
    for n, sizes in ((4, (1, 3, 5, 7, 11)), (6, (5, 9, 13))):
        for sz in sizes:
            T_vals = sample_distinct(rng, n, sz)
            _, n8, _ = exact_subset_energy_and_n8(T_vals)
            p_exact = exact_full_pauli_2_neg_m2(T_vals, n)
            check(p_exact == Fraction(n8, sz ** 4), f"Random subset mismatch n={n} |T|={sz}")
            if n == 4:
                check(count_rm13_8tuples_direct(T_vals, n, rm13) == n8, "RM(1,3) random subset mismatch")
    print("  Arbitrary subsets (|T| in {1,3,5,7,9,11,13}, n in {4,6}, pure-int sampling): EXACT PASS")

    # Literal T^8 enumeration regression checks (independent check of the reverse RM(1,3) implication):
    for lit_T, lit_n, exp_n8 in (([0, 1, 2], 3, 45), ([0, 5, 6, 7], 4, 88)):
        _, n8_lit, _ = exact_subset_energy_and_n8(lit_T)
        lit_cnt = count_rm13_8tuples_literal(lit_T, lit_n, rm13)
        p_lit = exact_operator_pauli_2_neg_m2(lit_T, lit_n)
        check(
            lit_cnt == exp_n8 and n8_lit == exp_n8 and p_lit == Fraction(exp_n8, len(lit_T) ** 4),
            f"Literal T^8 RM(1,3) mismatch on {lit_T}: {lit_cnt} vs {n8_lit} vs {exp_n8}",
        )
    print("  Literal T^8 RM(1,3) & operator P_{a,b} reverse-implication checks ({0,1,2}->45, {0,5,6,7}->88): EXACT PASS")

    # Exact amplitude-by-amplitude Clifford transformation check (Theorem 2(3)):
    # Bit ordering: (y1, y0, k1, k0) with bit 3 = y1, bit 2 = y0, bit 1 = k1, bit 0 = k0.
    # |Gamma_{k^3, 2}> = (1/2) sum_{k=0}^3 |k^3, k>.
    # Apply I_{y1} tensor (H X)_{y0} tensor X_{k1} tensor X_{k0}:
    # after_x stores 2 times the amplitudes after the X gates.
    # Applying sqrt(2)*H gives 2*sqrt(2) times the final amplitudes.
    T_k3_m2 = [(gf_cube(k, 2, IRRED_POLYS[2]) << 2) | k for k in range(4)]
    check(T_k3_m2 == [0b0000, 0b0101, 0b0110, 0b0111], f"unexpected T_{{k^3,2}}: {T_k3_m2}")
    # Step 1: apply X on qubits y0, k1, k0 (mask 0b0111):
    after_x = [0] * 16
    for state in T_k3_m2:
        after_x[state ^ 0b0111] = 1  # stores 2 * (1/2) = 1
    # Step 2: apply sqrt(2)*H on qubit y0 (bit 2, mask 0b0100):
    # Resulting integer entries represent 2*sqrt(2) * amplitude.
    after_hx = [0] * 16
    for idx, amp in enumerate(after_x):
        if amp == 0:
            continue
        bit_y0 = (idx >> 2) & 1
        idx0 = idx & ~0b0100
        idx1 = idx | 0b0100
        if bit_y0 == 0:
            after_hx[idx0] += amp
            after_hx[idx1] += amp
        else:
            after_hx[idx0] += amp
            after_hx[idx1] -= amp
    # Expected 2*sqrt(2) * (|0> tensor |CCZ>): +1 on 0..6, -1 on 7, 0 on 8..15!
    expected_0_ccz = [1, 1, 1, 1, 1, 1, 1, -1] + [0] * 8
    check(after_hx == expected_0_ccz, f"amplitude mismatch: {after_hx} != {expected_0_ccz}")
    # Also cross-check 2^{-M_2(|CCZ>)} = 11/32 directly over all 64 3-qubit Paulis:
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
    check(Fraction(ccz_num, 8 * (8 ** 4)) == Fraction(11, 32), "2^(-M_2(|CCZ>)) != 11/32")
    check(exact_full_pauli_2_neg_m2(T_k3_m2, 4) == Fraction(11, 32), "Gamma_{k^3,2} != 11/32")
    print("  Exact 16-amplitude check (I tensor HX tensor X tensor X)|Gamma_{k^3,2}> == |0>|CCZ> & 2^{-M_2}=11/32: PASS")


# =============================================================================
# 2. Theorem 1, Theorem 3(1)-(2), and Complete Table 1 Certification
# =============================================================================

def check_2_apn_optimality_and_table1() -> None:
    print("\n=== [2] Strengthened Energy Bounds (Thm. 1), Families (Thm. 3) & Complete Table 1 ===")

    # Literal Table 1 integer fixtures (SR, E_+, N_8) and 4-decimal M_2 entries (scaled by 10^4):
    table1_k3 = {
        2: (2, 40, 88, 15406),
        3: (8, 176, 400, 33561),
        4: (6, 736, 1696, 52721),
        5: (32, 3008, 6976, 72318),
        6: (22, 12160, 28288, 92121),
        7: (128, 48896, 113920, 112023),
        8: (86, 196096, 457216, 131975),
        9: (512, 785408, 1831936, 151951),
    }
    table1_inv = {
        2: (4, 64, 256, 0),
        3: (8, 176, 400, 33561),
        4: (16, 856, 2536, 46917),
        5: (32, 3008, 6976, 72318),
        6: (64, 12664, 31816, 90425),
        7: (128, 48896, 113920, 112023),
        8: (256, 198136, 471496, 131531),
        9: (512, 785408, 1831936, 151951),
    }

    print("  [Gold cube |Gamma_{k^3, m}>, m = 2..9]:")
    for m in range(2, 10):
        poly = IRRED_POLYS[m]
        M = 1 << m
        f_vals = [gf_cube(k, m, poly) for k in range(M)]
        T_vals = [(f_vals[k] << m) | k for k in range(M)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        exp_sr_lit, exp_ep_lit, exp_n8_lit, exp_m2_lit = table1_k3[m]
        check(du == 2, f"Gold cube m={m} not APN: du={du}")
        check(ep == 3 * M * M - 2 * M and ep == exp_ep_lit, f"Gold cube m={m} E_+ mismatch")
        check(n8 == 7 * M * M - 6 * M and n8 == exp_n8_lit, f"Gold cube m={m} N_8 mismatch")
        im_sz = len(set(f_vals))
        exp_im = M if (m & 1) else ((M + 2) // 3)
        check(im_sz == exp_im and im_sz == exp_sr_lit, f"Gold cube m={m} SR={im_sz} != {exp_im}")
        check_rounded_4dec_m2(m, n8, exp_m2_lit)
        print(
            f"    m={m} (n={2*m:2d}q): DU=2, SR={im_sz:3d}, E_+={ep:7d}, N_8={n8:8d}, "
            f"M_2~{exp_m2_lit // 10000}.{exp_m2_lit % 10000:04d} [EXACT APN & TABLE 1]"
        )

    # Second Gold power k^5 (i=2): APN iff gcd(2, m) == 1 (odd m)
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

    print("  [Field inversion |Gamma_{inv, m}>, m = 2..9 (m=8: AES field-inversion component)]:")
    for m in range(2, 10):
        poly = IRRED_POLYS[m]
        M = 1 << m
        f_vals = [gf_inv(k, m, poly) for k in range(M)]
        check(len(set(f_vals)) == M, f"field inversion m={m} not bijective")
        T_vals = [(f_vals[k] << m) | k for k in range(M)]
        ep, n8, du = exact_subset_energy_and_n8(T_vals)
        exp_sr_lit, exp_ep_lit, exp_n8_lit, exp_m2_lit = table1_inv[m]
        check(M == exp_sr_lit, f"inv m={m} SR literal mismatch")
        if m & 1:
            check(du == 2, f"inv odd m={m} du={du}")
            check(ep == 3 * M * M - 2 * M and ep == exp_ep_lit, f"inv odd m={m} E_+ mismatch")
            check(n8 == 7 * M * M - 6 * M and n8 == exp_n8_lit, f"inv odd m={m} N_8 mismatch")
            tag = "ODD  (EXACT APN)"
        else:
            check(du == 4, f"inv even m={m} du={du}")
            check(ep == 3 * M * M + 6 * M - 8 and ep == exp_ep_lit, f"inv even m={m} E_+ mismatch")
            check(n8 == 7 * M * M + 50 * M - 56 and n8 == exp_n8_lit, f"inv even m={m} N_8 mismatch")
            tag = "EVEN (EXACT F_4)" + (" [RIJNDAEL]" if m == 8 else "")
        check_rounded_4dec_m2(m, n8, exp_m2_lit)
        print(
            f"    m={m} (n={2*m:2d}q): DU={du}, SR={M:3d}, E_+={ep:7d}, N_8={n8:8d}, "
            f"M_2~{exp_m2_lit // 10000}.{exp_m2_lit % 10000:04d} [{tag}]"
        )

    # Exhaustive strict iff verification over ALL 256 functions at m=2 + 100 random at m=3,4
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

    rng = IntPRNG(424242)
    for m in (3, 4):
        M = 1 << m
        apn_ep = 3 * M * M - 2 * M
        apn_n8 = 7 * M * M - 6 * M
        for _ in range(50):
            f_rand = [rng.getrandbits(m) for _ in range(M)]
            T_vals = [(f_rand[k] << m) | k for k in range(M)]
            ep, n8, du = exact_subset_energy_and_n8(T_vals)
            check(ep >= apn_ep and n8 >= apn_n8, f"random m={m} bound violated")
            check((ep == apn_ep) == (du == 2) and (n8 == apn_n8) == (du == 2), f"random m={m} iff violated")
    print(f"  Exhaustive m=2 (all 256 funcs: {apn_count_m2} APN, 0 APN bijections) + 100 random m=3,4: EXACT PASS")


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


def exact_matrix_rank_q(mat: list[list[Fraction]]) -> int:
    """Exact rank of a rational matrix over Q via Fraction Gaussian elimination."""
    if not mat:
        return 0
    rows = [list(r) for r in mat]
    n_rows = len(rows)
    n_cols = len(rows[0])
    rank = 0
    for col in range(n_cols):
        piv = None
        for r in range(rank, n_rows):
            if rows[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][col]
        for r in range(rank + 1, n_rows):
            if rows[r][col] != 0:
                fac = rows[r][col] * Fraction(pv.denominator, pv.numerator)
                for c in range(col, n_cols):
                    rows[r][c] -= fac * rows[rank][c]
        rank += 1
        if rank == n_rows:
            break
    return rank


def exact_schmidt_rank_subset(T_vals: list[int], n: int, subset_qubits: tuple[int, ...]) -> int:
    """Exact Schmidt rank of uniform subset state |T> across bipartition subset_qubits | complement."""
    sub = list(subset_qubits)
    comp = [q for q in range(n) if q not in sub]
    row_dim = 1 << len(sub)
    col_dim = 1 << len(comp)
    mat = [[Fraction(0)] * col_dim for _ in range(row_dim)]
    for x in T_vals:
        ri = 0
        for idx, q in enumerate(sub):
            if (x >> q) & 1:
                ri |= 1 << idx
        ci = 0
        for idx, q in enumerate(comp):
            if (x >> q) & 1:
                ci |= 1 << idx
        mat[ri][ci] = Fraction(1)
    return exact_matrix_rank_q(mat)


def verify_triple_plane_stabilizer_decomposition(
    T_vals: list[int],
    n: int,
    check_pauli_stab: bool = False,
) -> Fraction:
    """Verify the universal triple-plane stabilizer decomposition for |T> (|T| = M >= 3):
        |T> = (1 / (sqrt(M) * C(M-1, 2))) * sum_{|D|=3} (|A_D^+> + |A_D^->),
    confirming exact affine-plane quadratic-phase stabilizer structure for every |A_D^+/->,
    exact amplitude-by-amplitude equality across all 2^n basis states, and exact
    squared l_1-norm = 4M / 9 (establishing xi(|T>) <= 4M / 9).
    """
    M = len(T_vals)
    check(M >= 3 and len(set(T_vals)) == M, "need M >= 3 distinct elements")
    ndim = 1 << n
    # Accumulate the actual sum of the normalized plane states.
    # Each nonzero amplitude is +1/2 or -1/2.
    accum = [Fraction(0)] * ndim
    n_triples = 0
    for x, y, z in itertools.combinations(T_vals, 3):
        w = x ^ y ^ z
        # Verify A_D = {x, y, z, w} is a 2-dimensional affine subspace of F_2^n (4 distinct elements)
        plane = {x, y, z, w}
        check(len(plane) == 4, "triple affine span failed to have size 4")
        # Linear parameterization (u1, u2) -> x ^ u1*(y^x) ^ u2*(z^x):
        v1 = y ^ x
        v2 = z ^ x
        check(x ^ v1 == y and x ^ v2 == z and x ^ v1 ^ v2 == w, "affine plane coords mismatch")
        # Quadratic phase q^-(u1, u2) = 2*u1*u2 (mod 4) => (-1)^{u1*u2} gives (+1,+1,+1,-1) on (x,y,z,w):
        for u1 in (0, 1):
            for u2 in (0, 1):
                pt = x ^ (v1 if u1 else 0) ^ (v2 if u2 else 0)
                s_plus = Fraction(1, 2)
                s_minus = Fraction(-1, 2) if (u1 & u2) else Fraction(1, 2)
                accum[pt] += s_plus + s_minus
        # Optionally verify via full 4^n Pauli sum that BOTH |A_D^+> and |A_D^-> satisfy 2^{-M_2} == 1 (stabilizer!)
        if check_pauli_stab:
            for sign_w in (1, -1):
                # 2*|A_D> has amplitudes in {0, +1, -1}; exact 2^{-M_2} = (1 / (2^n * 16^2)) * sum_{a,b} W^4
                amps = [0] * ndim
                amps[x] = 1
                amps[y] = 1
                amps[z] = 1
                amps[w] = sign_w
                pnum = 0
                for a in range(ndim):
                    vec = [amps[idx] * amps[idx ^ a] for idx in range(ndim)]
                    h = 1
                    while h < ndim:
                        for i in range(0, ndim, h << 1):
                            for j in range(i, i + h):
                                u, v = vec[j], vec[j + h]
                                vec[j] = u + v
                                vec[j + h] = u - v
                        h <<= 1
                    pnum += sum(val * val * val * val for val in vec)
                check(Fraction(pnum, ndim * (4 ** 4)) == Fraction(1, 1), "triple-plane term not stabilizer")
        n_triples += 1

    check(n_triples == (M * (M - 1) * (M - 2)) // 6, "triple count mismatch")
    denom = ((M - 1) * (M - 2)) // 2
    T_set = set(T_vals)
    # Check exact amplitude equality: accum / denom == 1_T (which equals sqrt(M) * |T>)
    for idx in range(ndim):
        expected = Fraction(1) if idx in T_set else Fraction(0)
        check(accum[idx] == expected * denom, f"triple-plane amplitude mismatch at idx={idx}")
    # Squared l_1-norm = (2 * C(M, 3) / (sqrt(M) * C(M-1, 2)))^2 = (2 * n_triples)^2 / (M * denom^2)
    l1_sq = Fraction((2 * n_triples) ** 2, M * denom * denom)
    check(l1_sq == Fraction(4 * M, 9), f"squared l_1-norm {l1_sq} != 4M/9")
    return l1_sq


def verify_non_sidon_plane_collapse(
    T_vals: list[int],
    plane: tuple[int, int, int, int],
    n: int,
    check_pauli_plane: bool = False,
) -> Fraction:
    """Verify Corollary 1's strict non-Sidon upper bound via 4-triple affine-plane collapse:
    replacing the 4 triples inside a 4-point affine plane A <= T (8 terms, norm 8) by
    6 |A> (1 flat stabilizer term, norm 6) preserves |T> identically and yields
        xi(|T>) <= (2 C(M, 3) - 2)^2 / (M C(M-1, 2)^2) < 4M / 9.
    """
    M = len(T_vals)
    T_set = set(T_vals)
    plane_set = set(plane)
    check(M >= 4 and len(T_set) == M, "need M >= 4 distinct elements")
    check(len(plane_set) == 4 and plane_set.issubset(T_set), "plane must be 4 distinct elements of T")
    check((plane[0] ^ plane[1] ^ plane[2] ^ plane[3]) == 0, "plane elements must sum to 0")
    if check_pauli_plane:
        check(exact_full_pauli_2_neg_m2(list(plane), n) == Fraction(1, 1), "|A> not stabilizer")
    ndim = 1 << n
    accum = [Fraction(0)] * ndim
    collapsed_triples = 0
    kept_triples = 0
    for x, y, z in itertools.combinations(T_vals, 3):
        if x in plane_set and y in plane_set and z in plane_set:
            collapsed_triples += 1
            continue
        v1 = y ^ x
        v2 = z ^ x
        for u1 in (0, 1):
            for u2 in (0, 1):
                pt = x ^ (v1 if u1 else 0) ^ (v2 if u2 else 0)
                s_plus = Fraction(1, 2)
                s_minus = Fraction(-1, 2) if (u1 & u2) else Fraction(1, 2)
                accum[pt] += s_plus + s_minus
        kept_triples += 1
    check(collapsed_triples == 4, f"expected 4 triples inside plane A, got {collapsed_triples}")
    # Add single stabilizer term 6 |A> = 3 * sum_{x in A} |x> (coefficient 6 on normalized |A> = (1/2) sum |x>)
    for x in plane:
        accum[x] += Fraction(3)
    denom = ((M - 1) * (M - 2)) // 2
    for idx in range(ndim):
        expected = Fraction(1) if idx in T_set else Fraction(0)
        check(accum[idx] == expected * denom, f"collapsed decomposition mismatch at idx={idx}")
    total_triples = kept_triples + collapsed_triples
    check(total_triples == (M * (M - 1) * (M - 2)) // 6, "collapsed triple count mismatch")
    l1_num = 2 * kept_triples + 6
    check(l1_num == 2 * total_triples - 2, "collapsed l1 numerator mismatch")
    l1_sq = Fraction(l1_num * l1_num, M * denom * denom)
    check(l1_sq < Fraction(4 * M, 9), f"collapsed bound {l1_sq} not strictly < 4M/9")
    return l1_sq


def check_3_stabilizer_fidelity_dichotomy() -> None:
    print("\n=== [3] APN Stabilizer-Fidelity Dichotomy via Affine-Subspace Maximization (Prop. 3(1), Thm. 2, Cor. 1) ===")

    # 3a. Exhaustive m = 2 (n = 4): all 256 functions vs all 307 affine subspaces of F_2^4
    subs4 = enumerate_linear_subspaces(4)
    expected_dims4 = [1, 15, 35, 15, 1]
    check([len(s) for s in subs4] == expected_dims4, "F_2^4 linear subspace counts mismatch")
    total_aff4 = sum(len(subs4[d]) * (1 << (4 - d)) for d in range(5))
    check(total_aff4 == 307, f"expected 307 affine subspaces in F_2^4, got {total_aff4}")
    for code in range(256):
        f_vals = [(code >> (2 * k)) & 3 for k in range(4)]
        T_vals = [(f_vals[k] << 2) | k for k in range(4)]
        ep, _, du = exact_subset_energy_and_n8(T_vals)
        f_stab, _, _ = exact_f_stab_subset(T_vals, subs4)
        check(f_stab ** 3 <= Fraction(ep, 64), "Prop. 3 violated at m=2")
        if du == 2:
            check(f_stab == Fraction(9, 16), f"APN m=2 F_stab={f_stab} != 9/16")
        else:
            check(f_stab == Fraction(1, 1), f"Non-APN m=2 F_stab={f_stab} != 1")
    print(f"  Exhaustive m=2 (all 256 funcs x {total_aff4} affine subspaces of F_2^4): exact 9/16 vs 1 dichotomy PASS")

    # 3b. Exhaustive m = 3 (n = 6): all 26,387 affine subspaces of F_2^6 (exact expected fidelities checked!)
    subs6 = enumerate_linear_subspaces(6)
    expected_dims6 = [1, 63, 651, 1395, 651, 63, 1]
    check([len(s) for s in subs6] == expected_dims6, "F_2^6 linear subspace counts mismatch")
    total_aff6 = sum(len(subs6[d]) * (1 << (6 - d)) for d in range(7))
    check(total_aff6 == 26387, f"expected 26,387 affine subspaces in F_2^6, got {total_aff6}")
    poly3 = IRRED_POLYS[3]
    f_cube3 = [gf_cube(k, 3, poly3) for k in range(8)]
    f_inv3 = [gf_inv(k, 3, poly3) for k in range(8)]
    f_swap3 = list(f_cube3)
    f_swap3[0], f_swap3[1] = f_swap3[1], f_swap3[0]
    f_p7_3 = [gf_pow(k, 7, 3, poly3) for k in range(8)]

    for name, f_vals, exp_du, exp_f_stab in (
        ("k^3 (APN)", f_cube3, 2, Fraction(9, 32)),
        ("inv (APN)", f_inv3, 2, Fraction(9, 32)),
        ("swap-k^3 (non-APN bij)", f_swap3, 4, Fraction(1, 2)),
        ("k^7 (non-APN)", f_p7_3, 6, Fraction(49, 64)),
    ):
        T_vals = [(f_vals[k] << 3) | k for k in range(8)]
        ep, _, du = exact_subset_energy_and_n8(T_vals)
        check(du == exp_du, f"{name}: du={du} != {exp_du}")
        f_stab, s_b, a_b = exact_f_stab_subset(T_vals, subs6)
        check(f_stab == exp_f_stab, f"{name}: exact F_stab={f_stab} != {exp_f_stab}")
        check(f_stab ** 3 <= Fraction(ep, 8 ** 3), f"Prop. 3 violated on {name}")
        sidon_gen = Fraction(4 * du * du, (4 * du - 1) * 8)
        check(f_stab <= sidon_gen, f"General delta-DU Sidon bound violated on {name}")
        # Also cross-check fourth-moment fidelity bound F_stab^4 <= 2^{-M_2} = N_8 / M^4 (Prop. 3(2)):
        _, n8_val, _ = exact_subset_energy_and_n8(T_vals)
        check(f_stab ** 4 <= Fraction(n8_val, 8 ** 4), f"F_stab^4 <= 2^(-M_2) failed on {name}")
        print(
            f"  m=3 (6q, {total_aff6} affine subspaces, Prop. 3(1)) {name:24s}: DU={du}, "
            f"F_stab={f_stab} == {exp_f_stab} (s={s_b}, |A|={a_b}) PASS"
        )

    # 3c. Verify Sidon arithmetic inequality 4 s^2 <= 9 * 2^d (delta=2, 0 <= s <= 200)
    # and delta=4 power-of-2 tightening s^2 <= 4 * 2^d for all 0 <= s <= 22 (first exception s=23, d=7: 529 > 512)
    for s in range(0, 201):
        rhs_min = (s * (s - 1)) // 2 + 1
        d = 0
        while (1 << d) < rhs_min:
            d += 1
        check(4 * s * s <= 9 * (1 << d), f"Sidon inequality failed at s={s}, d={d}")
    for s in range(0, 23):
        d = 0
        while 4 * (1 << d) < s * s - s + 4:
            d += 1
        check(s * s <= 4 * (1 << d), f"delta=4 tightening failed at s={s}, d={d}")
    d23 = 0
    while 4 * (1 << d23) < 23 * 23 - 23 + 4:
        d23 += 1
    check(d23 == 7 and 23 * 23 > 4 * (1 << d23), "expected first delta=4 exception at s=23, d=7")
    print("  Exact integer Sidon inequalities checked (delta=2: s<=200; delta=4: s<=22 exact, first exc. s=23, d=7) PASS")

    # 3d. Verify Corollary 1 (exact triple-plane stabilizer decomposition & exact xi = 4M/9 for Sidon/APN!):
    # (i) M=3 Sidon set T = {0, 1, 2} in F_2^2 (exact xi = 4/3, full Pauli stabilizer check on terms)
    subs2 = enumerate_linear_subspaces(2)
    f_m3, _, _ = exact_f_stab_subset([0, 1, 2], subs2)
    check(f_m3 == Fraction(3, 4), f"M=3 Sidon F_stab={f_m3} != 3/4")
    xi_m3 = verify_triple_plane_stabilizer_decomposition([0, 1, 2], 2, check_pauli_stab=True)
    check(xi_m3 == Fraction(4, 3) and xi_m3 == Fraction(1, f_m3), "M=3 Sidon exact extent mismatch")
    # (ii) m=2 APN Gold cube |Gamma_{k^3, 2}> (M=4, n=4; exact xi = 16/9, full 4^4 Pauli stab check)
    T_k3_m2 = [(gf_cube(k, 2, IRRED_POLYS[2]) << 2) | k for k in range(4)]
    xi_k3_m2 = verify_triple_plane_stabilizer_decomposition(T_k3_m2, 4, check_pauli_stab=True)
    check(xi_k3_m2 == Fraction(16, 9), "m=2 k^3 exact extent != 16/9")
    # (iii) m=3 APN Gold cube & inversion (M=8, n=6; 56 triples = 112 stabilizer terms, exact xi = 32/9)
    for name, f_vals in (("k^3", f_cube3), ("inv", f_inv3)):
        T_vals = [(f_vals[k] << 3) | k for k in range(8)]
        xi_ub = verify_triple_plane_stabilizer_decomposition(T_vals, 6, check_pauli_stab=False)
        check(xi_ub == Fraction(32, 9), f"m=3 {name} exact extent != 32/9")
    # (iv) Non-Sidon subset M=5, n=4 (universal upper bound xi <= 20/9, full Pauli stab check)
    xi_ns5 = verify_triple_plane_stabilizer_decomposition([0, 1, 2, 3, 4], 4, check_pauli_stab=True)
    check(xi_ns5 == Fraction(20, 9), "M=5 universal triple-plane UB != 20/9")
    # (v) Strict non-Sidon affine-plane collapse (Corollary 1 iff characterization: xi(|T>) < 4M/9):
    T_inv_m2 = [(gf_inv(k, 2, IRRED_POLYS[2]) << 2) | k for k in range(4)]
    xi_col4 = verify_non_sidon_plane_collapse(T_inv_m2, tuple(T_inv_m2), 4, check_pauli_plane=True)
    check(xi_col4 == Fraction(1, 1), f"m=2 inv collapse {xi_col4} != 1")
    xi_col5 = verify_non_sidon_plane_collapse([0, 1, 2, 3, 4], (0, 1, 2, 3), 4, check_pauli_plane=True)
    check(xi_col5 == Fraction(9, 5), f"M=5 collapse {xi_col5} != 9/5")
    T_swap3 = [(f_swap3[k] << 3) | k for k in range(8)]
    # Find an explicit 4-point affine plane inside T_swap3
    swap3_plane = None
    T_swap3_set = set(T_swap3)
    for x, y, z in itertools.combinations(T_swap3, 3):
        w = x ^ y ^ z
        if w in T_swap3_set and w not in (x, y, z):
            swap3_plane = (x, y, z, w)
            break
    check(swap3_plane is not None, "no affine plane found in non-APN T_swap3")
    xi_col8 = verify_non_sidon_plane_collapse(T_swap3, swap3_plane, 6, check_pauli_plane=False)
    check(xi_col8 == Fraction(3025, 882), f"m=3 swap-k^3 collapse {xi_col8} != 3025/882")
    print(
        "  Corollary 1 triple-plane decomposition & non-Sidon collapse "
        "(Sidon/APN exact xi=4M/9; non-Sidon strict: m=2 inv<=1, M=5<=9/5, m=3 swap<=3025/882<32/9): EXACT PASS"
    )


# =============================================================================
# 4. Complete Table 2, All-b / Linear-Fraction & Factor-Count Ceilings
# =============================================================================

def min_m_apn_beats_b(b: int) -> int:
    base = (1 << b) + 1
    m = 2
    while True:
        lhs = ((7 * (1 << m) - 6) ** b) * (base ** (2 * m))
        rhs = 1 << ((3 * b + 2) * m)
        if lhs < rhs:
            return m
        m += 1


def min_even_m_inv_beats_b(b: int) -> int:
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
    print("\n=== [4] Exact Complete Table 2, All-b & Factor-Count Clifford Ceilings (Prop. 2, Thm. 3) ===")

    # 4a. Strict monotonicity of density g(k) = (1/k) log2((2^k+1)/2) for 1 <= k < b <= 30
    for k in range(1, 30):
        for b in range(k + 1, 31):
            lhs = (1 << k) * (((1 << k) + 1) ** b)
            rhs = (1 << b) * (((1 << b) + 1) ** k)
            check(lhs < rhs, f"g({k}) < g({b}) failed")
    print("  Exact integer block-density monotonicity g(k) < g(b) for 1 <= k < b <= 30 PASS")

    # 4b. Exact integer certification of rational bounds on 1/log2(7) (6 decimals), log2(7), and ALL 10 Table 2 g(b) values!
    check(7 ** 3562065 < (1 << 10000000) < 7 ** 3562075, "1/log2(7) 6-decimal rounding bracket failed")
    check(check_log2_ratio_gt(7, 1, 280735, 100000), "log2(7) LB failed")
    check(check_log2_ratio_lt(7, 1, 280736, 100000), "log2(7) UB failed")

    table2_gb = {
        1: 5850, 2: 6610, 3: 7233, 4: 7719, 5: 8089,
        8: 8757, 10: 9001, 20: 9500, 50: 9800, 100: 9900,
    }
    expected_apn = {1: 8, 2: 10, 3: 12, 4: 14, 5: 16, 8: 24, 10: 30, 20: 58, 50: 142, 100: 282}
    expected_inv = {1: 8, 2: 12, 3: 12, 4: 16, 5: 16, 8: 24, 10: 32, 20: 60, 50: 144, 100: 284}

    for b in (1, 2, 3, 4, 5, 8, 10, 20, 50, 100):
        check_rounded_4dec_gb(b, table2_gb[b])
        m0 = min_m_apn_beats_b(b)
        check(m0 >= b + 1, f"m0({b})={m0} must be >= b+1")
        check(2 * m0 == expected_apn[b], f"APN n0({b})={2*m0} != {expected_apn[b]}")
        base = (1 << b) + 1
        m_prev = m0 - 1
        check(((7 * (1 << m_prev) - 6) ** b) * (base ** (2 * m_prev)) >= (1 << ((3 * b + 2) * m_prev)), "m0 not minimal")
        for m in range(b + 1, m0 + 4):
            r_num = ((7 * (1 << (m + 1)) - 6) ** b) * (base * base)
            r_den = ((2 * (7 * (1 << m) - 6)) ** b) * (1 << (2 * b + 2))
            check(152 * r_num <= 99 * r_den, f"Decay ratio > 99/152 at b={b}, m={m}")

        m_inv = min_even_m_inv_beats_b(b)
        check(2 * m_inv == expected_inv[b], f"even-inv n0({b})={2*m_inv} != {expected_inv[b]}")
        if m_inv >= 4:
            mp = m_inv - 2
            Mp = 1 << mp
            n8p = 7 * Mp * Mp + 50 * Mp - 56
            check((n8p ** b) * (base ** (2 * mp)) >= (1 << ((4 * b + 2) * mp)), "even-inv threshold not minimal")
        print(
            f"  b={b:3d}: g(b)~0.{table2_gb[b]:04d} | APN even n >= {2*m0:3d} (m >= {m0:3d}) | "
            f"even-inv 4|n >= {2*m_inv:3d} [TABLE 2 PASS]"
        )

    # 4c. Universal factor-count bounds (including Thm. 3(4) partition-sensitive m=6 regression check)
    check((4 ** 7) > 7 * (3 ** 7), "4^7 > 7 * 3^7 failed")
    check((64 ** 3) > 7 * (33 ** 3), "64^3 > 7 * 33^3 failed (r <= 2 for b_min >= 5)")
    check((8 ** 5) > 7 * (5 ** 5), "8^5 > 7 * 5^5 failed (r <= 4 for b_min >= 2)")
    # Even-dimensional field inversion:
    # - At m=8 (n=16) and all even m >= 8, the coarse bound (4/3)^7 suffices:
    n8_inv8 = 7 * (256 ** 2) + 50 * 256 - 56
    check(Fraction(n8_inv8, 256 ** 2) < Fraction(4, 3) ** 7, "even-inv m=8 coarse 7-factor check failed")
    # - At m=6 (n=12), any 7-factor partition of 12 qubits has a block of size >= 2, giving (8/5)*(4/3)^6:
    n8_inv6 = 7 * (64 ** 2) + 50 * 64 - 56
    check(
        Fraction(8, 5) * (Fraction(4, 3) ** 6) > Fraction(n8_inv6, 64 ** 2),
        "Seven-factor exclusion failed for inversion at m=6",
    )
    print(
        f"  Universal factor-count bounds: APN r<=6 (all even n), b_min>=2 => r<=4, b_min>=5 => r<=2; "
        f"even-inv r<=6 for ALL even m>=6 (m=6 exact: 32768/3645 > 3977/512) PASS"
    )


# =============================================================================
# 5. Carry-Automaton Transfer Matrices, Zero-Float Certificates & Table 3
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
        best_state: tuple[int, ...] = best  # type: ignore[assignment]
        canon_cache[st] = best_state
        return best_state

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


def compute_bfs_depth(rows: list[dict[int, int]]) -> int:
    """Compute the BFS eccentricity (maximum shortest-path depth from state 0) of a reachable automaton."""
    dist: dict[int, int] = {0: 0}
    q = deque([0])
    while q:
        u = q.popleft()
        du = dist[u]
        for v in rows[u]:
            if v not in dist:
                dist[v] = du + 1
                q.append(v)
    check(len(dist) == len(rows), "automaton contains unreachable state")
    return max(dist.values())


def verify_direct_lumpability_b(
    r0: int,
    states: list[tuple[int, ...]],
    rows: list[dict[int, int]],
    end_vec: list[int],
    rng: IntPRNG,
    n_samples: int = 24,
) -> None:
    """Directly verify S_4 lumpability on sampled raw carry tuples u and random permutations sigma in S_4."""
    state_to_idx = {st: i for i, st in enumerate(states)}
    s4_perms = list(itertools.permutations(range(4)))
    for _ in range(n_samples):
        idx_u = rng.next_u64() % len(states)
        u = states[idx_u]
        perm = s4_perms[rng.next_u64() % 24]
        pu = (u[perm[0]], u[perm[1]], u[perm[2]], u[perm[3]])
        # Check terminal flag invariance
        end_pu = 1 if (pu[0] ^ pu[1] ^ pu[2] ^ pu[3]) == 0 else 0
        check(end_pu == end_vec[idx_u], f"S_4 terminal lumpability failed r0={r0}")
        # Compute lumped outgoing transition row directly from unreduced carry tuple pu
        c1, c2, c3, c4 = pu
        lumped: dict[int, int] = {}
        for b1 in (0, 1):
            s1 = c1 + r0 * b1
            o1, nc1 = s1 & 1, s1 >> 1
            for b2 in (0, 1):
                s2 = c2 + r0 * b2
                o2, nc2 = s2 & 1, s2 >> 1
                for b3 in (0, 1):
                    s3 = c3 + r0 * b3
                    o3, nc3 = s3 & 1, s3 >> 1
                    b4 = b1 ^ b2 ^ b3
                    s4 = c4 + r0 * b4
                    o4, nc4 = s4 & 1, s4 >> 1
                    if (o1 ^ o2 ^ o3 ^ o4) != 0:
                        continue
                    nst = tuple(sorted((nc1, nc2, nc3, nc4)))
                    j = state_to_idx[nst]
                    lumped[j] = lumped.get(j, 0) + 1
        check(lumped == rows[idx_u], f"S_4 row lumpability failed r0={r0}, u={u}, pu={pu}")


def verify_direct_lumpability_c(
    r0: int,
    states: list[tuple[int, ...]],
    rows: list[dict[int, int]],
    end_vec: list[int],
    perms: list[tuple[int, ...]],
    rm13: set[int],
    perms_by_p01: list[list[list[tuple[int, ...]]]],
    rng: IntPRNG,
    n_samples: int = 24,
) -> None:
    """Directly verify AGL(3,2) lumpability on sampled raw carry tuples u and random g in AGL(3,2)."""
    state_to_idx = {st: i for i, st in enumerate(states)}
    b_list = sorted(rm13)

    def canon_fast(st: tuple[int, ...]) -> tuple[int, ...]:
        m0 = min(st)
        idx0 = [i for i in range(8) if st[i] == m0]
        if len(idx0) == 8:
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
        check(best is not None, "canon_fast failed")
        return best  # type: ignore[return-value]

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

    for _ in range(n_samples):
        idx_u = rng.next_u64() % len(states)
        u = states[idx_u]
        g = perms[rng.next_u64() % len(perms)]
        gu = (u[g[0]], u[g[1]], u[g[2]], u[g[3]], u[g[4]], u[g[5]], u[g[6]], u[g[7]])
        check(end_valid(gu) == end_vec[idx_u], f"AGL(3,2) terminal lumpability failed r0={r0}")
        o0 = [c & 1 for c in gu]
        nc0 = [c >> 1 for c in gu]
        o1 = [(c + r0) & 1 for c in gu]
        nc1 = [(c + r0) >> 1 for c in gu]
        lumped: dict[int, int] = {}
        for bmask in b_list:
            omask = 0
            for i in range(8):
                omask |= (o1[i] if ((bmask >> i) & 1) else o0[i]) << i
            if omask not in rm13:
                continue
            nst = canon_fast(tuple(nc1[i] if ((bmask >> i) & 1) else nc0[i] for i in range(8)))
            j = state_to_idx[nst]
            lumped[j] = lumped.get(j, 0) + 1
        check(lumped == rows[idx_u], f"AGL(3,2) row lumpability failed r0={r0}, u={u}, gu={gu}")


def build_and_verify_neumann_certificate_zero_float(
    rows: list[dict[int, int]],
    end_vec: list[int],
    mu_num: int,
    mu_den: int,
    scale: int = 10 ** 6,
    t_max: int = 8000,
) -> tuple[Fraction, list[int], int]:
    """Construct v = sum_{t=0}^{t*} u_t with u_0 = scale * 1 and u_{t+1} = floor(q * A u_t / p)
    (stopping at first t* <= t_max with u_{t*} = 0) and independently verify in exact integer
    arithmetic that:
      (1) v[i] >= scale * end_vec[i]      for ALL i, AND
      (2) mu_den * (A v)[i] <= mu_num * v[i]   for ALL i.
    """
    n = len(rows)
    vi = [scale] * n
    cur = [scale] * n
    iters = 0
    for step in range(t_max):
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
    check(all(x == 0 for x in cur), f"Neumann iteration did not terminate within {t_max} steps")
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
    print("\n=== [5] Exact Carry-Automaton Transfer Matrices, Certificates & Complete Table 3 (Thms. 4 & 5) ===")
    lump_rng = IntPRNG(2026121705)

    # 5a. Unpaired r0 = 3 contrast check (Cauchy-Schwarz density floor 8^m / 4)
    st_u, r_u, e_u = build_energy_transfer_matrix(3, paired=False)
    s_u = mat_vec_power_series_exact(r_u, e_u, 10)
    for m in range(0, 6):
        check(s_u[m] == exact_energy_bruteforce(3, m, paired=False), f"Unpaired B_3 mismatch m={m}")
    check(4 * s_u[10] >= (8 ** 10), "Unpaired r0=3 Cauchy-Schwarz floor check failed")
    st_mu, r_mu, e_mu = build_m2_transfer_matrix(3, perms, rm13, perms_by_p01, paired=False)
    s_mu = mat_vec_power_series_exact(r_mu, e_mu, 4)
    for m in range(0, 5):
        check(s_mu[m] == exact_m2_num_bruteforce(3, m, paired=False), f"Unpaired C_3 mismatch m={m}")
    print(f"  Unpaired r0=3 contrast: |B_u|={len(st_u)}, |C_u|={len(st_mu)}, BF m=0..5/4 exact & 4*E_+(10) >= 8^10 PASS")

    # 5b. Multiplier differential-uniformity lower bound check (Sec. 4 Property 2: s(r0, 1) >= 2^{m - c + 1} for m >= c)
    for r0 in (3, 5, 7, 11, 13):
        c_bits = r0.bit_length()
        for m in range(c_bits, c_bits + 3):
            sols = sum(1 for k in range(1 << m) if ((r0 * (k ^ 1)) ^ (r0 * k)) == r0)
            check(sols >= (1 << (m - c_bits + 1)), f"DU lower bound failed r0={r0}, m={m}")
    print("  Multiplier DU lower bound s(r0, 1) >= 2^{m-c+1} verified for r0 in {3,5,7,11,13}, m in [c, c+2]: PASS")

    # Precompute direct subset-state (E_+, N_8) for m = 0..9 across all five multipliers so BOTH B_{r0} and C_{r0}
    # are end-to-end verified strictly past their maximum BFS depth (8 for r0=11, 13).
    m_bf_max = 9
    direct_paired: dict[int, list[tuple[int, int]]] = {}
    for r0 in (3, 5, 7, 11, 13):
        res_r0: list[tuple[int, int]] = []
        for m in range(0, m_bf_max + 1):
            vals = [((r0 * k) << m) | k for k in range(1 << m)]
            ep_m, n8_m, _ = exact_subset_energy_and_n8(vals)
            res_r0.append((ep_m, n8_m))
        direct_paired[r0] = res_r0

    # 5c. Paired S_4-reduced additive-energy transfer matrices B_{r0} + exact v_0, full-vector SHA-256 & Table 3 checks
    print("  [Paired S_4-reduced additive-energy transfer matrices B_{r0}]:")
    b_specs = (
        # (r0, states, bfs_depth, p, q, exp_scaled_1e5, exact_v0, tab3_K_100, full_v_sha256)
        (3, 11, 4, 57, 10, 8150, 420914616, 42091, "93eefc78fe54397815b4fd968aea66aa0150ba1ca7bea461dc7cf825a377d0d1"),
        (5, 42, 6, 11, 2, 9009, 244629167, 24463, "e641a1e378879cbb5e2f0c617c549ad26f5c7ea0afda09a16b8b2f87ee9f30a6"),
        (7, 104, 6, 107, 20, 9674, 328451772, 32845, "bfd217274ce5ed0770b0127e01a90a89885edbae8dee17d5123836ab47fadcc3"),
        (11, 361, 8, 26, 5, 10358, 284827154, 28483, "ac80e733eb2386699d4316c958fe38e88ea101d0cc2501a3700770fbdf7fd7e8"),
        (13, 592, 8, 103, 20, 10590, 642350073, 64235, "dd28788025847453188d7b4638666ca41edf0e59f6c090c4b988d6d4bed83e69"),
    )
    for r0, exp_states, exp_depth, p, q, exp_scaled, exp_v0, tab3_k_100, exp_v_sha in b_specs:
        stB, rB, eB = build_energy_transfer_matrix(r0, paired=True)
        check(len(stB) == exp_states, f"|B_{r0}|={len(stB)} != {exp_states}")
        depthB = compute_bfs_depth(rB)
        check(depthB == exp_depth and m_bf_max > depthB, f"B_{r0} BFS depth={depthB} != {exp_depth}")
        verify_direct_lumpability_b(r0, stB, rB, eB, lump_rng)
        seriesB = mat_vec_power_series_exact(rB, eB, 15)
        for m in range(0, m_bf_max + 1):
            check(seriesB[m] == direct_paired[r0][m][0], f"B_{r0} direct subset mismatch m={m}")
        K_const, vi, iters = build_and_verify_neumann_certificate_zero_float(rB, eB, p, q)
        check(vi[0] == exp_v0, f"B_{r0} v_0={vi[0]} != {exp_v0}")
        v_sha = hashlib.sha256(",".join(str(x) for x in vi).encode("ascii")).hexdigest()
        check(v_sha == exp_v_sha, f"B_{r0} full-vector SHA-256 mismatch: {v_sha} != {exp_v_sha}")
        check_rounded_2dec_fraction(K_const, tab3_k_100)
        mu = Fraction(p, q)
        for m in range(0, 16):
            check(Fraction(seriesB[m]) <= K_const * (mu ** m), f"B_{r0} cert bound failed at m={m}")
        check(check_log2_ratio_lt(p, q, 300000 - 6 * exp_scaled, 100000), f"B_{r0} xi exponent LB failed")
        check(check_log2_ratio_gt(p, q, 300000 - 6 * (exp_scaled + 1), 100000), f"B_{r0} xi exponent UB failed")
        print(
            f"    B_{r0:2d}: states={len(stB):3d} (depth={depthB}), direct m=0..{m_bf_max} + S_4 lumpability EXACT, "
            f"mu={p}/{q}, v_0={vi[0]} (sha256={v_sha[:12]}.., K~{tab3_k_100 // 100}.{tab3_k_100 % 100:02d}, t*={iters:4d}), "
            f"xi = Omega(2^(0.{exp_scaled:05d} n)) PASS"
        )

    # 5d. Paired AGL(3,2)-reduced Gowers-U^3 transfer matrices C_{r0} + exact v_0, full-vector SHA-256, C-extent & Table 3
    print("  [Paired AGL(3,2)-reduced Gowers-U^3 transfer matrices C_{r0} & Zero-Gap All-n Sweeps]:")
    c_specs = (
        # (r0, states, bfs_depth, p, q, m2_scaled_1e5, c_xi_scaled_1e5, exact_v0, tab3_K_100, full_v_sha256, b_block, m_ex, m0_cert, b1_m_ex, b1_m0_cert)
        (3, 12, 4, 79, 10, 50907, 12726, 435171222, 43517, "f3affd48f89a18d63cf60b3b18983b1cc582f785531b5db3f3b3ead5d531efbd", None, None, None, None, None),
        (5, 55, 6, 36, 5, 57600, 14400, 1532832910, 153283, "8db5f27173779c97b25b0fe2a7805da6e7ffe7024f23bccc1e48b8843f482c8b", None, None, None, None, None),
        (7, 145, 6, 137, 20, 61194, 15298, 595777796, 59578, "be3763b4054c36a413534a725566aed8c22da82f001437e192046746ff672fb7", 1, 29, 204, None, None),
        (11, 595, 8, 127, 20, 66662, 16665, 1063285555, 106329, "d5dfa55f3f41847030afc5f406e6792340f9995045c665adc514821df4e1f856", 2, 94, 1123, 14, 76),
        (13, 1128, 8, 63, 10, 67232, 16808, 1553809249, 155381, "fa9fd0ffb7bfc773de0fef5530bb23dc25d0e5c7ada49eb5cca0e16541758e3f", 2, 75, 583, 15, 75),
    )
    for (
        r0, exp_states, exp_depth, p, q, m2_scaled, c_xi_scaled, exp_v0, tab3_k_100, exp_v_sha,
        b_block, exp_m_ex, exp_m0_cert, exp_b1_ex, exp_b1_cert,
    ) in c_specs:
        # Full 1,344-permutation AGL(3,2) canonicalization check enabled for ALL five multipliers (1,935 states total).
        stC, rC, eC = build_m2_transfer_matrix(
            r0, perms, rm13, perms_by_p01, paired=True, cross_check_full_1344=True
        )
        check(len(stC) == exp_states, f"|C_{r0}|={len(stC)} != {exp_states}")
        depthC = compute_bfs_depth(rC)
        check(depthC == exp_depth and m_bf_max > depthC, f"C_{r0} BFS depth={depthC} != {exp_depth}")
        verify_direct_lumpability_c(r0, stC, rC, eC, perms, rm13, perms_by_p01, lump_rng)
        series_bf = mat_vec_power_series_exact(rC, eC, m_bf_max)
        for m in range(0, m_bf_max + 1):
            check(series_bf[m] == direct_paired[r0][m][1], f"C_{r0} direct subset mismatch m={m}")
        # Explicit m=1 affine-line stabilizer regression check (T_{r0,1} = {0, 2*r0+1} has N8=16, M_2=0):
        check(series_bf[1] == 16, f"C_{r0} m=1 affine-line stabilizer check failed: N8={series_bf[1]} != 16")
        K_const, vi, iters = build_and_verify_neumann_certificate_zero_float(rC, eC, p, q)
        check(vi[0] == exp_v0, f"C_{r0} v_0={vi[0]} != {exp_v0}")
        v_sha = hashlib.sha256(",".join(str(x) for x in vi).encode("ascii")).hexdigest()
        check(v_sha == exp_v_sha, f"C_{r0} full-vector SHA-256 mismatch: {v_sha} != {exp_v_sha}")
        check_rounded_2dec_fraction(K_const, tab3_k_100)
        mu = Fraction(p, q)
        check(check_log2_ratio_lt(p, q, 400000 - 2 * m2_scaled, 100000), f"C_{r0} d_C asymptotic density LB failed")
        check(check_log2_ratio_gt(p, q, 400000 - 2 * (m2_scaled + 1), 100000), f"C_{r0} d_C asymptotic density UB failed")
        # Certify stronger fourth-moment C-based extent exponent beta_{r0} = (4 - log2(p/q))/8 (Prop. 3(2)):
        check(check_log2_ratio_lt(p, q, 400000 - 8 * c_xi_scaled, 100000), f"C_{r0} C-extent LB failed")
        check(check_log2_ratio_gt(p, q, 400000 - 8 * (c_xi_scaled + 1), 100000), f"C_{r0} C-extent UB failed")

        c_bits = r0.bit_length()
        if b_block is None:
            print(
                f"    C_{r0:2d}: states={len(stC):4d} (depth={depthC}), direct m=0..{m_bf_max} + AGL(3,2) 1344 & lumpability EXACT "
                f"(m=1 N8=16), mu={p}/{q}, v_0={vi[0]} (sha256={v_sha[:12]}.., K~{tab3_k_100 // 100}.{tab3_k_100 % 100:02d}, t*={iters:4d}), "
                f"liminf M_2/n >= 0.{m2_scaled:05d}, C-xi = Omega(2^(0.{c_xi_scaled:05d} n)) PASS"
            )
            continue

        thresh = Fraction(64, 9) if b_block == 1 else Fraction(32, 5)
        check(mu < thresh, f"C_{r0} mu={mu} not < thresh={thresh}")
        base = (1 << b_block) + 1
        m0_cert = 1
        while True:
            lhs_f = ((K_const * (mu ** m0_cert)) ** b_block) * (base ** (2 * m0_cert + c_bits))
            rhs_i = 1 << ((4 * b_block + 2) * m0_cert + c_bits)
            if lhs_f < rhs_i:
                break
            m0_cert += 1
        check(m0_cert == exp_m0_cert, f"C_{r0} m0_cert={m0_cert} != {exp_m0_cert}")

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

        b1_note = ""
        if b_block == 2:
            m0_b1 = 1
            while not (K_const * (mu ** m0_b1) * (3 ** (2 * m0_b1 + c_bits)) < (1 << (6 * m0_b1 + c_bits))):
                m0_b1 += 1
            check(m0_b1 == exp_b1_cert, f"C_{r0} b=1 m0_cert={m0_b1} != {exp_b1_cert}")
            b1_ms = [m for m in range(1, m0_b1 + 1) if series[m] * (3 ** (2 * m + c_bits)) < (1 << (6 * m + c_bits))]
            check(bool(b1_ms), f"C_{r0} has no b=1 crossing")
            check(b1_ms[0] == exp_b1_ex and b1_ms == list(range(exp_b1_ex, m0_b1 + 1)), f"GAP in b=1 sweep for r0={r0}")
            b1_note = f" [also zero-gap b=1: m>={exp_b1_ex} (n>={2*exp_b1_ex+c_bits}; cert >={m0_b1})]"

        print(
            f"    C_{r0:2d}: states={len(stC):4d} (depth={depthC}), direct m=0..{m_bf_max} + AGL(3,2) 1344 & lumpability EXACT, "
            f"mu={p}/{q} < {thresh}, v_0={vi[0]} (sha256={v_sha[:12]}.., K~{tab3_k_100 // 100}.{tab3_k_100 % 100:02d}, t*={iters:4d}), "
            f"C-xi = Omega(2^(0.{c_xi_scaled:05d} n)), "
            f"ZERO-GAP b<={b_block} for ALL m>={m_ex} (n=2m+{c_bits}>={2*m_ex+c_bits}; sweep {m_ex}..{m0_cert}, "
            f"cert >={m0_cert}){b1_note} PASS"
        )

    # 5e. Exact injective output/input register-cut Schmidt decomposition SR = 2^m on |Gamma_{r0, m}>
    for r0 in (3, 5, 7, 11, 13):
        c_bits = r0.bit_length()
        for m in range(1, 9):
            hi_vals = [r0 * k for k in range(1 << m)]
            check(len(set(hi_vals)) == (1 << m), f"injectivity failed r0={r0}, m={m}")
            check(max(hi_vals) < (1 << (m + c_bits)), f"bit-width overflow r0={r0}, m={m}")
    print("  Exact injective (m+c)|m output/input register-cut Schmidt pairs SR = 2^m (r0 in {3,5,7,11,13}, m=1..8): PASS")

    # 5f. Exact 8-qubit open-boundary MPS witness (r0=3, m=3, n=8; Sec. 4 Property 1):
    # Bit indices: k0=0, k1=1, k2=2, y0=3, y1=4, y2=5, y3=6, y4=7; support T_{3,3} = {0,25,50,75,100,125,150,175}.
    T_3_3 = [((3 * k) << 3) | k for k in range(8)]
    check(T_3_3 == [0, 25, 50, 75, 100, 125, 150, 175], "T_{3,3} support mismatch")
    _, _, du_3_3 = exact_subset_energy_and_n8(T_3_3)
    check(du_3_3 == 4, f"expected DU(T_{{3,3}})=4, got {du_3_3}")
    # Interleaved ordering (y0, k0, y1, k1, y2, k2, y3, y4) = (3, 0, 4, 1, 5, 2, 6, 7):
    interleaved = (3, 0, 4, 1, 5, 2, 6, 7)
    interleaved_ranks = [exact_schmidt_rank_subset(T_3_3, 8, interleaved[:cut]) for cut in range(1, 8)]
    check(interleaved_ranks == [2, 2, 3, 3, 4, 3, 2], f"interleaved ranks mismatch: {interleaved_ranks}")
    # Exhaustive rank distribution over all C(8, 3) = 56 three-qubit subsets:
    rank_hist: dict[int, int] = {}
    le3_subsets: list[tuple[int, ...]] = []
    for sub in itertools.combinations(range(8), 3):
        rk = exact_schmidt_rank_subset(T_3_3, 8, sub)
        rank_hist[rk] = rank_hist.get(rk, 0) + 1
        if rk <= 3:
            le3_subsets.append(sub)
    check(rank_hist == {3: 1, 4: 10, 5: 4, 6: 21, 7: 11, 8: 9}, f"56-subset rank hist mismatch: {rank_hist}")
    check(le3_subsets == [(0, 3, 4)], f"expected unique rank<=3 subset {{k0,y0,y1}}=(0,3,4), got {le3_subsets}")
    print(
        "  Exact 8q open-boundary MPS witness |Gamma_{3,3}>: interleaved (y0,k0,...,y4) ranks=[2,2,3,3,4,3,2]; "
        "unique rank<=3 3-qubit subset={k0,y0,y1} => min open-boundary single-qubit bond dim = 4 > r_0=3 PASS"
    )


def main() -> None:
    t0_ns = time.perf_counter_ns()
    check_0_static_ast_safeguard()
    perms, rm13, perms_by_p01 = build_agl32_and_rm13()
    check_1_pauli_gowers_and_ccz_clifford(rm13)
    check_2_apn_optimality_and_table1()
    check_3_stabilizer_fidelity_dichotomy()
    check_4_clifford_block_and_factor_ceilings()
    check_5_carry_automata_and_all_n_certificates(perms, rm13, perms_by_p01)
    dt_ms = (time.perf_counter_ns() - t0_ns) // 1_000_000
    print(f"\nALL EXACT VERIFICATION CHECKS PASSED ({dt_ms} ms).")


if __name__ == "__main__":
    main()
