#!/usr/bin/env python3
"""Hypotheses 1 to 4 of the main theorem, checked directly for its three instances.

Standard library only; exact rational arithmetic (fractions.Fraction).
Run:  python3 certificate_instances.py

Table.  Players 0, 1, 2, labels modulo 3.  After each player's own solo-quit
reward is subtracted from all of that player's rewards, the absorbing rewards
depend only on the set of quitters:

    quitters {i}       : player i gets 0,    player i+1 gets L_i,   player i-1 gets -m_i
    quitters {i, i+1}  : player i gets u_i,  player i+1 gets -v_i,  player i-1 gets w_i
    quitters {0, 1, 2} : player i gets T_i

and d_i is player i's normalised reward if nobody ever quits.  For player i put

    a_i = u_i + m_{i+1},    b_i = v_{i-1} + L_{i-1},    c_i = w_{i+1} - T_i.

The paper writes the reward of player i when all three quit as -t_i, so T_i = -t_i
and c_i = w_{i+1} + t_i; the constants below are those of the main theorem.

Hypotheses of the main theorem for a set of tables, a quit probability q in
(0,1) and numbers B > 0, G >= sigma > 0, E >= 0, z > 0, K, P, R, xi > 0
(each must hold for every table of the set and every player i):

 1 (signs)    L_i, m_i, u_i, v_i > 0,  c_i > 0,  max_j u_j < min_j min(v_j, -T_j);
 2 (security) q u_i - (1-q) m_{i+1} >= -B,   -q v_{i-1} + (1-q) L_{i-1} >= -B,
              q T_i + (1-q) w_{i+1} >= -B;
 3 (odds)     b_i >= G,  b_i - a_i >= sigma,  c_i >= E,  G z >= B,
              sigma z + E z^2 >= B;   then x = z/(1+z) and y = B/(B+G);
 4 (totals)   L_i - m_i >= K,  u_i - v_i + w_i >= P,  T_0 + T_1 + T_2 >= R, and the
              total-reward polynomial
                  Phi(p) = sum over nonempty S of Pr_p(S) * (l_|S| - xi),  (l_1, l_2, l_3) = (K, P, R),
              where Pr_p(S) is the probability that exactly the players in S quit
              when player j quits with probability p_j, is >= 0 at every vertex of
              [0,x]^3 and of [0,y] x [0,1] x {0}.

We take G, sigma, K, P, R as the smallest values of b_i, b_i - a_i, and of the
three kinds of total reward over the set (the best constants), and we print the
smallest value of c_i next to E.

Why it is enough to look at corners.  Each quantity in hypotheses 1 to 3 and in
the first three inequalities of hypothesis 4 is an affine function of the free
coordinates of the set: a sum of table entries with fixed coefficients.  For the
interval box the free coordinates are the normalised entries L_i, m_i, u_i, v_i,
w_i, T_i, each in its own interval.  For a raw ball they are the 24 raw entries
r_j(S) (player j's reward when exactly the players in S quit, including j's solo
reward and j's reward if nobody quits), each in [c - rho, c + rho] around the
benchmark value c, all varying freely.  An affine function on a product of
intervals takes its minimum and its maximum at a corner of that product (fix all
coordinates but one: the function is affine in the remaining one, so moving it
to one of its two endpoints does not increase the function; repeat for every
coordinate).  So for each quantity we enumerate all corners of the coordinates
that occur in it (at most 2^6 = 64) and take the minimum.  We do not use closed
formulas for these minima.  In a raw ball the normalised entries are not free
(entries of the same player share that player's solo reward); working with the
raw entries keeps this dependence exactly, and the solo reward cancels from
a_i, b_i, c_i automatically.  A strict inequality holds on the whole set when it
holds at the corner where the minimum is attained.

The polynomial Phi is affine in each p_j separately; the theorem asks for its
values at the vertices only, and we compute them all.

Instances:
  (i)   example box of Section 5: L in [19/10, 21/10], m, v in [9/10, 11/10],
        u in [1/5, 3/10], w in [-1/10, 1/10], T in [-11/10, -9/10]; q = 1/2,
        E = 0, B = 3/5, z = B/sigma, xi = 1/10;
        and the balanced box of half-width theta = 57/500 around the benchmark
        (L = 2, m = v = 1, u = 1/4, w = 0, T = -1); B = 307/500, xi = 1/1000.
  (ii)  raw sup-norm ball of radius rho = 139/2000 around the benchmark (raw solo
        rewards 1); q = 1/2, E = 0, B = 1/2 + 2 rho, z = B/sigma, xi = 1/2000.
  (iii) raw sup-norm ball of radius rho = 9/100; q = 4/9, B = 4/9 + 2 rho,
        E = 1 - 2 rho, z = 7379/20000, xi = 1/500.
  Boundary game: the benchmark with pair-leader bonus u = 0 (a single table);
        q = 1/2, B = 1/2, E = 0, z = B/sigma, xi = 1/10.
"""
from fractions import Fraction as F
from itertools import product

