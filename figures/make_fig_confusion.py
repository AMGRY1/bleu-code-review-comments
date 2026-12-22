"""Fig. 2: confusion matrix, model labels vs the author's labels (50 checked comments).

Reads analysis/out/author_check_result.csv (written by step4_author_check.py).
Colors: ColorBrewer 'Blues' (color-blind safe), counts printed in every cell.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "analysis", "out")
order = ["bug", "style", "other"]
d = pd.read_csv(os.path.join(OUT, "author_check_result.csv"))
cm = pd.crosstab(d.final, d.author).reindex(index=order, columns=order, fill_value=0)

fig, ax = plt.subplots(figsize=(2.9, 2.5))
ax.imshow(cm.values, cmap="Blues", vmin=0, vmax=cm.values.max())
for i in range(3):
    for j in range(3):
        v = cm.values[i, j]
        ax.text(j, i, str(v), ha="center", va="center", fontsize=10,
                color="white" if v > cm.values.max() / 2 else "black")
ax.set_xticks(range(3), order)
ax.set_yticks(range(3), order)
ax.set_xlabel("Author label")
ax.set_ylabel("Model label (final)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_confusion.png"), dpi=300)
print(cm)
