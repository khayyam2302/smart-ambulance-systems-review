"""Data accessibility model for the smart ambulance review.

P_eff = P_I * P_M * P_N * P_R * P_C   (technical accessibility)
Reach = q * P_eff                     (q = share of contacts in which a lookup is started)

P_I identification   P_M record matching   P_N network session
P_R retrieval        P_C clinically relevant completeness

Status of each input: PUBLISHED, PROXY (published for a related quantity) or ASSUMED.
Run: python code/accessibility_model.py   (needs numpy, scipy). Writes results/model_results.json.
"""
import json
import numpy as np
from pathlib import Path
from scipy.stats import beta, norm, triang

SEED, N = 20261229, 200_000
rng = np.random.default_rng(SEED)

# ---- point values -----------------------------------------------------------
NET = {                                   # sessions established or free of connectivity faults
    "Yperzeele 2014 (3G, Brussels)": (41, 43),
    "Lippman 2016 (rural US routes)": (28, 30),
    "Winter 2019 (4G, Berlin)": (40, 48),   # 40 sessions; 17% of attempts had no 4G -> about 48 attempts
    "Harahsheh 2024 (US)": (32, 42),        # 10 of 42 sessions reported poor connectivity
}
q_obs = 4332 / 26754                      # PUBLISHED Finnell & Overhage 2010
base = dict(
    I=16 / 19,                            # PROXY  electronic identity sent (Yperzeele 2014)
    M=1398 / 1916,                        # PUBLISHED field match rate (Martin 2018)
    N=float(np.mean([a / b for a, b in NET.values()])),   # PUBLISHED, unweighted mean of four studies
    R=0.95,                               # ASSUMED
    C=0.863,                              # PROXY  medication information completeness (Zahl-Holmstad 2023)
)
rng_lo_hi = dict(                         # one-way ranges
    I=(0.70, 0.98),                       # ASSUMED range around the proxy
    M=(0.6366, 0.9351),                   # PUBLISHED probabilistic vs referential matching (Grannis 2022)
    N=(32 / 42, 41 / 43),                 # PUBLISHED lowest and highest field study
    R=(0.80, 0.99),                       # ASSUMED
    C=(0.60, 0.95),                       # ASSUMED range around the proxy
)
prod = lambda d: float(np.prod(list(d.values())))
P0 = prod(base)

# ---- scenarios per 1,000 contacts ------------------------------------------
dual = 0.94                               # PUBLISHED: both networks unavailable in 6% (Winter 2019)
b = lambda **k: {**base, **k}
scen = [
    ("Crew request, 2009 use", q_obs, base),
    ("Crew request, better matching", q_obs, b(M=0.9351)),
    ("Automatic lookup", 1.0, base),
    ("Automatic + better matching", 1.0, b(M=0.9351)),
    ("Automatic + matching + two networks", 1.0, b(M=0.9351, N=dual)),
]
scenarios = [(n, q, prod(p), 1000 * q * prod(p)) for n, q, p in scen]

# ---- one-way sensitivity ----------------------------------------------------
oneway = {k: (prod({**base, k: lo}), prod({**base, k: hi})) for k, (lo, hi) in rng_lo_hi.items()}

# ---- Monte Carlo ------------------------------------------------------------
def tri(a, m, c, n):
    return triang.rvs((m - a) / (c - a), loc=a, scale=c - a, size=n, random_state=rng)

nets = list(NET.values())
pick = rng.integers(0, len(nets), N)
sN = np.empty(N)
for i, (a, m) in enumerate(nets):         # equal-weight mixture keeps between-study spread
    j = pick == i
    sN[j] = beta.rvs(a + .5, m - a + .5, size=j.sum(), random_state=rng)
S = dict(
    I=beta.rvs(16.5, 3.5, size=N, random_state=rng),
    M=rng.uniform(0.6366, 0.9351, N),     # ASSUMED uniform between published values
    N=sN,
    R=tri(0.80, 0.95, 0.99, N),
    C=tri(0.60, 0.863, 0.95, N),
)
P = np.prod(list(S.values()), axis=0)
sq = beta.rvs(4332.5, 26754 - 4332 + .5, size=N, random_state=rng)
qs = lambda x: [float(v) for v in np.percentile(x, [2.5, 50, 97.5])]
lv = {k: float(np.var(np.log(v))) for k, v in S.items()}
share = {k: v / sum(lv.values()) for k, v in lv.items()}   # exact split of var(log P_eff)

# ---- dependence between steps (one-factor Gaussian copula) ------------------
z = np.linspace(-8, 8, 4001)
w = norm.pdf(z) * (z[1] - z[0])
def joint(ps, rho):
    f = np.ones_like(z)
    for p in ps:
        f *= norm.cdf((norm.ppf(p) + np.sqrt(rho) * z) / np.sqrt(1 - rho))
    return float((f * w).sum())
ps = list(base.values())
dep = {str(r): joint(ps, r) for r in (0, .2, .4, .6, .8)}
bounds = (max(0, sum(ps) - len(ps) + 1), min(ps))

# ---- wrong-person records per 1,000 automatic lookups -----------------------
matched = 1000 * base["I"] * base["M"]
wrong = {"PPV 99.95% (Grannis 2022)": matched * .0005,
         "6.96% false matches in looser steps (Chikani 2020)": matched * .0696}

out = dict(base=base, P_eff=P0, q=q_obs, scenarios=scenarios, oneway=oneway,
           mc=dict(n=N, seed=SEED, P_eff=qs(P), mean=float(P.mean()),
                   reach_request=qs(1000 * sq * P), reach_auto=qs(1000 * P)),
           hist=np.histogram(P, bins=np.arange(0, 0.861, 0.04))[0].tolist(), hist_edges=np.arange(0, 0.861, 0.04).tolist(),
           variance_share=share, dependence=dep, frechet=bounds, wrong=wrong, network=NET)
if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / "results" / "model_results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
