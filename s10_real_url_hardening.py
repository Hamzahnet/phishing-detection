import pandas as pd
import re
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from extract_url_features import extract_features

df = pd.read_csv('dataset_phishing.csv')
X = df['url'].apply(extract_features).apply(pd.Series)
y = df['status'].map({'legitimate': 0, 'phishing': 1})
urls = df['url']

def merge_first_two_labels(url):
    host = urlparse(url).netloc
    if re.match(r"^\d+(\.\d+){3}", host):
        return None
    parts = host.split('.')
    if len(parts) < 3:
        return None
    new_host = parts[0] + parts[1] + '.' + '.'.join(parts[2:])
    return url.replace(host, new_host, 1)

def features_of(url_series):
    return url_series.apply(extract_features).apply(pd.Series)[X.columns]

X_tr, X_te, y_tr, y_te, u_tr, u_te = train_test_split(
    X, y, urls, test_size=0.2, random_state=42)

# attack set: TEST phishing URLs only
test_new_urls = u_te[y_te == 1].apply(merge_first_two_labels).dropna()
test_new_X = features_of(test_new_urls)
test_old_X = X.loc[test_new_urls.index]

# twins: TRAIN phishing URLs only (no leakage)
train_twin_urls = u_tr[y_tr == 1].apply(merge_first_two_labels).dropna()
twin_X = features_of(train_twin_urls)
X_aug = pd.concat([X_tr, twin_X])
y_aug = list(y_tr) + [1] * len(twin_X)

def report(name, model):
    pred = model.predict(X_te)
    tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()
    before = model.predict(test_old_X)
    after = model.predict(test_new_X)
    evaded = ((before == 1) & (after == 0)).sum()
    print(f"{name}: acc {accuracy_score(y_te, pred):.4f} | "
          f"recall {recall_score(y_te, pred):.4f} | FP {fp} | FN {fn} | "
          f"evaded {evaded} of {(before == 1).sum()}")

original = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_tr, y_tr)
hardened = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_aug, y_aug)

print("Twins added to training:", len(twin_X))
report("Original", original)
report("Hardened", hardened)

def dot_to_hyphen(url):
    host = urlparse(url).netloc
    if re.match(r"^\d+(\.\d+){3}", host) or host.count('.') < 2:
        return None
    return url.replace(host, host.replace('.', '-', 1), 1)

def drop_www(url):
    host = urlparse(url).netloc
    if not host.startswith('www.'):
        return None
    return url.replace(host, host[4:], 1)

def strip_path_dots(url):
    p = urlparse(url)
    if '.' not in p.path:
        return None
    return url.replace(p.path, p.path.replace('.', ''), 1)

def make_twins(attack):
    t_urls = u_tr[y_tr == 1].apply(attack).dropna()
    return features_of(t_urls)

twins_a = make_twins(merge_first_two_labels)
twins_b = make_twins(dot_to_hyphen)
X_aug2 = pd.concat([X_tr, twins_a, twins_b])
y_aug2 = list(y_tr) + [1] * (len(twins_a) + len(twins_b))
hardened2 = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_aug2, y_aug2)

report("Hardened (merge + hyphen)", hardened2)

MODELS_TO_TEST = [("Original", original),
                  ("Hardened (merge only)", hardened),
                  ("Hardened (merge + hyphen)", hardened2)]

def test_attack(name, attack):
    atk_urls = u_te[y_te == 1].apply(attack).dropna()
    atk_X = features_of(atk_urls)
    old_X = X.loc[atk_urls.index]
    for label, model in MODELS_TO_TEST:
        b = model.predict(old_X)
        a = model.predict(atk_X)
        print(f"{name} | {label}: evaded {((b == 1) & (a == 0)).sum()} of {(b == 1).sum()}")

test_attack("merge_first_two", merge_first_two_labels)
test_attack("dot_to_hyphen", dot_to_hyphen)
test_attack("strip_path_dots (held out)", strip_path_dots)