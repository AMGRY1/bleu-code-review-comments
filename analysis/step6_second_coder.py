"""Step 6: agreement of the second human coder with the final model labels (180 comments, 60 per label)."""
import os

import krippendorff
import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CODES = {"bug": 0, "style": 1, "other": 2}
d = pd.read_csv(os.path.join(OUT, "second_coder_result.csv"))
alpha = krippendorff.alpha(np.array([d.final.map(CODES), d.coder2.map(CODES)], float), level_of_measurement="nominal")
print("n =", len(d), "| agreement =", round((d.final == d.coder2).mean(), 3), "| nominal alpha =", round(alpha, 3))
print(pd.crosstab(d.final, d.coder2))
