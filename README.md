# BLEU and human ratings of AI-generated Python code review comments: bug versus style

Scripts, prompts, comment type labels and results of the paper *Automatic Metrics and Human Ratings of
AI-Generated Python Code Review Comments: Bug versus Style* (Ahmed Mohammed Jalal Ramadan, Karabük University).
One model labeled the comments; the author checked 50 and a second coder 180 of them
(`analysis/out/second_coder_result.csv`).

## Run
```
pip install -r requirements.txt
python analysis/step1_prepare.py          # ratings -> items, labeling batches
python analysis/step2_merge_labels.py     # merges the two labeling runs in analysis/out/labels
python analysis/step3_analysis.py         # BLEU, ROUGE-L, Spearman, cluster bootstrap (seed 42)
python analysis/step4_author_check.py     # agreement with the author's 50 labels
python analysis/step5_partial_length.py   # partial correlations controlling for comment length
python analysis/step6_second_coder.py     # agreement of the second coder with the model (180 comments)
python analysis/step7_second_model.py    # robustness check with the labels of a second model
python figures/make_fig_confusion.py
```
Labels were produced by Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code on 28 November 2026; the temperature was
not specified. Both prompts are in Appendix A of the paper. Prompt 1 = `labels/p1_*.csv`, prompt 2 = `labels/p2_*.csv`.

Robustness check (Section IV-F): a second model (`gpt-6.1-sol`, OpenAI, Codex CLI 0.160.0, high reasoning effort) labeled the
same batches with the same prompts on 31 December 2026 (`analysis/label_second_model.py`). Its labels, agreement values and
results are in `analysis/out/second_model/`. The main labels did not change.

## Data and licenses
- `data/`: human ratings from [CRScore](https://github.com/atharva-naik/CRScore) (commit 975129f, folder
  `human_study/phase2`), MIT license, copy in `data/LICENSE_CRScore`.
- The code changes in these files come from the CodeReviewer dataset (Li et al., ESEC/FSE 2022,
  doi 10.5281/zenodo.6900648, CC BY 4.0).
- Scripts and labels of this study: MIT license (`LICENSE`).
