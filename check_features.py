import pandas as pd
from extract_url_features import extract_features
import re

df = pd.read_csv("dataset_phishing.csv")
mine = df["url"].apply(extract_features).apply(pd.Series)

for col in mine.columns:
    print(col, f"{(abs(mine[col] - df[col]) < 1e-6).mean():.1%}")

def show(col, n=6):
    bad = df[abs(mine[col] - df[col]) >= 1e-6]
    print(col, len(bad), "rows differ")
    for i in bad.index[:n]:
        print(repr(df.loc[i, "url"]))
        print("  mine:", mine.loc[i, col], "  dataset:", df.loc[i, col])

for n in range(4, 10):
    guess = df["url"].apply(
        lambda u: 1 if re.search(rf"[0-9a-fA-F]{{{n},}}", u) or re.search(r"\d{1,3}(\.\d{1,3}){3}", u) else 0
    )
    print(n, f"{(guess == df['ip']).mean():.1%}")