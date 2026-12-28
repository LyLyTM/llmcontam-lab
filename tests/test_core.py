import sys
import unittest
from fractions import Fraction as F
from itertools import product

sys.path.insert(0, ".")
from llmcontam_lab.core import (a_lower_bound_cap, a_max, compositions,
                                merge_topics, mix, multinomial_prob,
                                overstatement, reconstruct, shared_a_max,
                                simplex_grid, tv)

G = (F(1, 2), F(1, 3), F(1, 6))
H = (F(1, 2), F(1, 2), F(0))


class TestPartialIdentification(unittest.TestCase):
    def test_mix_and_anchor_exact(self):
        o = mix(H, G, F(1, 4))
        self.assertEqual(o, (F(1, 2), F(11, 24), F(1, 24)))
        self.assertEqual(a_max(o, G), F(1, 4))  # anchor topic 2: h_2 = 0
        self.assertEqual(reconstruct(o, G, F(1, 4)), H)

    def test_non_identification_interval(self):
        o = mix(H, G, F(1, 4))
        for a in [F(0), F(1, 8), F(1, 4)]:
            h2 = reconstruct(o, G, a)
            self.assertEqual(mix(h2, G, a), o)
        with self.assertRaises(AssertionError):
            reconstruct(o, G, F(1, 3))

    def test_overstatement_formula_census(self):
        profiles = list(simplex_grid(3, 4))
        self.assertEqual(len(profiles), 15)
        for a in [F(1, 10), F(1, 4), F(1, 2)]:
            exact = tot = 0
            for h, g in product(profiles, profiles):
                if any(gi == 0 for gi in g):
                    continue
                tot += 1
                am = a_max(mix(h, g, a), g)
                self.assertEqual(am - a, overstatement(h, g, a))
                self.assertGreaterEqual(am, a)
                exact += am == a
            self.assertEqual((tot, exact), (45, 36))

    def test_mean_overstatement(self):
        profiles = list(simplex_grid(3, 4))
        for a, expected in [(F(1, 10), F(3, 25)), (F(1, 4), F(1, 10)),
                            (F(1, 2), F(1, 15))]:
            overs = [a_max(mix(h, g, a), g) - a
                     for h, g in product(profiles, profiles)
                     if all(gi > 0 for gi in g)]
            self.assertEqual(sum(overs) / len(overs), expected)

    def test_upper_beats_naive_iff_anchor_census(self):
        profiles = list(simplex_grid(3, 6))
        win = lose = exact = n = 0
        for h, g in product(profiles, profiles):
            if any(gi == 0 for gi in g):
                continue
            o = mix(h, g, F(1, 4))
            am = a_max(o, g)
            if am >= 1:
                continue
            n += 1
            exact += am == F(1, 4)
            e_up, e_nv = tv(reconstruct(o, g, am), h), tv(o, h)
            win += e_up < e_nv
            lose += e_up > e_nv
            self.assertEqual(e_up < e_nv, am == F(1, 4))
        self.assertEqual((n, exact, win, lose), (270, 180, 180, 90))

    def test_h_equals_g_unidentified(self):
        g = (F(2, 5), F(2, 5), F(1, 5))
        self.assertEqual(a_max(mix(g, g, F(1, 5)), g), F(1))
        h = (F(1, 2), F(3, 10), F(1, 5))
        self.assertEqual(a_max(mix(h, g, F(1, 5)), g), F(4, 5))

    def test_no_generator_sample(self):
        o = (F(1, 2), F(1, 3), F(1, 6))
        for a in [F(0), F(1, 2), F(9, 10)]:
            self.assertEqual(mix(o, o, a), o)

    def test_mismatch_breaks_coverage_but_not_profile(self):
        o = mix(H, G, F(1, 4))
        for g_hat, am_expected in [((F(1, 3),) * 3, F(1, 8)),
                                   ((F(3, 5), F(1, 5), F(1, 5)), F(5, 24)),
                                   ((F(1, 6), F(1, 3), F(1, 2)), F(1, 12))]:
            am = a_max(o, g_hat)
            self.assertEqual(am, am_expected)
            self.assertLess(am, F(1, 4))
            self.assertLess(tv(reconstruct(o, g_hat, am), H), F(1, 20))

    def test_finite_generator_sample_coverage(self):
        o = mix(H, G, F(1, 4))
        n = 12
        miss = mass = F(0)
        for counts in compositions(n, 3):
            if 0 in counts:
                continue
            p = multinomial_prob(counts, G)
            mass += p
            if a_max(o, tuple(F(c, n) for c in counts)) < F(1, 4):
                miss += p
        self.assertTrue(F(1, 3) < miss / mass < F(2, 5))

    def test_finite_observed_counts_coverage(self):
        o = mix(H, G, F(1, 4))
        miss = F(0)
        for counts in compositions(40, 3):
            p = multinomial_prob(counts, o)
            if a_max(tuple(F(c, 40) for c in counts), G) < F(1, 4):
                miss += p
        self.assertTrue(F(2, 5) < miss < F(3, 5))

    def test_merging_topics_weakens(self):
        profiles = list(simplex_grid(3, 4))
        worse = tot = 0
        gap = F(0)
        for h, g in product(profiles, profiles):
            if any(gi == 0 for gi in g):
                continue
            o = mix(h, g, F(1, 4))
            full = a_max(o, g)
            merged = a_max(merge_topics(o, [(0, 1), (2,)]),
                           merge_topics(g, [(0, 1), (2,)]))
            self.assertGreaterEqual(merged, full)
            tot += 1
            worse += merged > full
            gap += merged - full
        self.assertEqual((tot, worse), (45, 22))
        self.assertEqual(gap / tot, F(2, 9))

    def test_shared_share_tightens(self):
        hs = [H, (F(1, 3),) * 3, (F(3, 5), F(1, 5), F(1, 5))]
        obs = [mix(h, G, F(1, 4)) for h in hs]
        self.assertEqual([a_max(o, G) for o in obs],
                         [F(1, 4), F(3, 4), F(7, 10)])
        self.assertEqual(shared_a_max(obs, G), F(1, 4))

    def test_cap_lower_bound(self):
        h = (F(2, 5), F(2, 5), F(1, 5))
        g = (F(4, 5), F(1, 10), F(1, 10))
        o = mix(h, g, F(1, 2))
        self.assertEqual(a_max(o, g), F(3, 4))
        self.assertEqual(a_lower_bound_cap(o, g, F(1)), F(0))
        self.assertEqual(a_lower_bound_cap(o, g, F(1, 2)), F(1, 3))
        self.assertEqual(a_lower_bound_cap(o, g, F(2, 5)), F(1, 2))

    def test_more_topics_tighter(self):
        overs = []
        for k in [3, 4, 6, 10]:
            g = tuple(F(1, k) for _ in range(k))
            h = (F(1, 2),) + tuple(F(1, 2 * (k - 1)) for _ in range(k - 1))
            overs.append(a_max(mix(h, g, F(1, 4)), g) - F(1, 4))
        self.assertEqual(overs, [F(9, 16), F(1, 2), F(9, 20), F(5, 12)])

    def test_multinomial_prob_sums_to_one(self):
        total = sum(multinomial_prob(c, G) for c in compositions(9, 3))
        self.assertEqual(total, F(1))

    def test_tv(self):
        self.assertEqual(tv(H, G), F(1, 6))
        self.assertEqual(tv(H, H), F(0))


if __name__ == "__main__":
    unittest.main()
