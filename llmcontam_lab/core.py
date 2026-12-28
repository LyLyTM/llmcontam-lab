"""Exact toy model of partial identification of LLM-contaminated profiles.

Observed topic profile o = (1-a) h + a g, where h is the human profile,
g the generator (LLM) profile and a the contamination share.  All numbers
are fractions.Fraction; no floats anywhere in this module.
"""
from fractions import Fraction
from itertools import combinations
from math import factorial

F = Fraction


def check_dist(p):
    p = tuple(F(x) for x in p)
    assert p and all(x >= 0 for x in p), "negative mass"
    assert sum(p) == 1, "must sum to 1"
    return p


def mix(h, g, a):
    h, g, a = check_dist(h), check_dist(g), F(a)
    assert len(h) == len(g) and 0 <= a <= 1
    return tuple((1 - a) * hi + a * gi for hi, gi in zip(h, g))


def a_max(o, g):
    """Largest contamination share compatible with observed o and generator g.

    Feasibility needs o_i - a g_i >= 0 for every topic i, i.e.
    a <= min_{g_i>0} o_i / g_i (capped at 1).
    """
    o, g = check_dist(o), check_dist(g)
    ratios = [oi / gi for oi, gi in zip(o, g) if gi > 0]
    return min([F(1)] + ratios)


def reconstruct(o, g, a):
    """Human profile implied by share a; unique for each feasible a < 1."""
    o, g, a = check_dist(o), check_dist(g), F(a)
    assert 0 <= a < 1 and a <= a_max(o, g), "infeasible share"
    return tuple((oi - a * gi) / (1 - a) for oi, gi in zip(o, g))


def tv(p, q):
    return sum(abs(x - y) for x, y in zip(p, q)) / 2


def overstatement(h, g, a):
    """a_max(o,g) - a in closed form: (1-a) * min_{g_i>0} h_i/g_i."""
    h, g, a = check_dist(h), check_dist(g), F(a)
    return (1 - a) * min(hi / gi for hi, gi in zip(h, g) if gi > 0)


def simplex_grid(k, denom):
    """All distributions on k topics with denominator `denom`."""
    for counts in compositions(denom, k):
        yield tuple(F(c, denom) for c in counts)


def compositions(n, k):
    """All count vectors of n items into k bins."""
    if k == 1:
        yield (n,)
        return
    for first in range(n + 1):
        for rest in compositions(n - first, k - 1):
            yield (first,) + rest


def multinomial_prob(counts, p):
    n = sum(counts)
    prob = F(factorial(n))
    for c, pi in zip(counts, p):
        prob /= factorial(c)
        prob *= F(pi) ** c
    return prob


def merge_topics(p, groups):
    """Coarsen a profile by merging topics; groups partition range(len(p))."""
    p = check_dist(p)
    flat = sorted(i for grp in groups for i in grp)
    assert flat == list(range(len(p)))
    return tuple(sum(p[i] for i in grp) for grp in groups)


def a_lower_bound_cap(o, g, cap):
    """Lower bound on a if every human topic share is at most `cap`.

    h_i = (o_i - a g_i)/(1-a) <= cap  =>  a (cap - g_i) <= cap - o_i.
    Topics with g_i > cap give a >= (o_i - cap)/(g_i - cap).
    """
    o, g, cap = check_dist(o), check_dist(g), F(cap)
    bounds = [F(0)]
    for oi, gi in zip(o, g):
        if gi > cap:
            bounds.append((oi - cap) / (gi - cap))
    return max(bounds)


def shared_a_max(observed_list, g):
    """Upper bound when several communities share g AND the same share a."""
    return min(a_max(o, g) for o in observed_list)
