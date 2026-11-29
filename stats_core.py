"""Statistical helpers for the running example. Python standard library only.

- Exact (Clopper-Pearson) one-sided bounds for a single error rate.
- Wilson score interval.
- Newcombe's hybrid score interval for a difference of paired proportions (Newcombe 1998, method 10).
- Newcombe's hybrid score interval for a difference of two independent proportions.
- Wald interval for two independent proportions (document-type gap).
- Nam/Connor sample size for paired non-inferiority.
- Exact power of the ceiling reading, and the zero-error and half-the-ceiling sample sizes of Table D3.
"""
from math import comb, sqrt, log, ceil
from statistics import NormalDist

Z = NormalDist().inv_cdf


def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p)."""
    if k < 0:
        return 0.0
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def upper(k, n, conf):
    """One-sided exact upper bound: the p at which P(X <= k | n, p) = 1 - conf."""
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > 1 - conf:
            lo = mid
        else:
            hi = mid
    return hi


def lower(k, n, conf):
    """One-sided exact lower bound: the p at which P(X >= k | n, p) = 1 - conf."""
    if k == 0:
        return 0.0
    lo, hi = 0.0, k / n
    for _ in range(80):
        mid = (lo + hi) / 2
        if 1 - binom_cdf(k - 1, n, mid) < 1 - conf:
            lo = mid
        else:
            hi = mid
    return lo


def verdict(lo, hi, tol):
    """Reading rule (Section 4): pass if the upper bound is below the tolerance, fail if the lower bound is above it."""
    if hi < tol:
        return 'pass'
    return 'fail' if lo > tol else 'inconclusive'


def equivalence(lo, hi, tol):
    """Equivalence reading: pass if the whole interval lies within +-tol."""
    if -tol < lo and hi < tol:
        return 'pass'
    return 'fail' if lo > tol or hi < -tol else 'inconclusive'


def wilson(k, n, z):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def paired_newcombe(n11, n10, n01, n00, conf):
    """Difference p1 - p2 of paired proportions, p1 = (n11+n10)/n (LLM), p2 = (n11+n01)/n (comparator).
    Each bound is one-sided at `conf` (Newcombe 1998, method 10, with the phi correlation of the 2x2 table)."""
    n = n11 + n10 + n01 + n00
    z = Z(conf)
    p1, p2 = (n11 + n10) / n, (n11 + n01) / n
    l1, u1 = wilson(n11 + n10, n, z)
    l2, u2 = wilson(n11 + n01, n, z)
    den = (n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00)
    phi = (n11 * n00 - n10 * n01) / sqrt(den) if den > 0 else 0.0
    d = p1 - p2
    lo = d - sqrt(max(0.0, (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    hi = d + sqrt(max(0.0, (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return d, lo, hi


def unpaired_newcombe(k1, n1, k2, n2, z):
    """Difference k1/n1 - k2/n2 of two independent proportions, hybrid score interval (Newcombe 1998)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, z)
    l2, u2 = wilson(k2, n2, z)
    d = p1 - p2
    return d, d - sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def wald_two(k1, n1, k2, n2, z):
    p1, p2 = k1 / n1, k2 / n2
    d = p1 - p2
    se = sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return d, d - z * se, d + z * se


def paired_change(n, up, down):
    """Paired change in a rate on the same n files: (up - down) / n, with its variance."""
    d = (up - down) / n
    var = ((up + down) / n - d * d) / n
    return d, var


def nam_paired_n(margin, discordance, alpha=0.05, power=0.80):
    """Nam/Connor sample size for paired non-inferiority with true difference 0."""
    return ceil((Z(1 - alpha) + Z(power)) ** 2 * discordance / margin ** 2)


def n_zero(tol, conf):
    """Smallest n with zero errors whose exact upper bound is below tol."""
    return ceil(log(1 - conf) / log(1 - tol))


def n_half(tol, conf):
    """Smallest n (on a grid where n * tol / 2 is a whole number) with errors at half the ceiling and bound < tol."""
    step = int(round(2 / tol))
    n = step
    while True:
        k = round(n * tol / 2)
        if upper(k, n, conf) < tol:
            return n
        n += step


def kmax(n, conf, tol):
    """Largest error count whose exact upper bound is still below tol (-1 if none)."""
    k = -1
    while upper(k + 1, n, conf) < tol:
        k += 1
    return k


def exact_power(n, p, conf, tol):
    """Probability that the exact upper bound falls below tol when the true rate is p."""
    return binom_cdf(kmax(n, conf, tol), n, p)


def n_for_power(p, conf, tol, power=0.80, step=10, start=100):
    n = start
    while exact_power(n, p, conf, tol) < power:
        n += step
    return n
