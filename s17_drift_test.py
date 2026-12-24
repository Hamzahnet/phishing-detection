import pandas as pd
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import recall_score
from extract_url_features import extract_features

def features_of(urls):
    return urls.apply(extract_features).apply(pd.Series)

# 1. train the Kaggle model (same as model A in s15)
k = pd.read_csv("dataset_phishing.csv")
Xk = features_of(k["url"])
yk = k["status"].map({"legitimate": 0, "phishing": 1})
Xk_tr, Xk_te, yk_tr, yk_te = train_test_split(Xk, yk, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xk_tr, yk_tr)

# 2. reference: recall on its own Kaggle test set
print(f"Kaggle test recall: {recall_score(yk_te, model.predict(Xk_te)):.1%}")

# 3. load the OpenPhish snapshot (all phishing, so label = 1)
with open("data/openphish_2026-12-24.txt", encoding="utf-8") as f:
    urls = [line.strip() for line in f if line.strip()]
o = pd.DataFrame({"url": urls})
Xo = features_of(o["url"])[Xk.columns]
o["caught"] = model.predict(Xo)          # 1 = flagged as phishing

# 4. overall recall on modern phishing
print(f"OpenPhish recall (all 300): {o['caught'].mean():.1%}")

# 5. break it down by group
o["has_path"] = o["url"].apply(lambda u: len(urlparse(u).path) > 1)
o["https"] = o["url"].str.startswith("https")
o["pages_dev"] = o["url"].apply(lambda u: (urlparse(u).hostname or "").endswith("pages.dev"))

for col in ["has_path", "https", "pages_dev"]:
    print(f"\nRecall by {col}:")
    print(o.groupby(col)["caught"].agg(["mean", "count"]).round(3))