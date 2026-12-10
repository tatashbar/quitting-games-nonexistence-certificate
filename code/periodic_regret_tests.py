"""Second implementation of the exact periodic regret, by brute-force enumeration.

It forms Cartesian products of the players' private first-stop laws. It is a
slower method than periodic_regret.py and shares no code with it. With
--cross-check it also imports periodic_regret.verify_periodic from the same
folder and compares the two results.
"""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from math import prod
from random import Random
import json


def _q(x):
    if type(x) not in (int, str):
        raise ValueError("expected an exact integer or rational string")
    return F(x)


def rotate(rows, t):
    return rows[t:] + rows[:t]


def law(rows, player, horizon):
    """First planned stop in a finite horizon, then residual None."""
    result, survival = [], F(1)
    for t in range(horizon):
        p = rows[t % len(rows)][player]
        w = survival * p
        if w:
            result.append((t, w))
        survival *= 1 - p
        if not survival:
            break
    if survival:
        result.append((None, survival))
    return result


def joint(laws, rewards):
    n = len(laws)
    sums, survived = [F(0)] * n, F(0)
    for sample in product(*laws):
        reached = [t for t, weight in sample if t is not None]
        mass = prod(weight for t, weight in sample)
        if not reached:
            survived += mass
            continue
        first = min(reached)
        mask = sum(1 << k for k, (t, weight) in enumerate(sample) if t == first)
        for k in range(n):
            sums[k] += mass * rewards[mask][k]
    return sums, survived


def first_date(rows, rewards, player, date):
    n = len(rows[0])
    laws = [law(rows, j, date + 1) if j != player else [(date, F(1))]
            for j in range(n)]
    gain, survived = joint(laws, rewards)
    assert survived == 0
    return gain[player]


def oracle(doc, check_later_dates=False):
    raw = doc["game"]
    d = list(map(_q, raw["never"]))
    n = len(d)
    assert n > 0 and len(raw["payoffs"]) == (1 << n) and raw["payoffs"][0] is None
    rewards = [d] + [list(map(_q, row)) for row in raw["payoffs"][1:]]
    phase = [list(map(_q, row)) for row in doc["period"]]
    assert phase and all(len(row) == n for row in rewards + phase)
    assert all(0 <= p <= 1 for row in phase for p in row)
    T = len(phase)
    honest, best = [], []
    for t in range(T):
        rows = rotate(phase, t)
        laws = [law(rows, j, T) for j in range(n)]
        cash, surv = joint(laws, rewards)
        assert surv < 1 or cash == [0] * n
        honest.append([v / (1 - surv) for v in cash] if surv < 1 else d[:])
        opponents_best = []
        for i in range(n):
            opponents = laws[:]
            opponents[i] = [(None, F(1))]
            cash, A = joint(opponents, rewards)
            assert A < 1 or cash == [0] * n
            never = cash[i] / (1 - A) if A < 1 else d[i]
            choices = [first_date(rows, rewards, i, r) for r in range(T)]
            val = max([never, *choices])
            if check_later_dates:
                for date in range(T, 3 * T):
                    later = first_date(rows, rewards, i, date)
                    assert later <= val
                    k, r = divmod(date, T)
                    assert later == never + A ** k * (choices[r] - never)
            opponents_best.append(val)
        best.append(opponents_best)
    regret = [[u - v for u, v in zip(U, V)] for U, V in zip(best, honest)]
    assert all(gain >= 0 for row in regret for gain in row)
    phase_max = [max(row) for row in regret]
    return {"honest": honest, "best_response": best, "regret": regret,
            "phase_max_regret": phase_max, "initial_max_regret": phase_max[0],
            "all_phase_max_regret": max(phase_max)}


def make(payoffs, period, never):
    return {"game": {"payoffs": [None] + payoffs, "never": never}, "period": period}


def selftest(evaluator=None):
    named = {
        # One player has A=1, whatever its own intermittent hazard.
        "A=1_surviving_Never": (make([[1]], [[0], [1]], [2]), [F(1), F(1)]),
        "all_Never_honest": (make([[1, 0], [0, 1], [0, 0]], [[0, 0]], [2, -1]), [F(2)]),
        # In p0's rotation the first sure opponent creates A=0; phase 1 is deliberately bad.
        "A=0_and_late_phase": (make([[0, 0], [1, 0], [0, 0]],
                                  [[0, "999/1000"], [1, 0], [0, 1]], [0, 0]),
                              [F(1, 1000), F(1), F(0)]),
        "interior_opponent_survival": (make([[0, 0], [1, 0], [0, 0]],
                                           [["1/2", "1/1000"]], [0, 0]), [F(1000, 1001)]),
        "Gamma0_exact_period_3": (make([[1, 3, 0], [0, 1, 3], [1, 0, 1],
                                      [3, 0, 1], [0, 1, 1], [1, 1, 0], [0, 0, 0]],
                                     [["1/2", 0, 0], [0, "1/2", 0], [0, 0, "1/2"]],
                                     [0, 0, 0]), [F(0)] * 3),
    }
    regen = named["Gamma0_exact_period_3"][0]
    rr = [list(row) for row in regen["game"]["payoffs"][1:]]
    rr[2][0] = rr[4][2] = rr[5][1] = "11/10"
    named["Gamma_eta_join_gain"] = (make(rr, regen["period"], [0, 0, 0]), [F(1, 20)] * 3)
    results = {}
    for label, (doc, wanted) in named.items():
        calc = oracle(doc, check_later_dates=True)
        assert calc["phase_max_regret"] == wanted, (label, calc["phase_max_regret"], wanted)
        if evaluator is not None:
            assert all(evaluator(doc)[key] == val for key, val in calc.items()), label
        results[label] = calc["phase_max_regret"]

    rng = Random(20120102)
    choices = [0, "1/6", "2/7", "3/5", "7/8", 1]
    passed = 0
    for n in range(1, 5):
        for rep in range(24):
            T = 1 + rep % 4
            reward = [[rng.randint(-9, 9) for _ in range(n)] for _ in range((1 << n) - 1)]
            rows = [[rng.choice(choices) for _ in range(n)] for _ in range(T)]
            never = [rng.randint(-6, 6) for _ in range(n)]
            doc = make(reward, rows, never)
            direct = oracle(doc, check_later_dates=(rep < 4))
            if evaluator is not None:
                actual = evaluator(doc)
                assert all(actual[key] == val for key, val in direct.items()), (n, rep, doc)
            r = rng.randrange(T)
            rolled = oracle(make(reward, rotate(rows, r), never))
            assert all(rolled[key] == rotate(direct[key], r)
                       for key in ["honest", "best_response", "regret", "phase_max_regret"])
            assert rolled["initial_max_regret"] == direct["phase_max_regret"][r]
            assert rolled["all_phase_max_regret"] == direct["all_phase_max_regret"]
            passed += 1
    return {"status": "PASS", "named_phase_max_regrets": results,
            "random_cases_and_rotations": passed, "cross_checked_evaluator": evaluator is not None}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--cross-check", action="store_true", help="also compare with periodic_regret.verify_periodic from the same folder")
    args = p.parse_args()
    if args.cross_check:
        from periodic_regret import verify_periodic
    if args.selftest or args.cross_check:
        answer = selftest(verify_periodic if args.cross_check else None)
    else:
        if args.file is None:
            p.error("an input fixture or --selftest is required")
        with open(args.file, encoding="utf-8") as f:
            answer = oracle(json.load(f))
    print(json.dumps(answer, default=str, indent=2))