PLAYERS = (0, 1, 2)
ALL = 7                       # bit mask of the set {0, 1, 2}


def solo(i):
    """Bit mask of the quitting set {i}."""
    return 1 << (i % 3)


def pair(i):
    """Bit mask of the quitting set {i, i+1}."""
    return solo(i) | solo(i + 1)


class Affine:
    """An affine expression: constant + sum of coefficient * coordinate."""

    def __init__(self, coef=None, const=0):
        self.coef = {k: F(c) for k, c in (coef or {}).items() if c != 0}
        self.const = F(const)

    def __add__(self, other):
        coef = dict(self.coef)
        for k, c in other.coef.items():
            coef[k] = coef.get(k, 0) + c
        return Affine(coef, self.const + other.const)

    def __neg__(self):
        return Affine({k: -c for k, c in self.coef.items()}, -self.const)

    def __sub__(self, other):
        return self + (-other)

    def scale(self, s):
        return Affine({k: s * c for k, c in self.coef.items()}, s * self.const)


def coordinate(name):
    return Affine({name: 1})


def constant(c):
    return Affine({}, c)


def total(expressions):
    result = constant(0)
    for e in expressions:
        result = result + e
    return result


def corner_minimum(expr, ranges):
    """Minimum of expr over the set, by enumerating every corner of the
    coordinates that occur in expr.  Returns (minimum, number of corners)."""
    names = list(expr.coef)
    values = []
    for corner in product(*(ranges[k] for k in names)):
        values.append(expr.const + sum(expr.coef[k] * x for k, x in zip(names, corner)))
    return min(values), len(values)


# ---------------------------------------------------------------- the two kinds of sets

def box_set(intervals):
    """Interval box in normalised coordinates.  intervals[name] = (lo, hi) for
    name in L, m, u, v, w, T; every player's coordinate is free in it."""
    ranges = {}
    for name, (lo, hi) in intervals.items():
        for i in PLAYERS:
            ranges[(name, i)] = (F(lo), F(hi))

    def entry(j, S):
        """Normalised reward of player j when exactly the set S quits."""
        size = bin(S).count("1")
        if size == 3:
            return coordinate(("T", j))
        if size == 1:
            i = S.bit_length() - 1
            if j == i:
                return constant(0)
            if j == (i + 1) % 3:
                return coordinate(("L", i))
            return -coordinate(("m", i))
        i = next(k for k in PLAYERS if pair(k) == S)      # S = {i, i+1}
        if j == i:
            return coordinate(("u", i))
        if j == (i + 1) % 3:
            return -coordinate(("v", i))
        return coordinate(("w", i))

    return ranges, entry, None        # the box leaves d free


def raw_ball(center, rho):
    """Raw sup-norm ball of radius rho around the single table `center` (as
    returned by single_table) whose raw solo rewards are 1; the raw rewards are
    the normalised ones plus 1, and the raw never reward is d + 1."""
    rho = F(rho)
    c_ranges, c_entry, c_never = center
    ranges = {}
    for j in PLAYERS:
        for S in range(1, 8):
            # the centre is a single table, so its entry has one value
            c = corner_minimum(c_entry(j, S), c_ranges)[0] + 1
            ranges[("r", j, S)] = (c - rho, c + rho)
        c = corner_minimum(c_never(j), c_ranges)[0] + 1
        ranges[("r", j, "never")] = (c - rho, c + rho)

    def entry(j, S):
        # normalised = raw reward minus the same player's raw solo reward
        return coordinate(("r", j, S)) - coordinate(("r", j, solo(j)))

    def never(j):
        return coordinate(("r", j, "never")) - coordinate(("r", j, solo(j)))

    return ranges, entry, never


