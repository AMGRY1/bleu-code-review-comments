"""Fig. 1: analysis pipeline, drawn for one IEEE column (vertical flow)."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
steps = [
    ("1. Data", "CRScore ratings: 98 Python changes,\n837 AI comments + one human reference each"),
    ("2. Type labels", "LLM, two prompts: bug / style / other\n(disagreement → other); human checks: 50 + 180"),
    ("3. Metrics", "Sentence BLEU (sacreBLEU) and ROUGE-L F1\nagainst the reference"),
    ("4. Correlation", "Spearman’s ρ per type × dimension;\ncluster bootstrap 95% CI (1,000, seed 42)"),
    ("5. Comparison", "Δ = ρ(style) − ρ(bug); baselines: pooled,\nROUGE-L, LLM-only; check: comment length"),
]
fig, ax = plt.subplots(figsize=(3.4, 4.6))
ax.set_xlim(0, 1)
ax.set_ylim(0, len(steps))
ax.axis("off")
h, gap = 0.80, 1.0
for k, (head, body) in enumerate(steps):
    y = len(steps) - (k + 1) * gap + (gap - h) / 2
    ax.add_patch(FancyBboxPatch((0.02, y), 0.96, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc="#EAF0FA", ec="#2B4C8C", lw=1.0))
    ax.text(0.5, y + h - 0.08, head, ha="center", va="top", fontsize=7.5, weight="bold",
            color="#1F3A6E")
    ax.text(0.5, y + 0.08, body, ha="center", va="bottom", fontsize=6.5, color="black",
            linespacing=1.25)
    if k < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((0.5, y), (0.5, y - (gap - h)), arrowstyle="-|>",
                                     mutation_scale=8, color="#2B4C8C", lw=1.0))
fig.savefig(os.path.join(HERE, "fig_pipeline.png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
print("saved fig_pipeline.png")
