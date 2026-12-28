"""Census tables for llmcontam-lab. Run: python3 benchmarks/bench.py"""
import sys
from fractions import Fraction as F
from itertools import product

sys.path.insert(0, ".")
from llmcontam_lab.core import (a_lower_bound_cap, a_max, compositions,
                                merge_topics, mix, multinomial_prob,
                                overstatement, reconstruct, shared_a_max,
                                simplex_grid, tv)


def pct(x):
    return f"{float(x) * 100:.1f}%"


print("== 1. Non-identification: same observed, many (a, h) ==")
g = (F(1, 2), F(1, 3), F(1, 6))
h = (F(1, 2), F(1, 2), F(0))
a = F(1, 4)
o = mix(h, g, a)
print("g", g, "h", h, "a", a, "o", o, "a_max", a_max(o, g))
for a2 in [F(0), F(1, 8), F(1, 4)]:
    print("  a'=", a2, "h'=", reconstruct(o, g, a2))

print("\n== 2. Census K=3 grid denom 4: overstatement of upper end ==")
profiles = list(simplex_grid(3, 4))
print("profiles", len(profiles))
for a in [F(1, 10), F(1, 4), F(1, 2)]:
    exact = tot = 0
    over_sum = F(0)
    for hh, gg in product(profiles, profiles):
        if any(gi == 0 for gi in gg):
            continue
        oo = mix(hh, gg, a)
        am = a_max(oo, gg)
        assert am - a == overstatement(hh, gg, a)
        tot += 1
        exact += am == a
        over_sum += am - a
    print(f"a={a}: pairs={tot} exact(anchor)={exact} ({pct(F(exact, tot))}) "
          f"mean overstatement={over_sum / tot} ({float(over_sum / tot):.4f})")

print("\n== 3. More topics / sparser human profile -> tighter ==")
# g uniform, h puts mass 1/2 on topic0 and spreads rest; a=1/4
for k in [2, 3, 4, 6, 10]:
    gg = tuple(F(1, k) for _ in range(k))
    hh = (F(1, 2),) + tuple(F(1, 2 * (k - 1)) for _ in range(k - 1))
    oo = mix(hh, gg, F(1, 4))
    print(f"K={k}: a_max={a_max(oo, gg)} over={a_max(oo, gg) - F(1, 4)}")
# h with an anchor zero topic: exact at any K
for k in [3, 5]:
    gg = tuple(F(1, k) for _ in range(k))
    hh = tuple(F(1, k - 1) for _ in range(k - 1)) + (F(0),)
    oo = mix(hh, gg, F(1, 4))
    print(f"K={k} anchor: a_max={a_max(oo, gg)}")

print("\n== 4. Upper-end reconstruction vs naive (a=0) vs oracle ==")
for a in [F(1, 10), F(1, 4), F(1, 2)]:
    n = win = lose = tie = 0
    err_up = err_naive = F(0)
    for hh, gg in product(profiles, profiles):
        if any(gi == 0 for gi in gg):
            continue
        oo = mix(hh, gg, a)
        am = a_max(oo, gg)
        if am >= 1:
            continue
        e_up = tv(reconstruct(oo, gg, am), hh)
        e_nv = tv(oo, hh)
        n += 1
        err_up += e_up
        err_naive += e_nv
        win += e_up < e_nv
        lose += e_up > e_nv
        tie += e_up == e_nv
    print(f"a={a}: n={n} mean TV upper={float(err_up / n):.4f} "
          f"naive={float(err_naive / n):.4f} win/lose/tie={win}/{lose}/{tie}")

print("\n== 4b. Finer grid denom 6, a=1/4 ==")
profiles6 = list(simplex_grid(3, 6))
n = win = lose = tie = exact = 0
err_up = err_naive = F(0)
for hh, gg in product(profiles6, profiles6):
    if any(gi == 0 for gi in gg):
        continue
    oo = mix(hh, gg, F(1, 4))
    am = a_max(oo, gg)
    if am >= 1:
        continue
    e_up = tv(reconstruct(oo, gg, am), hh)
    e_nv = tv(oo, hh)
    n += 1
    exact += am == F(1, 4)
    err_up += e_up
    err_naive += e_nv
    win += e_up < e_nv
    lose += e_up > e_nv
    tie += e_up == e_nv
print(f"n={n} exact={exact} mean TV upper={float(err_up / n):.4f} "
      f"naive={float(err_naive / n):.4f} win/lose/tie={win}/{lose}/{tie}")

