"""Step 2b: merge the two labeling runs (paper Section III-C, Step 2).

Final label = the common label if prompt 1 and prompt 2 agree, else 'other'.
Missing or invalid answers are listed (protocol: ask again once; if still
invalid -> 'other').
Writes out/labels_final.csv and out/check_sample_50.csv (seed 42: 20 bug,
20 style, 10 other) plus a blind sheet for the author:
  ../author_check_50.xlsx (no model labels shown).
"""
import glob
import json
import os

import krippendorff
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
VALID = {"bug", "style", "other"}
SEED = 42


def read_run(prefix):
    files = sorted(glob.glob(os.path.join(OUT, "labels", f"{prefix}_part*.csv")))
    d = pd.concat([pd.read_csv(f, dtype=str) for f in files], ignore_index=True)
    d["label"] = d["label"].str.strip().str.lower()
    return d.drop_duplicates("item_id", keep="first").set_index("item_id")["label"]


def main():
    man = json.load(open(os.path.join(OUT, "label_batches", "manifest.json"), encoding="utf-8"))
    all_ids = [i for m in man for i in m["item_ids"]]
    p1, p2 = read_run("p1"), read_run("p2")
    lab = pd.DataFrame(index=sorted(all_ids))
    lab["p1"] = p1.reindex(lab.index)
    lab["p2"] = p2.reindex(lab.index)
    for c in ["p1", "p2"]:
        bad = lab[~lab[c].isin(VALID)]
        print(f"{c}: missing/invalid = {len(bad)}", list(bad.index[:20]))
        lab.loc[~lab[c].isin(VALID), c] = "other"
    lab["final"] = np.where(lab.p1 == lab.p2, lab.p1, "other")
    lab["prompts_disagree"] = lab.p1 != lab.p2
    lab.index.name = "item_id"
    lab.to_csv(os.path.join(OUT, "labels_final.csv"), encoding="utf-8")

    codes = {"bug": 0, "style": 1, "other": 2}
    a = krippendorff.alpha(np.array([lab.p1.map(codes), lab.p2.map(codes)], dtype=float),
                           level_of_measurement="nominal")
    print("prompt1 counts:", lab.p1.value_counts().to_dict())
    print("prompt2 counts:", lab.p2.value_counts().to_dict())
    print("prompts disagree:", int(lab.prompts_disagree.sum()), "/", len(lab))
    print("nominal alpha prompt1 vs prompt2:", round(a, 3))
    print("final counts:", lab.final.value_counts().to_dict())

    # 50-comment author check: 20 bug, 20 style, 10 other, seed 42
    items = pd.read_csv(os.path.join(OUT, "items.csv")).set_index("item_id")
    parts = []
    for t, n in [("bug", 20), ("style", 20), ("other", 10)]:
        pool = lab[lab.final == t]
        parts.append(pool.sample(n=min(n, len(pool)), random_state=SEED))
    s = pd.concat(parts).sample(frac=1, random_state=SEED)
    s = s.join(items[["change_id", "diff", "comment"]])
    s[["change_id", "p1", "p2", "final"]].to_csv(os.path.join(OUT, "check_sample_50.csv"),
                                                encoding="utf-8")
    if os.path.exists(os.path.join(OUT, "author_check_result.csv")):
        return  # the check is already done; do not write a new blind sheet
    blind = s[["diff", "comment"]].copy()
    blind.insert(0, "no", range(1, len(blind) + 1))
    blind["your_label (bug/style/other)"] = ""
    path = os.path.join(HERE, "..", "author_check_50.xlsx")
    blind.reset_index()[["no", "item_id", "diff", "comment", "your_label (bug/style/other)"]] \
        .to_excel(path, index=False, sheet_name="check")
    format_sheet(path)
    print("check sample:", s.final.value_counts().to_dict())


def format_sheet(path):
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = load_workbook(path)
    ws = wb["check"]
    for col, w in zip("ABCDE", [5, 9, 80, 60, 16]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in ws[1]:
        c.font = Font(bold=True)
    fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="list", formula1='"bug,style,other"', allow_blank=True)
    ws.add_data_validation(dv)
    for r in range(2, ws.max_row + 1):
        ws[f"E{r}"].fill = fill
        dv.add(f"E{r}")
    ws.freeze_panes = "C2"
    g = wb.create_sheet("definitions", 0)
    text = [
        "Choose one label in column E of sheet 'check' for each comment (read the diff and the comment).",
        "bug = the comment points to a possible problem in program behavior (wrong condition, crash, wrong result).",
        "style = it only asks for a change in naming, formatting or readability, without changing behavior.",
        "other = general question, praise, or a summary that names no specific problem; ALSO comments that combine bug and style.",
        "A question that points to a possible problem counts as bug or style.",
        "",
        "اختر تصنيفًا واحدًا في العمود E لكل تعليق:",
        "bug = مشكلة محتملة في سلوك البرنامج (شرط خاطئ، crash، نتيجة خاطئة).",
        "style = تسمية أو تنسيق أو سهولة قراءة فقط، دون تغيير السلوك.",
        "other = سؤال عام أو مدح أو وصف للتغيير بلا مشكلة محددة، والتعليقات التي تجمع bug وstyle.",
        "السؤال الذي يشير إلى مشكلة يُصنَّف حسب المشكلة.",
    ]
    for i, t in enumerate(text, 1):
        g.cell(row=i, column=1, value=t)
    g.column_dimensions["A"].width = 120
    wb.save(path)


if __name__ == "__main__":
    main()
