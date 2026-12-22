import pandas as pd
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from extract_url_features import extract_features

def features_of(urls):
    return urls.apply(extract_features).apply(pd.Series)

#kaggle dataset: 11,430 URLs, 80/20 split
k = pd.read_csv('dataset_phishing.csv')
Xk = features_of(k['url'])
yk = k['status'].map({'legitimate': 0, 'phishing': 1})
Xk_tr, Xk_te, yk_tr, yk_te = train_test_split(Xk, yk, test_size=0.2, random_state=42)


# PhiUSIIL: 30,000 random URLs, label flipped so 1 = phishing, 80/20 split
p = pd.read_csv('PhiUSIIL_Phishing_URL_Dataset.csv').drop_duplicates(subset='URL')
p = p.sample(30000, random_state=42)
Xp = features_of(p['URL'])[Xk.columns]
yp = 1 - p['label']
nopath = p['URL'].apply(lambda u: len(urlparse(u).path) <= 1)
Xp_tr, Xp_te, yp_tr, yp_te, nopath_tr, nopath_te = train_test_split(
    Xp, yp, nopath, test_size=0.2, random_state=42)

# Model A: Kaggle only. Model B: Kaggle + PhiUSIIL training data
A = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xk_tr, yk_tr)
B = RandomForestClassifier(n_estimators=100, random_state=42).fit(
    pd.concat([Xk_tr, Xp_tr]), pd.concat([yk_tr, yp_tr]))

def report(name, model, X, y):
    pred = model.predict(X)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    print(f"{name:<26} n={len(y):<6} acc={accuracy_score(y, pred):.4f} "
          f"recall={recall_score(y, pred):.4f} FP={fp} FN={fn}")

tests = [("Kaggle test", Xk_te, yk_te),
         ("PhiUSIIL test (all)", Xp_te, yp_te),
         ("PhiUSIIL test (no-path)", Xp_te[nopath_te], yp_te[nopath_te])]

for label, model in [("A: trained on Kaggle only", A),
                     ("B: trained on Kaggle + PhiUSIIL", B)]:
    print("\n" + label)
    for name, X, y in tests:
        report(name, model, X, y)

kl = k.loc[Xk_te.index]
legit = kl[(yk_te == 0).values]
has_path = legit['url'].apply(lambda u: len(urlparse(u).path) > 1).values
for label, model in [("A", A), ("B", B)]:
    pred = model.predict(Xk_te.loc[legit.index])
    print(label, "legit URLs wrongly flagged, WITH path:", round(pred[has_path].mean(), 3),
          "| WITHOUT path:", round(pred[~has_path].mean(), 3))

is_https = legit['url'].str.startswith('https').values
for label, model in [("A", A), ("B", B)]:
    pred = model.predict(Xk_te.loc[legit.index])
    print(label, "legit wrongly flagged, HTTPS:", round(pred[is_https].mean(), 3),
          "| not HTTPS:", round(pred[~is_https].mean(), 3))