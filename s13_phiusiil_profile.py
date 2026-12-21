import pandas as pd
from urllib.parse import urlparse

def profile(url, phishing, name):
    d = pd.DataFrame({'URL': url, 'phishing': phishing})
    d['has_path'] = d['URL'].apply(lambda u: len(urlparse(u).path) > 1)
    d['is_https'] = d['URL'].str.startswith('https')
    d['length'] = d['URL'].str.len()
    print(f"\n{name}")
    print(d.groupby('phishing')[['has_path', 'is_https', 'length']].mean().round(3))

#dropping duplicates from the phiusiil dataset and flipping the label so one = phishing and zero = legitimate
p = pd.read_csv('PhiUSIIL_Phishing_URL_Dataset.csv').drop_duplicates(subset='URL')
profile(p['URL'], 1 - p['label'], "PhiUSIIL")

#comparison with the new dataset against the old kaggle one
k = pd.read_csv('dataset_phishing.csv')
profile(k['url'], k['status'].map({'legitimate': 0, 'phishing': 1}), "Kaggle")