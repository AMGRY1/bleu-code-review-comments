"""Steps 3-5: metrics, correlations, bootstrap, baselines (paper Sections III-C to III-E).

- sentence BLEU: sacreBLEU 2.6.0 defaults (13a tokenizer, exp smoothing),
  use_effective_order=True
- ROUGE-L F1: rouge-score 0.1.2, use_stemmer=True
- Spearman rho per type x dimension; cluster bootstrap over code changes,
  1000 resamples, seed 42, percentile 95% CI; the same resamples for
  rho_bug, rho_style and Delta; undefined resamples skipped and counted.
- Baselines: pooled (no type split); ROUGE-L with the same split;
  LLM-only subset (without LSTM and kNN); type distribution per system.
- Krippendorff ordinal alpha between the two CRScore annotators (64 items).
Outputs in out/: metrics.csv, results_main.csv, results_pooled.csv,
type_by_system.csv, annotator_alpha.csv, fig_rho.png, run_info.json
"""
import json
import os
import platform
from datetime import date

import krippendorff
import matplotlib
import numpy as np
import pandas as pd
import rouge_score
import sacrebleu
import scipy
from rouge_score import rouge_scorer
from scipy.stats import spearmanr

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DIMS = ["relevance", "comprehensiveness", "conciseness"]
METRICS = ["bleu", "rougeL"]
B, SEED = 1000, 42
NON_LLM = {"lstm", "knn"}


def compute_metrics(items):
    sc = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
    bleu, rl = [], []
    for c, r in zip(items.comment, items.reference):
        bleu.append(sacrebleu.sentence_bleu(c, [r], use_effective_order=True).score)
        rl.append(sc.score(r, c)["rougeL"].fmeasure * 100)
    items["bleu"], items["rougeL"] = bleu, rl
    return items


def rho(x, y):
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan
    return spearmanr(x, y).statistic


def boot_indices(df):
    """Cluster bootstrap: resample whole code changes."""
    rng = np.random.default_rng(SEED)
    groups = {c: np.flatnonzero(df.change_id.values == c) for c in df.change_id.unique()}
    keys = np.array(list(groups))
    for _ in range(B):
        pick = rng.choice(keys, size=len(keys), replace=True)
        yield np.concatenate([groups[k] for k in pick])


