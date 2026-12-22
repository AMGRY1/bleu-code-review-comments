"""Step 1: Data preparation (paper Section III-C, Step 1).

Reads the CRScore phase-2 Python rating files, links every AI-generated
comment to the reference comment (system 'msg') of the same code change,
removes empty/unrated comments, and writes:
  out/items.csv                 all rated AI comments with ratings + reference
  out/agreement_items.csv       64 AI comments rated by both annotators
  out/label_batches/batch_XX.md batches for the type labeler
                                (code change + comment ONLY: no ratings,
                                 no reference, no metric scores)
Run:  python step1_prepare.py
"""
import json
import os
import random

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "out")
SEED = 42
BATCH_CHANGES = 12  # code changes per labeling batch

DIMS = {"Rel (F)": "relevance", "Comp (R)": "comprehensiveness", "Con (P)": "conciseness"}


def load_main(fname, annotator):
    d = pd.read_csv(os.path.join(DATA, fname))
    # Each code change is a block that starts at the row holding the id.
    d["block"] = d["id"].notna().cumsum()
    for col in ["id", "index", "diff"]:
        d[col] = d.groupby("block")[col].transform("first")
    d["annotator"] = annotator
    return d


def build_items():
    parts = [load_main("py_atharva_review_qual_final.csv", "atharva"),
             load_main("py_marcus_review_qual_final.csv", "marcus")]
    rows = []
    for d in parts:
        rated = d[d["Rel (F)"].notna()]
        for cid, g in rated.groupby("id"):
            ref = g[g.system == "msg"]
            if len(ref) != 1:
                raise ValueError(f"change {cid}: {len(ref)} references")
            ref_text = str(ref.iloc[0]["review"])
            for _, r in g[g.system != "msg"].iterrows():
                if pd.isna(r["review"]) or not str(r["review"]).strip():
                    continue
                rows.append({
                    "change_id": int(cid),
                    "system": r["system"].replace("_pred", ""),
                    "annotator": r["annotator"],
                    "comment": str(r["review"]),
                    "reference": ref_text,
                    "diff": r["diff"],
                    **{v: int(r[k]) for k, v in DIMS.items()},
                })
    items = pd.DataFrame(rows)
    # a change must be rated by one annotator only in the main files
    assert items.groupby("change_id")["annotator"].nunique().max() == 1
    items = items.sort_values(["change_id", "system"]).reset_index(drop=True)
    items.insert(0, "item_id", [f"C{i+1:04d}" for i in range(len(items))])
    return items


def load_agree(fname):
    d = pd.read_csv(os.path.join(DATA, fname))
    d["block"] = d["id"].notna().cumsum()
    d["id"] = d.groupby("block")["id"].transform("first")
    d = d[d["Rel (F)"].notna() & d.system.notna()]
    return d.set_index(["id", "system"])[list(DIMS)]


def build_agreement(items):
    a = load_agree("phase2_agreement_annot_Atharva.csv")
    m = load_agree("phase2_agreement_annot_Marcus.csv")
    j = pd.merge(a, m, left_index=True, right_index=True,
                 suffixes=("_atharva", "_marcus")).reset_index()
    j = j[j.system != "msg"].copy()
    j["system"] = j["system"].str.replace("_pred", "")
    j["change_id"] = j["id"].astype(int)
    j = j.drop(columns="id")
    # link to item_id of the main data (the subset is part of the main data)
    key = items.set_index(["change_id", "system"])["item_id"]
    j["item_id"] = [key.get((c, s)) for c, s in zip(j.change_id, j.system)]
    return j


def write_batches(items):
    bdir = os.path.join(OUT, "label_batches")
    os.makedirs(bdir, exist_ok=True)
    rng = random.Random(SEED)
    changes = sorted(items.change_id.unique())
    rng.shuffle(changes)
    manifest = []
    for b in range(0, len(changes), BATCH_CHANGES):
        chunk = changes[b:b + BATCH_CHANGES]
        name = f"batch_{b // BATCH_CHANGES + 1:02d}.md"
        lines = []
        ids = []
        for cid in chunk:
            g = items[items.change_id == cid].sample(frac=1, random_state=SEED)
            lines.append(f"## Code change\n```diff\n{g.iloc[0]['diff']}\n```\n")
            for _, r in g.iterrows():
                lines.append(f"### Comment {r.item_id}\n{r.comment}\n")
                ids.append(r.item_id)
            lines.append("---\n")
        with open(os.path.join(bdir, name), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        manifest.append({"batch": name, "n": len(ids), "item_ids": ids})
    with open(os.path.join(bdir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    return manifest


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    items = build_items()
    items.to_csv(os.path.join(OUT, "items.csv"), index=False, encoding="utf-8")
    agree = build_agreement(items)
    agree.to_csv(os.path.join(OUT, "agreement_items.csv"), index=False, encoding="utf-8")
    man = write_batches(items)
    print("AI comments:", len(items), "| changes:", items.change_id.nunique())
    print(items.system.value_counts().to_dict())
    print("relevance dist:", items.relevance.value_counts().sort_index().to_dict())
    print("agreement AI items:", len(agree), "| linked:", agree.item_id.notna().sum(),
          "| changes:", agree.change_id.nunique())
    print("batches:", len(man), [m["n"] for m in man])
