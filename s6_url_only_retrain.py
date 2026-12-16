import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from extract_url_features import extract_features

df = pd.read_csv("dataset_phishing.csv")

# the 32 features your extractor can compute from a URL alone
cols = list(extract_features("http://example.com").keys())
X = df[cols]
y = df["status"].map({"legitimate": 0, "phishing": 1})

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)

print("features used:", len(cols))
print("accuracy:", round(accuracy_score(y_test, rf.predict(X_test)), 4))

# ceiling test: every URL-text column the dataset provides (features 1 to 55)
cols_all_url = list(df.columns[1:56])
X2 = df[cols_all_url]
X2_train, X2_test, y2_train, y2_test = train_test_split(X2, y, test_size=0.2, random_state=42)

rf2 = RandomForestClassifier(n_estimators=100, random_state=42)
rf2.fit(X2_train, y2_train)
print("ceiling, all URL-text columns:", len(cols_all_url), "features, accuracy:",
      round(accuracy_score(y2_test, rf2.predict(X2_test)), 4))

imp = pd.Series(rf2.feature_importances_, index=cols_all_url).sort_values(ascending=False)
built = set(cols)

print("\nTop 20 URL features by importance:")
for name, score in imp.head(20).items():
    status = "built" if name in built else "NOT BUILT"
    print(f"{name:28s} {score:.3f}  {status}")