def single_table(L, m, u, v, w, T, d):
    """One table: every player has the same normalised entries; never reward d."""
    ranges, entry, _ = box_set({"L": (L, L), "m": (m, m), "u": (u, u), "v": (v, v),
                                "w": (w, w), "T": (T, T)})
    return ranges, entry, (lambda j: constant(d))


# Benchmark table (normalised): L = 2, m = v = 1, u = 1/4, w = 0, T = d = -1.
BENCHMARK = single_table(2, 1, F(1, 4), 1, 0, -1, -1)


def balanced_box(t):
    t = F(t)
    centre = {"L": F(2), "m": F(1), "u": F(1, 4), "v": F(1), "w": F(0), "T": F(-1)}
    return box_set({k: (c - t, c + t) for k, c in centre.items()})


# ------------------------------------------------------------------ the four hypotheses

def check(title, data, q, B, C0, z, xi, paper):
    ranges, entry, never = data
    q, B, C0, xi = F(q), F(B), F(C0), F(xi)
    print("=" * 78)
    print(title)
    print("-" * 78)

    def low(expr):
        return corner_minimum(expr, ranges)[0]

    # Named entries, read from the table.
    def L(i): return entry((i + 1) % 3, solo(i))
    def m(i): return -entry((i - 1) % 3, solo(i))
    def u(i): return entry(i % 3, pair(i))
    def v(i): return -entry((i + 1) % 3, pair(i))
    def w(i): return entry((i - 1) % 3, pair(i))
    def T(i): return entry(i % 3, ALL)
    def A(i): return u(i) + m(i + 1)
    def D(i): return v(i - 1) + L(i - 1)
    def E(i): return w(i + 1) - T(i)

    corners = sum(corner_minimum(e, ranges)[1] for i in PLAYERS
                  for e in (L(i), m(i), u(i), v(i), E(i), A(i), D(i), D(i) - A(i)))

    # Hypothesis 1: signs.
    mins = {name: min(low(f(i)) for i in PLAYERS)
            for name, f in (("L", L), ("m", m), ("u", u), ("v", v), ("E", E))}
    # max_j u_j < min_k min(v_k, -T_k)  <=>  v_k - u_j > 0 and -T_k - u_j > 0 for all j, k
    order_margin = min(low(other - u(j)) for j in PLAYERS for k in PLAYERS
                       for other in (v(k), -T(k)))
    h1 = all(x > 0 for x in mins.values()) and order_margin > 0
    print("Hypothesis 1 (signs): smallest values over the set")
    print("  min L = %s, min m = %s, min u = %s, min v = %s, min c = %s"
          % (mins["L"], mins["m"], mins["u"], mins["v"], mins["E"]))
    print("  min of v_k - u_j and of -T_k - u_j over all j, k = %s" % order_margin)
    failed1 = [n for n, x in mins.items() if x <= 0] + (["order of u, v, -T"] if order_margin <= 0 else [])
    print("  hypothesis 1 holds" if h1 else "  hypothesis 1 FAILS: not strictly positive: " + ", ".join(failed1))

    # Hypothesis 2: security with quit probability q.
    sec = []
    for i in PLAYERS:
        sec.append(u(i).scale(q) - m(i + 1).scale(1 - q))          # only i+1 quits
        sec.append(-v(i - 1).scale(q) + L(i - 1).scale(1 - q))     # only i-1 quits
        sec.append(T(i).scale(q) + w(i + 1).scale(1 - q))          # both quit
    worst = min(low(e) for e in sec)
    B_needed = max(F(0), -worst)
    h2 = B > 0 and worst >= -B
    print("Hypothesis 2 (security, q = %s): smallest guaranteed value = %s" % (q, worst))
    print("  B needed = %s; B used = %s" % (B_needed, B))
    print("  hypothesis 2 holds" if h2 else "  hypothesis 2 FAILS")

    # Hypothesis 3: odds caps.
    G = min(low(D(i)) for i in PLAYERS)
    sigma = min(low(D(i) - A(i)) for i in PLAYERS)
    E_min = mins["E"]
    if z is None:
        z = B / sigma
        z_text = "z = B/sigma"
    else:
        z = F(z)
        z_text = "z given"
    margin_G = G * z - B
    margin_sigma = sigma * z + C0 * z * z - B
    x = z / (1 + z)
    y = B / (B + G)
    h3 = G >= sigma > 0 and C0 >= 0 and E_min >= C0 and z > 0 and margin_G >= 0 and margin_sigma >= 0
    print("Hypothesis 3 (odds):")
    print("  G = min b = %s, sigma = min (b - a) = %s, min c = %s, E = %s" % (G, sigma, E_min, C0))
    print("  %s = %s; G z - B = %s; sigma z + E z^2 - B = %s" % (z_text, z, margin_G, margin_sigma))
    print("  x = z/(1+z) = %s, y = B/(B+G) = %s" % (x, y))
    print("  hypothesis 3 holds" if h3 else "  hypothesis 3 FAILS")

    # Hypothesis 4: totals and the vertex test.
    K = min(low(total(entry(j, solo(i)) for j in PLAYERS)) for i in PLAYERS)   # = L_i - m_i
    P = min(low(total(entry(j, pair(i)) for j in PLAYERS)) for i in PLAYERS)   # = u_i - v_i + w_i
    R = low(total(entry(j, ALL) for j in PLAYERS))                             # = T_0 + T_1 + T_2
    level = {1: K, 2: P, 3: R}

    def vertex(p):
        """(Phi(p), probability that someone quits, conditional total reward)."""
        poly = reward = quit = F(0)
        for S in range(1, 8):
            prob = F(1)
            for j in PLAYERS:
                prob *= p[j] if S >> j & 1 else 1 - p[j]
            size = bin(S).count("1")
            reward += prob * level[size]
            poly += prob * (level[size] - xi)
            quit += prob
        return poly, quit, (reward / quit if quit else None)

    print("Hypothesis 4 (totals): K = %s, P = %s, R = %s, xi = %s" % (K, P, R, xi))
    h4 = True
    minima = {}
    for name, vertices in (("full box [0,x]^3", list(product((F(0), x), repeat=3))),
                           ("pair box [0,y] x [0,1] x {0}", list(product((F(0), y), (F(0), F(1)), (F(0),))))):
        print("  vertices of the %s: p, Phi(p), conditional total reward" % name)
        conditional = []
        for p in vertices:
            poly, quit, cond = vertex(p)
            print("    (%s, %s, %s)  Phi = %s  conditional total = %s"
                  % (p[0], p[1], p[2], poly, "-" if cond is None else cond))
            if poly < 0:
                h4 = False
            if cond is not None:
                conditional.append(cond)
        minima[name] = min(conditional)
        print("  minimum conditional total over the nonzero vertices of the %s = %s" % (name, minima[name]))
    upper = vertex((x, x, x))[2]
    print("  conditional total at the all-upper vertex (x, x, x) = %s" % upper)
    print("  hypothesis 4 holds" if h4 else "  hypothesis 4 FAILS")

    # Sign of the normalised never rewards.
    if never is None:
        print("Never rewards: the box leaves d free; the theorem gives nonexistence")
        print("  of an exact equilibrium exactly when some d_i < 0.")
    else:
        d_max = max(-corner_minimum(-never(j), ranges)[0] for j in PLAYERS)
        print("Never rewards: largest normalised never reward over the set = %s (%s)"
              % (d_max, "all negative" if d_max < 0 else "NOT all negative"))
    print("(%d corners enumerated for the entries of hypotheses 1 and 3)" % corners)

    # Comparison with the values stated in the paper (reported, not enforced).
    found = {"B": B, "B needed": B_needed, "G": G, "sigma": sigma, "min c": E_min, "z": z,
             "G z - B": margin_G, "sigma z + E z^2 - B": margin_sigma, "x": x, "y": y,
             "K": K, "P": P, "R": R, "all-upper vertex value": upper,
             "full minimum": minima["full box [0,x]^3"],
             "pair minimum": minima["pair box [0,y] x [0,1] x {0}"]}
    agree = True
    if paper:
        print("Comparison with the values in the paper:")
        for key, value in paper.items():
            same = found[key] == value
            agree = agree and same
            print("  %-24s computed %-26s paper %-26s %s"
                  % (key, found[key], value, "agrees" if same else "DIFFERS"))
    holds = h1 and h2 and h3 and h4
    failing = [str(k) for k, h in ((1, h1), (2, h2), (3, h3), (4, h4)) if not h]
    print("RESULT %s: %s" % (title.split(":")[0],
          "all four hypotheses hold" if holds else "hypothesis " + ", ".join(failing) + " fails"))
    return holds, agree, failing


