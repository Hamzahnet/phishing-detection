import pandas as pd
from urllib.parse import urlparse

df = pd.read_csv("dataset_phishing.csv")

def v1(u):
    # all "com" in the url, minus 1 if the host ends in .com (the real ending)
    host = urlparse(u).hostname or ""
    return u.count("com") - (1 if host.endswith(".com") else 0)

def v2(u):
    # all "com" in the url, minus the LAST ".com" found anywhere
    if ".com" in u:
        i = u.rfind(".com")
        u = u[:i] + u[i + 4:]
    return u.count("com")

def v3(u):
    low = u.lower()
    host = urlparse(u).hostname or ""
    return low.count("com") - (1 if host.lower().endswith(".com") else 0)

print("v3:", f"{(df['url'].apply(v3) == df['nb_com']).mean():.1%}")
print("v1:", f"{(df['url'].apply(v1) == df['nb_com']).mean():.1%}")
print("v2:", f"{(df['url'].apply(v2) == df['nb_com']).mean():.1%}")

only_v3_wrong = df[(df["url"].apply(v3) != df["nb_com"]) & (df["url"].apply(v2) == df["nb_com"])]
print(len(only_v3_wrong), "rows where v3 is wrong but v2 is right")

for i in only_v3_wrong.index[:8]:
    u = df.loc[i, "url"]
    print(repr(u))
    print("  v3:", v3(u), "  v2:", v2(u), "  dataset:", df.loc[i, "nb_com"])