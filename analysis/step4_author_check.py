"""Step 2c: agreement between the author and the model labels (paper Section III-E).

Reads the author's labels from out/author_check_result.csv (column 'author') and the model labels from
out/check_sample_50.csv, then reports nominal Krippendorff's alpha,
percent agreement and a confusion table.
"""
import os

import krippendorff
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CODES = {"bug": 0, "style": 1, "other": 2}

author = pd.read_csv(os.path.join(OUT, "author_check_result.csv"))[["item_id", "author"]]
model = pd.read_csv(os.path.join(OUT, "check_sample_50.csv"))
d = author[["item_id", "author"]].merge(model[["item_id", "final"]], on="item_id")
bad = d[~d.author.isin(CODES)]
if len(bad):
    raise SystemExit(f"{len(bad)} rows without a valid label (bug/style/other): rows {list(bad.index + 2)}")
alpha = krippendorff.alpha(np.array([d.author.map(CODES), d.final.map(CODES)], float),
                           level_of_measurement="nominal")
print("n =", len(d), "| agreement =", round((d.author == d.final).mean(), 3),
      "| nominal alpha =", round(alpha, 3))
print(pd.crosstab(d.final, d.author, rownames=["model"], colnames=["author"]))
