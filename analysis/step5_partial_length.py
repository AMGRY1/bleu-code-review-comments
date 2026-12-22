"""Step 5 (added after the instructor feedback of 18 December 2026).

Partial Spearman correlation between each metric and each human rating,
controlling for comment length (number of whitespace-separated words).
Partial rho = Pearson partial correlation on ranks:
(r_xy - r_xz r_yz) / sqrt((1 - r_xz^2)(1 - r_yz^2)).
Same comments, same 1,000 cluster resamples (seed 42) as step3_analysis.py.
Input: out/metrics.csv. Outputs: out/results_partial_length.csv, out/length_correlations.csv
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DIMS = ["relevance", "comprehensiveness", "conciseness"]
METRICS = ["bleu", "rougeL"]
B, SEED = 1000, 42
NON_LLM = {"lstm", "knn"}


def corr_matrix(X):
    """Spearman matrix of the columns of X (NaN where a column is constant)."""
    R = np.apply_along_axis(rankdata, 0, X)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.corrcoef(R, rowvar=False)


def partial(C, x, y, z):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (C[x, y] - C[x, z] * C[y, z]) / np.sqrt((1 - C[x, z] ** 2) * (1 - C[y, z] ** 2))


def boot_indices(change_ids):
    """Identical to step3: resample whole code changes."""
    rng = np.random.default_rng(SEED)
    keys = pd.unique(change_ids)
    groups = {c: np.flatnonzero(change_ids == c) for c in keys}
    keys = np.array(list(groups))
    for _ in range(B):
        yield np.concatenate([groups[k] for k in rng.choice(keys, size=len(keys), replace=True)])


COLS = METRICS + DIMS + ["length"]
Z = COLS.index("length")


def analyse(df, label):
    df = df[df.type.isin(["bug", "style"])].reset_index(drop=True)
    X, bug = df[COLS].to_numpy(float), (df.type == "bug").to_numpy()
    pairs = [(m, d) for m in METRICS for d in DIMS]

    def stats(X, bug):
        out = np.empty((len(pairs), 6))
        cb, cs = corr_matrix(X[bug]), corr_matrix(X[~bug])
        for k, (m, d) in enumerate(pairs):
            i, j = COLS.index(m), COLS.index(d)
            rb, rs, pb, ps = cb[i, j], cs[i, j], partial(cb, i, j, Z), partial(cs, i, j, Z)
            out[k] = rb, rs, rs - rb, pb, ps, ps - pb
        return out

    est = stats(X, bug)
    bs = np.stack([stats(X[i], bug[i]) for i in boot_indices(df.change_id.to_numpy())])
    rows = []
    for k, (m, d) in enumerate(pairs):
        for q, name in enumerate(["bug", "style", "delta", "bug_partial", "style_partial", "delta_partial"]):
            v = bs[:, k, q]
            v = v[~np.isnan(v)]
            lo, hi = np.percentile(v, [2.5, 97.5])
            rows.append(dict(subset=label, metric=m, dimension=d, quantity=name, estimate=est[k, q],
                             boot_sd=v.std(ddof=1), ci_low=lo, ci_high=hi, boot_valid=len(v)))
    return rows


def main():
    df = pd.read_csv(os.path.join(OUT, "metrics.csv"))
    df["length"] = df.comment.astype(str).str.split().str.len()
    res = pd.DataFrame(analyse(df, "all systems")
                       + analyse(df[~df.system.isin(NON_LLM)], "LLM-based systems only"))
    res.to_csv(os.path.join(OUT, "results_partial_length.csv"), index=False)

    # check: the unadjusted values must reproduce step3 exactly
    old = pd.read_csv(os.path.join(OUT, "results_main.csv"))
    mg = res.merge(old, on=["subset", "metric", "dimension", "quantity"], suffixes=("", "_s3"))
    assert len(mg) == len(old) == 36
    for c in ["estimate", "ci_low", "ci_high", "boot_sd"]:
        assert np.allclose(mg[c], mg[c + "_s3"], atol=1e-9), c
    print("step3 values reproduced: 36/36")

    rows = []
    for t in ["bug", "style"]:
        s = df[df.type == t]
        for v in METRICS + DIMS:
            r = spearmanr(s.length, s[v])
            rows.append(dict(type=t, variable=v, n=len(s), rho_with_length=r.statistic,
                             p_value=r.pvalue, median_length=s.length.median()))
    ln = pd.DataFrame(rows)
    ln.to_csv(os.path.join(OUT, "length_correlations.csv"), index=False)
    print(ln.round(3).to_string())
    print(res[res.quantity.str.contains("partial")].round(3).to_string())


if __name__ == "__main__":
    main()
