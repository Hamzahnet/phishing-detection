import pandas as pd
import re
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from extract_url_features import extract_features

df = pd.read_csv('dataset_phishing.csv')
X = df['url'].apply(extract_features).apply(pd.Series)
y = df['status'].map({'legitimate': 0, 'phishing': 1})
urls = df['url']

def merge_first_two_labels(url):
    """Remove one dot by merging the first two parts of the host:
    login.secure.example.com -> loginsecure.example.com"""
    host = urlparse(url).netloc
    if re.match(r"^\d+(\.\d+){3}", host):
        return None
    parts = host.split('.')
    if len(parts) < 3:
        return None
    new_host = parts[0] + parts[1] + '.' + '.'.join(parts[2:])
    return url.replace(host, new_host, 1)

X_tr, X_te, y_tr, y_te, u_tr, u_te = train_test_split(
    X, y, urls, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_tr, y_tr)

phish_urls = u_te[y_te == 1]
new_urls = phish_urls.apply(merge_first_two_labels).dropna()
before = model.predict(X.loc[new_urls.index])
new_X = new_urls.apply(extract_features).apply(pd.Series)[X.columns]
after = model.predict(new_X)

print("Phishing test URLs:", len(phish_urls))
print("Could be attacked (host has a dot to merge):", len(new_urls))
print("Caught before:", (before == 1).sum())
print("Evaded after real-URL attack:", ((before == 1) & (after == 0)).sum())