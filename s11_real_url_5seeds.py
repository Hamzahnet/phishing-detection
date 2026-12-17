import pandas as pd
import re
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from extract_url_features import extract_features

SEEDS = [1, 7, 42, 99, 123]

df = pd.read_csv('dataset_phishing.csv')
X = df['url'].apply(extract_features).apply(pd.Series)
y = df['status'].map({'legitimate': 0, 'phishing': 1})
urls = df['url']

def is_ip(host):
    return re.match(r"^\d+(\.\d+){3}", host) is not None

def merge_first_two_labels(url):
    host = urlparse(url).netloc
    parts = host.split('.')
    if is_ip(host) or len(parts) < 3:
        return None
    new_host = parts[0] + parts[1] + '.' + '.'.join(parts[2:])
    return url.replace(host, new_host, 1)

def dot_to_hyphen(url):
    host = urlparse(url).netloc
    if is_ip(host) or host.count('.') < 2:
        return None
    return url.replace(host, host.replace('.', '-', 1), 1)

def strip_path_dots(url):
    p = urlparse(url)
    if '.' not in p.path:
        return None
    return url.replace(p.path, p.path.replace('.', ''), 1)

ATTACKS = {"merge": merge_first_two_labels,
           "hyphen": dot_to_hyphen,
           "path_dots": strip_path_dots}

def features_of(url_series):
    return url_series.apply(extract_features).apply(pd.Series)[X.columns]

def make_twins(attack, u_tr, y_tr):
    return features_of(u_tr[y_tr == 1].apply(attack).dropna())

def evasion(model, attack, u_te, y_te):
    atk_urls = u_te[y_te == 1].apply(attack).dropna()
    before = model.predict(X.loc[atk_urls.index])
    after = model.predict(features_of(atk_urls))
    caught = (before == 1).sum()
    evaded = ((before == 1) & (after == 0)).sum()
    return evaded, caught

rows = []
for seed in SEEDS:
    print("Seed", seed)
    X_tr, X_te, y_tr, y_te, u_tr, u_te = train_test_split(
        X, y, urls, test_size=0.2, random_state=seed)
    tw_merge = make_twins(merge_first_two_labels, u_tr, y_tr)
    tw_hyph = make_twins(dot_to_hyphen, u_tr, y_tr)
    configs = {"original": [],
               "hardened_merge": [tw_merge],
               "hardened_mixed": [tw_merge, tw_hyph]}
    for name, twins in configs.items():
        X_aug = pd.concat([X_tr] + twins)
        y_aug = list(y_tr) + [1] * sum(len(t) for t in twins)
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_aug, y_aug)
        pred = model.predict(X_te)
        tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()
        row = {"seed": seed, "model": name,
               "accuracy": accuracy_score(y_te, pred),
               "recall": recall_score(y_te, pred), "FP": fp, "FN": fn}
        for atk_name, atk in ATTACKS.items():
            ev, caught = evasion(model, atk, u_te, y_te)
            row[f"{atk_name}_evaded"] = ev
            row[f"{atk_name}_rate"] = ev / caught
        rows.append(row)

results = pd.DataFrame(rows)
results.to_csv('results_real_url_5seeds.csv', index=False)

g = results.groupby("model", sort=False)
print("\nMean over 5 splits:")
print(g[["accuracy", "recall", "FP", "FN",
         "merge_rate", "hyphen_rate", "path_dots_rate"]].mean().round(4))
print("\nSpread (std):")
print(g[["accuracy", "merge_rate", "hyphen_rate", "path_dots_rate"]].std().round(4))