print("\n== 5. h close to g: upper end explodes ==")
g = (F(2, 5), F(2, 5), F(1, 5))
for hh in [(F(2, 5), F(2, 5), F(1, 5)), (F(1, 2), F(3, 10), F(1, 5)),
           (F(3, 5), F(3, 10), F(1, 10)), (F(3, 5), F(2, 5), F(0))]:
    oo = mix(hh, g, F(1, 5))
    print("h", hh, "TV(h,g)", tv(hh, g), "a_max", a_max(oo, g))

print("\n== 6. Wrong generator sample (mismatch) ==")
h = (F(1, 2), F(1, 2), F(0))
g_true = (F(1, 2), F(1, 3), F(1, 6))
o = mix(h, g_true, F(1, 4))
for g_hat in [(F(1, 3), F(1, 3), F(1, 3)), (F(3, 5), F(1, 5), F(1, 5)),
              (F(1, 6), F(1, 3), F(1, 2))]:
    am = a_max(o, g_hat)
    rec = reconstruct(o, g_hat, am) if am < 1 else None
    print("g_hat", g_hat, "TV to g", tv(g_hat, g_true), "a_max_hat", am,
          "covers a=1/4:", am >= F(1, 4), "TV rec", tv(rec, h) if rec else None)

print("\n== 7. Finite generator sample: exact coverage of [0, a_max_hat] ==")
h = (F(1, 2), F(1, 2), F(0))
g = (F(1, 2), F(1, 3), F(1, 6))
a = F(1, 4)
o = mix(h, g, a)
for n in [6, 12, 30, 60]:
    miss = F(0)
    over = F(0)
    mass = F(0)
    for counts in compositions(n, 3):
        if 0 in counts:
            continue
        g_hat = tuple(F(c, n) for c in counts)
        p = multinomial_prob(counts, g)
        mass += p
        am = a_max(o, g_hat)
        if am < a:
            miss += p
        over += p * (am - a)
    print(f"n={n}: P(full support)={pct(mass)} "
          f"P(a_max_hat < a | full)={pct(miss / mass)} "
          f"E[a_max_hat-a | full]={float(over / mass):.4f}")

print("\n== 8. Finite observed counts (g known exactly) ==")
for n in [20, 40, 100]:
    miss = F(0)
    over = F(0)
    for counts in compositions(n, 3):
        o_hat = tuple(F(c, n) for c in counts)
        p = multinomial_prob(counts, o)
        am = a_max(o_hat, g)
        if am < a:
            miss += p
        over += p * (am - a)
    print(f"n={n}: P(a_max_hat < a)={pct(miss)} "
          f"E[a_max_hat-a]={float(over):.4f} (exact Fraction in code)")

print("\n== 9. Merging topics can only weaken identification ==")
worse = same = tot = 0
gap = F(0)
for hh, gg in product(profiles, profiles):
    if any(gi == 0 for gi in gg):
        continue
    oo = mix(hh, gg, F(1, 4))
    full = a_max(oo, gg)
    merged = a_max(merge_topics(oo, [(0, 1), (2,)]),
                   merge_topics(gg, [(0, 1), (2,)]))
    assert merged >= full
    tot += 1
    worse += merged > full
    same += merged == full
    gap += merged - full
print(f"pairs={tot} merged strictly weaker={worse} same={same} "
      f"mean gap={gap / tot} ({float(gap / tot):.4f})")

print("\n== 10. Shared share across communities tightens ==")
g = (F(1, 2), F(1, 3), F(1, 6))
hs = [(F(1, 2), F(1, 2), F(0)), (F(1, 3), F(1, 3), F(1, 3)),
      (F(3, 5), F(1, 5), F(1, 5))]
obs = [mix(hh, g, F(1, 4)) for hh in hs]
print("individual a_max", [a_max(oo, g) for oo in obs],
      "shared", shared_a_max(obs, g))

print("\n== 11. Lower bound from a cap on human topic share ==")
h = (F(2, 5), F(2, 5), F(1, 5))
g = (F(4, 5), F(1, 10), F(1, 10))
o = mix(h, g, F(1, 2))
print("o", o, "a_max", a_max(o, g))
for cap in [F(1), F(3, 5), F(1, 2), F(2, 5)]:
    print(" cap", cap, "a_lower", a_lower_bound_cap(o, g, cap))

print("\n== 12. No generator sample: nothing identified ==")
o = (F(1, 2), F(1, 3), F(1, 6))
for a in [F(0), F(1, 2), F(9, 10)]:
    print(" a=", a, "with g=o, h=o reproduces o:", mix(o, o, a) == o)
