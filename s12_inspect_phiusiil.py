import pandas as pd

df = pd.read_csv('PhiUSIIL_Phishing_URL_Dataset.csv')
print(df.shape)
print(df.columns.tolist())
print(df['label'].value_counts())
print(df['URL'].head())
print("duplicate URLs:", df['URL'].duplicated().sum())