def ci(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    return np.percentile(v, 2.5), np.percentile(v, 97.5), v.std(ddof=1), len(v)


def typed_analysis(df, label):
    """rho_bug, rho_style and Delta for each metric x dimension."""
    df = df[df.type.isin(["bug", "style"])].reset_index(drop=True)
    rows = []
    idx_list = list(boot_indices(df))
    for m in METRICS:
        for d in DIMS:
            est = {t: rho(df.loc[df.type == t, m].values, df.loc[df.type == t, d].values)
                   for t in ["bug", "style"]}
            pv = {t: spearmanr(df.loc[df.type == t, m], df.loc[df.type == t, d]).pvalue
                  for t in ["bug", "style"]}
            bs = {"bug": [], "style": [], "delta": []}
            for idx in idx_list:
                s = df.iloc[idx]
                rb = rho(s.loc[s.type == "bug", m].values, s.loc[s.type == "bug", d].values)
                rs = rho(s.loc[s.type == "style", m].values, s.loc[s.type == "style", d].values)
                bs["bug"].append(rb)
                bs["style"].append(rs)
                bs["delta"].append(rs - rb if not (np.isnan(rb) or np.isnan(rs)) else np.nan)
            for key, point in [("bug", est["bug"]), ("style", est["style"]),
                               ("delta", est["style"] - est["bug"])]:
                lo, hi, sd, nvalid = ci(bs[key])
                rows.append({"subset": label, "metric": m, "dimension": d, "quantity": key,
                             "n": int((df.type == key).sum()) if key != "delta" else len(df),
                             "estimate": point, "boot_sd": sd, "ci_low": lo, "ci_high": hi,
                             "p_value": pv.get(key, np.nan), "boot_valid": nvalid,
                             "boot_skipped": B - nvalid})
    return rows


def pooled_analysis(df, label):
    rows = []
    idx_list = list(boot_indices(df.reset_index(drop=True)))
    df = df.reset_index(drop=True)
    for m in METRICS:
        for d in DIMS:
            vals = [rho(df.iloc[i][m].values, df.iloc[i][d].values) for i in idx_list]
            lo, hi, sd, nvalid = ci(vals)
            r = spearmanr(df[m], df[d])
            rows.append({"subset": label, "metric": m, "dimension": d, "n": len(df),
                         "estimate": r.statistic, "boot_sd": sd, "ci_low": lo, "ci_high": hi,
                         "p_value": r.pvalue, "boot_valid": nvalid})
    return rows


def annotator_alpha():
    a = pd.read_csv(os.path.join(OUT, "agreement_items.csv"))
    names = {"relevance": "Rel (F)", "comprehensiveness": "Comp (R)", "conciseness": "Con (P)"}
    rows = []
    for d, col in names.items():
        data = np.array([a[f"{col}_atharva"], a[f"{col}_marcus"]], float)
        rows.append({"dimension": d, "n": data.shape[1],
                     "ordinal_alpha": krippendorff.alpha(data, level_of_measurement="ordinal"),
                     "exact_agreement": float((data[0] == data[1]).mean())})
    return pd.DataFrame(rows)


def figure(main):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for ax, m, title in zip(axes, METRICS, ["Sentence BLEU", "ROUGE-L F1"]):
        x = np.arange(len(DIMS))
        for k, (t, col, mk) in enumerate([("bug", "#F28E2B", "o"), ("style", "#4E79A7", "s")]):  # Tableau colors (color-blind safe)
            r = main[(main.metric == m) & (main.quantity == t)].set_index("dimension").loc[DIMS]
            ax.errorbar(x + (k - 0.5) * 0.25, r.estimate,
                        yerr=[r.estimate - r.ci_low, r.ci_high - r.estimate],
                        fmt=mk, capsize=4, color=col, label=t)
        ax.axhline(0, color="grey", lw=0.8)
        ax.set_xticks(x, [d.capitalize() for d in DIMS])
        ax.set_title(title)
    axes[0].set_ylabel("Spearman's ρ (95% CI)")
    axes[0].legend(title="Comment type")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_rho.png"), dpi=300)


def main():
    items = pd.read_csv(os.path.join(OUT, "items.csv"))
    lab = pd.read_csv(os.path.join(OUT, "labels_final.csv"))
    items = items.merge(lab[["item_id", "final"]], on="item_id").rename(columns={"final": "type"})
    items = compute_metrics(items)
    items.drop(columns=["diff"]).to_csv(os.path.join(OUT, "metrics.csv"), index=False,
                                         encoding="utf-8")

    main_rows = typed_analysis(items, "all systems")
    main_rows += typed_analysis(items[~items.system.isin(NON_LLM)], "LLM-based systems only")
    main = pd.DataFrame(main_rows)
    main.to_csv(os.path.join(OUT, "results_main.csv"), index=False)

    pooled = pd.DataFrame(pooled_analysis(items, "all 837 comments")
                          + pooled_analysis(items[items.type.isin(["bug", "style"])],
                                            "bug+style comments"))
    pooled.to_csv(os.path.join(OUT, "results_pooled.csv"), index=False)

    tbs = pd.crosstab(items.system, items.type, margins=True)
    tbs.to_csv(os.path.join(OUT, "type_by_system.csv"))
    alpha = annotator_alpha()
    alpha.to_csv(os.path.join(OUT, "annotator_alpha.csv"), index=False)
    figure(main[main.subset == "all systems"])

    desc = items.groupby("type")[["bleu", "rougeL"] + DIMS].agg(["mean", "std", "median"])
    desc.to_csv(os.path.join(OUT, "descriptives_by_type.csv"))
    zero = items.groupby("type")["bleu"].apply(lambda s: float((s == 0).mean()))

    info = {"run_date": str(date.today()), "python": platform.python_version(),
            "sacrebleu": sacrebleu.__version__, "rouge_score": getattr(rouge_score, "__version__", "0.1.2"),
            "scipy": scipy.__version__, "numpy": np.__version__,
            "krippendorff": getattr(krippendorff, "__version__", "0.9.0"),
            "pandas": pd.__version__, "bootstrap": {"B": B, "seed": SEED, "type": "cluster by change"},
            "platform": platform.platform(), "processor": platform.processor()}
    json.dump(info, open(os.path.join(OUT, "run_info.json"), "w"), indent=1)

    pd.set_option("display.width", 200)
    print(items.type.value_counts().to_dict())
    print(tbs)
    print(desc.round(2))
    print("share of BLEU == 0 by type:", zero.round(3).to_dict())
    print(main.round(3).to_string())
    print(pooled.round(3).to_string())
    print(alpha.round(3))


if __name__ == "__main__":
    main()
