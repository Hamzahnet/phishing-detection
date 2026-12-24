import pandas as pd
from urllib.parse import urlparse
from extract_url_features import extract_features

# 1. load the snapshot into a DataFrame with one column called "url"
with open("data/openphish_2026-12-24.txt", encoding="utf-8") as f:
    urls = [line.strip() for line in f if line.strip()]
df = pd.DataFrame({"url": urls})

# 2. how many URLs, and how many unique URLs
print("URLs:", len(df))
print("Unique URLs:", df["url"].nunique())

# 3. hostname of each URL, and how many unique hostnames
df["host"] = df["url"].apply(lambda u: urlparse(u).hostname or "")
print("Unique hostnames:", df["host"].nunique())

# 4. share of URLs that have a path
df["has_path"] = df["url"].apply(lambda u: len(urlparse(u).path) > 1)
print(f"Share with a path: {df['has_path'].mean():.1%}")

# 5. share that start with https
df["https"] = df["url"].str.startswith("https")
print(f"Share with https: {df['https'].mean():.1%}")

# 6. platform = last two parts of the hostname, top 5 most common
df["platform"] = df["host"].apply(lambda h: ".".join(h.split(".")[-2:]))
print("\nTop 5 platforms:")
print(df["platform"].value_counts().head(5))

# 7. crash test: run the extractor on every URL
features = df["url"].apply(extract_features).apply(pd.Series)
print("\nFeature table shape:", features.shape)