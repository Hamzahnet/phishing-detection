import pandas as pd

df = pd.read_csv("dataset_phishing.csv")

features = [c for c in df.columns if c not in ("url", "status")]

print(len(features))

with open("features_glossary.md", "w") as f:
    f.write("| # | feature | group | plain-English meaning |\n")
    f.write("|---|---|---|---|\n")
    for i, name in enumerate(features, start=1):
        f.write(f"| {i} | {name} |  |  |\n")