"""
21 · Numbers for the essay "How an A/B test fools you" (duruunalan.com/abtest/).

Recomputes, from the raw Cookie Cats file and without the database, every number the essay
quotes, and adds two things the report does not have:
  1. a peeking simulation: A/A tests with the same size and day 7 rate as Cookie Cats,
     checked once at the end or every day, to count how often "significant" appears by chance;
  2. the sample sizes the essay's calculator shows for its default inputs.

Needs numpy (and only numpy); everything else is the standard library. Seeded, so it reproduces.
Run after 20_gate_experiment.py, whose bootstrap interval it reuses.
  python python/21_ab_guide.py   ->  results/ab_guide.json
"""
import csv
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
rng = np.random.default_rng(2026_12_13)


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def norm_ppf(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - norm_sf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def binom_two_sided(k, n):
    """exact two sided binomial test against 1/2 (sum of all outcomes no likelier than k)"""
    logp = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2) for i in range(n + 1)]
    ref = logp[k] + 1e-9
    return min(1.0, sum(math.exp(v) for v in logp if v <= ref))


def two_prop(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    pooled = (x1 + x2) / (n1 + n2)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    return {"p30": p1, "p40": p2, "diff": p1 - p2, "ci": [p1 - p2 - 1.96 * se, p1 - p2 + 1.96 * se],
            "p_value": 2 * norm_sf(abs(p1 - p2) / se0), "n30": n1, "n40": n2}


rows = list(csv.DictReader(open("data/raw/cookie_cats.csv")))
arm = np.array([r["version"] == "gate_40" for r in rows])          # True = gate 40
rounds = np.array([int(r["sum_gamerounds"]) for r in rows])
d1 = np.array([r["retention_1"] == "True" for r in rows])
d7 = np.array([r["retention_7"] == "True" for r in rows])
reach = rounds >= 29                                                   # could have met a gate
A, T = ~arm, arm
out = {"n_total": len(rows), "n30": int(A.sum()), "n40": int(T.sum())}

# 1 · split check (sample ratio mismatch)
exp = len(rows) / 2
chi2 = ((A.sum() - exp) ** 2 + (T.sum() - exp) ** 2) / exp
out["srm"] = {"expected_each": exp, "gap": int(T.sum() - A.sum()), "chi2": chi2,
              "p_value": math.erfc(math.sqrt(chi2 / 2)), "share30": float(A.mean() if False else A.sum() / len(rows))}
out["srm"]["strata"] = {}
for name, m in (("could_not_reach", ~reach), ("could_reach", reach)):
    n30, n40 = int((A & m).sum()), int((T & m).sum())
    out["srm"]["strata"][name] = {"n30": n30, "n40": n40, "gap": n40 - n30, "p_value": binom_two_sided(n30, n30 + n40)}
out["share_could_reach"] = float(reach.mean())
out["share_could_reach_gate40"] = float(reach[T].mean())

# 2 · retention, raw and by group
eff = {}
for mname, y in (("d1", d1), ("d7", d7)):
    eff[mname] = {}
    for g, m in (("all", np.ones(len(rows), bool)), ("could_reach", reach), ("could_not_reach", ~reach)):
        eff[mname][g] = two_prop(int(y[A & m].sum()), int((A & m).sum()), int(y[T & m].sum()), int((T & m).sum()))
out["effects"] = eff

# 3 · the robust effect: share who could reach the gate (from the complete gate 40 arm) x effect among them
def robust(a_reach, a_d7, t_reach, t_d7):
    share = t_reach.mean()
    return share * (a_d7[a_reach].mean() - t_d7[t_reach].mean())

ar, ad, tr_, td = reach[A], d7[A], reach[T], d7[T]
point = robust(ar, ad, tr_, td)
# the interval and p value come from the bootstrap in 20_gate_experiment.py (4,000 resamples, seed 3040),
# so this essay and the puzzle report quote the same numbers; the point estimate is checked here
gate = json.load(open("results/gate.json"))["robust_itt_d7"]
assert abs(gate["estimate"] - point) < 1e-12, "run 20_gate_experiment.py first"
out["robust_d7"] = {"estimate": float(point), "ci": gate["ci"], "p_value_bootstrap": gate["p_value_bootstrap"],
                    "source_of_interval": "results/gate.json (20_gate_experiment.py)"}
share40 = tr_.mean()
reweighted = share40 * ad[ar].mean() + (1 - share40) * ad[~ar].mean() - td.mean()
out["waterfall_d7"] = {"raw": eff["d7"]["all"]["diff"], "after_mix": float(reweighted),
                       "mix": eff["d7"]["all"]["diff"] - float(reweighted),
                       "never_met_gate": float((1 - share40) * (ad[~ar].mean() - td[~tr_].mean())),
                       "robust": float(point)}
out["per_100k"] = {"raw": eff["d7"]["all"]["diff"] * 1e5, "robust": float(point) * 1e5,
                   "robust_ci": [x * 1e5 for x in out["robust_d7"]["ci"]]}

# 4 · power: smallest effect each comparison could find (80% power, 5% two sided)
z = norm_ppf(0.975) + norm_ppf(0.8)
def mde(p, n1, n2):
    return z * math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
e7 = eff["d7"]
out["mde"] = {"d7_all": mde(e7["all"]["p30"], e7["all"]["n30"], e7["all"]["n40"]),
              "d1_all": mde(eff["d1"]["all"]["p30"], eff["d1"]["all"]["n30"], eff["d1"]["all"]["n40"]),
              "d7_could_reach": mde(e7["could_reach"]["p30"], e7["could_reach"]["n30"], e7["could_reach"]["n40"])}
pe = (e7["could_reach"]["p30"] + e7["could_reach"]["p40"]) / 2
de = e7["could_reach"]["diff"]
n_arm = z ** 2 * 2 * pe * (1 - pe) / de ** 2
out["rerun"] = {"could_reach_per_arm": n_arm, "installs_total": 2 * n_arm / share40,
                "times_original": 2 * n_arm / share40 / len(rows)}

# 5 · the calculator's default: day 7 retention 18.2%, find 1 point either way, 80% power, 5%
def n_per_arm(p, d, alpha=0.05, power=0.8):
    p2 = p - d
    za, zb = norm_ppf(1 - alpha / 2), norm_ppf(power)
    pbar = (p + p2) / 2
    return ((za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p * (1 - p) + p2 * (1 - p2))) / d) ** 2
