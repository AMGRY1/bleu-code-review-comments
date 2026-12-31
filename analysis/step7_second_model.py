"""Step 7: robustness check with a second labeling model (gpt-6.1-sol, OpenAI, Codex CLI 0.160.0, 31 December 2026).

Same batches, same two prompts and same merging rule as the main labels. Reports the agreement of the second model with
the main labels (837), the author (50) and the second coder (180), and repeats the BLEU / ROUGE-L analysis (step 3) and
the partial correlations (step 5) with the labels of the second model. The main labels are not changed.
Input: out/second_model/labels/*.csv, out/metrics.csv. Outputs in out/second_model/.
"""
import glob
import os

import krippendorff
import numpy as np
import pandas as pd

import step3_analysis as s3
import step5_partial_length as s5

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SM = os.path.join(OUT, "second_model")
CODES = {"bug": 0, "style": 1, "other": 2}


def alpha(a, b):
    return krippendorff.alpha(np.array([a.map(CODES), b.map(CODES)], float), level_of_measurement="nominal")


def read(prompt):
    d = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob(os.path.join(SM, "labels", f"{prompt}_*.csv")))])
    assert d.item_id.is_unique
    return d.set_index("item_id").label


def main():
    df = pd.read_csv(os.path.join(OUT, "metrics.csv"))
    lab = pd.DataFrame({"p1": read("p1"), "p2": read("p2")}).reindex(df.item_id)
    print("missing or invalid:", int((~lab.isin(list(CODES))).sum().sum()))
    lab = lab.where(lab.isin(list(CODES)), "other")
    lab["final"] = np.where(lab.p1 == lab.p2, lab.p1, "other")
    lab.to_csv(os.path.join(SM, "labels_final_second_model.csv"))
    rows = [("prompt 1 vs prompt 2", len(lab), (lab.p1 == lab.p2).mean(), alpha(lab.p1, lab.p2))]
    first = df.set_index("item_id").type
    rows.append(("vs main labels", len(lab), (lab.final == first).mean(), alpha(lab.final, first)))
    for name, file, col in [("vs author", "author_check_result.csv", "author"), ("vs second coder", "second_coder_result.csv", "coder2")]:
        h = pd.read_csv(os.path.join(OUT, file)).set_index("item_id")[col]
        m = lab.final.reindex(h.index)
        rows.append((name, len(h), (m == h).mean(), alpha(m, h)))
    agr = pd.DataFrame(rows, columns=["comparison", "n", "agreement", "nominal_alpha"])
    agr.to_csv(os.path.join(SM, "agreement.csv"), index=False)
    print(agr.round(3).to_string())
    print("counts:", lab.final.value_counts().to_dict())
    print(pd.crosstab(first, lab.final))

    df["type"] = lab.final.to_numpy()
    df["length"] = df.comment.astype(str).str.split().str.len()
    llm = ~df.system.isin(s3.NON_LLM)
    res = pd.DataFrame(s5.analyse(df, "all systems") + s5.analyse(df[llm], "LLM-based systems only"))
    res.to_csv(os.path.join(SM, "results_second_model.csv"), index=False)
    print(df[llm].type.value_counts().to_dict())
    print(res.round(3).to_string())


if __name__ == "__main__":
    main()
