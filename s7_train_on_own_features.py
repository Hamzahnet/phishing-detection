import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from extract_url_features import extract_features

df = pd.read_csv("dataset_phishing.csv")
y = df["status"].map({"legitimate": 0, "phishing": 1})

# features computed by YOUR extractor from the raw URL text
mine = df["url"].apply(extract_features).apply(pd.Series)

# the same columns, taken from the dataset's own precomputed values
theirs = df[list(mine.columns)]

for name, X in [("my extractor", mine), ("dataset values", theirs)]:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)
    print(name, "accuracy:", round(accuracy_score(y_test, rf.predict(X_test)), 4))