out["calculator_default"] = {"p": 0.182, "d": 0.01, "n_per_arm": math.ceil(n_per_arm(0.182, 0.01)),
                             "n_per_arm_half_point": math.ceil(n_per_arm(0.182, 0.005)),
                             "n_per_arm_cookie_robust": math.ceil(n_per_arm(0.182, 0.0036))}

# 6 · rounds: one player moves the mean
r30, r40 = rounds[A], rounds[T]
out["rounds"] = {"mean30": float(r30.mean()), "mean40": float(r40.mean()),
                 "mean30_without_top": float(np.sort(r30)[:-1].mean()),
                 "median30": float(np.median(r30)), "median40": float(np.median(r40)),
                 "max30": int(r30.max()), "max40": int(r40.max()), "second30": int(np.sort(r30)[-2]),
                 "zero_rounds": int((rounds == 0).sum())}

# 7 · peeking: A/A tests (no real difference) with Cookie Cats' size and pooled day 7 rate,
#     players arriving evenly over 14 days; checked once at the end, or after every day
p0 = float(d7.mean())
N = len(rows)
DAYS = 14
SIMS = 20_000
per_day = np.full(DAYS, N // DAYS)
per_day[: N - per_day.sum()] += 1
nA = rng.binomial(per_day, 0.5, size=(SIMS, DAYS))
nB = per_day - nA
sA = rng.binomial(nA, p0)
sB = rng.binomial(nB, p0)
cnA, cnB, csA, csB = nA.cumsum(1), nB.cumsum(1), sA.cumsum(1), sB.cumsum(1)
pa, pb = csA / cnA, csB / cnB
pool = (csA + csB) / (cnA + cnB)
zs = (pa - pb) / np.sqrt(pool * (1 - pool) * (1 / cnA + 1 / cnB))
sig = np.abs(zs) > norm_ppf(0.975)
looks = {}
for k in (1, 2, 3, 5, 7, 14):
    idx = np.unique(np.round(np.linspace(DAYS, 0, k, endpoint=False)[::-1]).astype(int) - 1)
    looks[k] = float(sig[:, idx].any(1).mean())
first = np.where(sig.any(1), sig.argmax(1) + 1, 0)
stopped = first > 0
out["peeking"] = {"sims": SIMS, "days": DAYS, "p0": p0, "false_positive_by_looks": looks,
                  "final_only": float(sig[:, -1].mean()),
                  "median_stop_day": float(np.median(first[stopped])),
                  "stopped_by_day_3": float((first[stopped] <= 3).mean()),
                  "mean_abs_diff_when_stopped_pp": float(np.abs(pa - pb)[stopped, first[stopped] - 1].mean() * 100),
                  "mean_abs_diff_at_end_pp": float(np.abs(pa[:, -1] - pb[:, -1]).mean() * 100),
                  "stopped_share_significant_at_end": float(sig[stopped, -1].mean()),
                  "mean_abs_diff_at_end_stopped_pp": float(np.abs(pa[stopped, -1] - pb[stopped, -1]).mean() * 100)}

os.makedirs("results", exist_ok=True)
json.dump(out, open("results/ab_guide.json", "w"), indent=2)
print(json.dumps(out, indent=1))
