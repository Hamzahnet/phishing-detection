import pandas as pd

df = pd.read_csv("dataset_phishing.csv")

a = df["url"].apply(lambda u: u.count(" "))                    # idea 1: literal spaces
b = df["url"].apply(lambda u: u.count(" ") + u.count("%20"))   # idea 2: spaces and "%20"

print("idea 1 match:", f"{(a == df['nb_space']).mean():.1%}")
print("idea 2 match:", f"{(b == df['nb_space']).mean():.1%}")

# show a few rows where idea 1 is wrong
bad = df[a != df["nb_space"]]
for i in bad.index[:3]:
    print(repr(df.loc[i, "url"]))
    print("mine:", a[i], " dataset:", df.loc[i, "nb_space"])