def main():
    rho2, rho3 = F(139, 2000), F(9, 100)
    results = []
    results.append(check(
        "Instance (i), example box: L in [19/10,21/10], m, v in [9/10,11/10], u in [1/5,3/10], "
        "w in [-1/10,1/10], T in [-11/10,-9/10]",
        box_set({"L": ("19/10", "21/10"), "m": ("9/10", "11/10"), "u": ("1/5", "3/10"),
                 "v": ("9/10", "11/10"), "w": ("-1/10", "1/10"), "T": ("-11/10", "-9/10")}),
        q=F(1, 2), B=F(3, 5), C0=0, z=None, xi=F(1, 10),
        paper={"B": F(3, 5), "G": F(14, 5), "sigma": F(7, 5), "x": F(3, 10), "y": F(3, 17),
               "K": F(4, 5), "P": F(-1), "R": F(-33, 10),
               "all-upper vertex value": F(83, 730)}))
    results.append(check(
        "Instance (i), balanced box: half-width theta = 57/500 around the benchmark",
        balanced_box(F(57, 500)),
        q=F(1, 2), B=F(307, 500), C0=0, z=None, xi=F(1, 1000),
        paper={"B": F(307, 500), "x": F(307, 954), "y": F(307, 1693),
               "full minimum": F(1904841, 972981500), "pair minimum": F(183687, 423250)}))
    results.append(check(
        "Instance (ii), raw ball: radius rho = 139/2000 around the benchmark",
        raw_ball(BENCHMARK, rho2),
        q=F(1, 2), B=F(1, 2) + 2 * rho2, C0=0, z=None, xi=F(1, 2000),
        paper={"B": F(639, 1000), "G": 3 - 2 * rho2, "sigma": F(7, 4) - 4 * rho2,
               "x": F(639, 2111), "y": F(639, 3500), "K": 1 - 4 * rho2,
               "P": F(-3, 4) - 6 * rho2, "R": -3 - 6 * rho2,
               "full minimum": F(1650893, 3243499000), "pair minimum": F(1319929, 3500000)}))
    results.append(check(
        "Instance (iii), raw ball: radius rho = 9/100 around the benchmark",
        raw_ball(BENCHMARK, rho3),
        q=F(4, 9), B=F(4, 9) + 2 * rho3, C0=1 - 2 * rho3, z=F(7379, 20000), xi=F(1, 500),
        paper={"B": F(281, 450), "B needed": F(281, 450), "G": 3 - 2 * rho3,
               "sigma": F(7, 4) - 4 * rho3, "min c": 1 - 2 * rho3, "z": F(7379, 20000),
               "G z - B": F(3743951, 9000000), "sigma z + E z^2 - B": F(3207529, 180000000000),
               "x": F(7379, 27379), "y": F(281, 1550),
               "full minimum": F(205683543, 84859482050), "pair minimum": F(44967, 155000)}))
    # The boundary game has an exact equilibrium (the rotation, see
    # rotation_equilibrium.py) although every d_i < 0, so the hypotheses must fail.
    boundary_holds, _, boundary_failing = check(
        "Boundary game: the benchmark with pair-leader bonus u = 0 (one table)",
        single_table(2, 1, 0, 1, 0, -1, -1),
        q=F(1, 2), B=F(1, 2), C0=0, z=None, xi=F(1, 10), paper=None)
    print("=" * 78)
    print("SUMMARY")
    names = ["(i) example box", "(i) balanced box theta = 57/500", "(ii) raw ball 139/2000",
             "(iii) raw ball 9/100"]
    for name, (holds, agree, _) in zip(names, results):
        print("  %-30s hypotheses 1-4 %s; printed constants %s"
              % (name, "hold" if holds else "FAIL", "agree with the paper" if agree else "DIFFER from the paper"))
    print("  %-30s %s" % ("boundary game u = 0",
          "hypotheses 1-4 hold" if boundary_holds else
          "hypothesis " + ", ".join(boundary_failing) + " fails (u_i > 0 is violated)"
          if boundary_failing == ["1"] else "hypothesis " + ", ".join(boundary_failing) + " fails"))


if __name__ == "__main__":
    main()
