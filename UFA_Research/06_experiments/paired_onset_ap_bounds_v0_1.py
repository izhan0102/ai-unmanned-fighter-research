"""Exact finite enumeration of tie-block AP with shared onset labels."""
from fractions import Fraction
from itertools import product
from math import isfinite, lcm, prod


def layout(scores, fixed):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    blocks = []
    ranks = [0] * len(scores)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and scores[order[end]] == scores[order[start]]:
            end += 1
        ids = order[start:end]
        blocks.append((end, sum(fixed[i] for i in ids), ids))
        for i in ids:
            ranks[i] = end
        start = end
    return blocks, ranks


def polynomial(blocks, ranks, uncertain, denominator):
    constant = 0
    before = 0
    lower = sum(k * (denominator // r) for r, k, _ in blocks)
    linear = {}
    wanted = set(uncertain)
    for r, k, ids in blocks:
        weight = denominator // r
        lower -= k * weight
        constant += k * (before + k) * weight
        for i in ids:
            if i in wanted:
                linear[i] = (1 + before + 2 * k) * weight + lower
        before += k
    quadratic = {}
    for a, i in enumerate(uncertain):
        for j in uncertain[a + 1:]:
            quadratic[i, j] = (1 + (ranks[i] == ranks[j])) * (denominator // max(ranks[i], ranks[j]))
    return constant, linear, quadratic


def bounds(scores_a, scores_b, fixed, groups, cap=1_000_000):
    n = len(fixed)
    uncertain = [i for g in groups for i in g]
    if len(scores_a) != n or len(scores_b) != n or not all(y in (0, 1) for y in fixed):
        raise ValueError('Invalid aligned binary inputs')
    if not all(isfinite(v) for v in list(scores_a) + list(scores_b)):
        raise ValueError('Nonfinite scores')
    if any(not g for g in groups) or len(set(uncertain)) != len(uncertain):
        raise ValueError('Bands must be nonempty and disjoint')
    if any(i < 0 or i >= n or fixed[i] != 0 for i in uncertain) or sum(fixed) == 0:
        raise ValueError('Invalid bands or feasible zero-positive labels')
    assignments = prod(len(g) + 1 for g in groups)
    if assignments > cap:
        raise ValueError('Exact enumeration cap exceeded')
    ba, ra = layout(scores_a, fixed)
    bb, rb = layout(scores_b, fixed)
    denominator = lcm(*(r for r, _, _ in ba), *(r for r, _, _ in bb))
    polys = [polynomial(ba, ra, uncertain, denominator), polynomial(bb, rb, uncertain, denominator)]
    # Group choice potentials compress evaluation from N rows to band choices.
    options = [[tuple(g[len(g)-k:]) if k else () for k in range(len(g)+1)] for g in groups]
    prepared = []
    position = {i: j for j, i in enumerate(uncertain)}
    for constant, linear, quadratic in polys:
        def q(i, j):
            return quadratic[(i, j) if position[i] < position[j] else (j, i)]
        unary = [[sum(linear[i] for i in choice) + sum(q(i, j) for a, i in enumerate(choice) for j in choice[a+1:]) for choice in choices] for choices in options]
        cross = {(a,b): [[sum(q(i,j) for i in ca for j in cb) for cb in options[b]] for ca in options[a]] for a in range(len(groups)) for b in range(a+1,len(groups))}
        prepared.append((constant, unary, cross))
    extrema = {mode: [None, None] for mode in ('a','b','difference')}
    p0 = sum(fixed)
    for counts in product(*(range(len(g)+1) for g in groups)):
        p = p0 + sum(counts)
        values = []
        for constant, unary, cross in prepared:
            values.append(constant + sum(unary[g][k] for g,k in enumerate(counts)) + sum(table[counts[a]][counts[b]] for (a,b),table in cross.items()))
        for mode, value in zip(('a','b','difference'), (values[0],values[1],values[0]-values[1])):
            item = (value, p, counts)
            lo, hi = extrema[mode]
            if lo is None or value * lo[1] < lo[0] * p: extrema[mode][0] = item
            if hi is None or value * hi[1] > hi[0] * p: extrema[mode][1] = item
    result = {'assignments':assignments, 'denominator_bits':denominator.bit_length(), 'bounds':{}}
    for mode, (lo,hi) in extrema.items():
        low = Fraction(lo[0],denominator*lo[1]); high = Fraction(hi[0],denominator*hi[1])
        result['bounds'][mode] = {'lower':float(low),'upper':float(high),'lower_exact':str(low),'upper_exact':str(high),'lower_suffix_counts':list(lo[2]),'upper_suffix_counts':list(hi[2])}
    return result
