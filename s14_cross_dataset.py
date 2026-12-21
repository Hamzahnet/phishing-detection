import pandas as pd
from urllib.parse import urlparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from extract_url_features import extract_features

# Train on all of Kaggle, using my 43 extractor features
k = pd.read_csv('dataset_phishing.csv')
Xk = k['url'].apply(extract_features).apply(pd.Series)
yk = k['status'].map({'legitimate': 0, 'phishing': 1})
model = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xk, yk)

# Test on a random 20,000 PhiUSIIL URLs (label flipped so 1 = phishing)
p = pd.read_csv('PhiUSIIL_Phishing_URL_Dataset.csv').drop_duplicates(subset='URL')
p = p.sample(20000, random_state=42)
yp = 1 - p['label']
Xp = p['URL'].apply(extract_features).apply(pd.Series)[Xk.columns]

def report(name, X, y):
    pred = model.predict(X)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    print(f"{name}: n={len(y)} acc={accuracy_score(y, pred):.4f} "
          f"recall={recall_score(y, pred):.4f} FP={fp} FN={fn}")

report("PhiUSIIL sample (all URLs)", Xp, yp)
nopath = p['URL'].apply(lambda u: len(urlparse(u).path) <= 1)
report("PhiUSIIL sample (no-path URLs only)", Xp[nopath], yp[nopath])