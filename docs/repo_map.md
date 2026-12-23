# Repo map

| File | What it does (my words) |
|---|---|
| extract_url_features.py | takes raw URL and returns 43 numerical features from its text alone, such as dots, hyphens, length, digits and suspicious words. the features use the same names as kaggle datasets columns, and i checked that each matches the dataset 97.6-100% of the time. I built it because the dataset only provides precomputed features, and I needed to compute features for any new URL so I could attack URLs, test on a second dataset and deploy the model. The extractor only measures. The Random Forest decides phishing or legitimate.|

| check_features.py |check_features.py is my validation test for the feature extractor. It runs my extractor on every URL in the Kaggle dataset and prints, for each of my 43 features, how often it matches the dataset's stored value (97.6–100%). A helper function, show, lists the rows where a feature differs so I can see why, which is how I found the truncated URLs and the nb_com mismatch. For the ip feature the dataset doesn't document its rule, so I tested candidate rules (an IPv4 address or a hex string of length n) and kept the one that matched best.|

| s6_url_only_retrain.py | s6_url_only_retrain.py retrains the Random Forest using only the dataset's URL-text features and drops the features that need page content or outside lookups, because those can't be computed from a URL alone. With all 87 features the model scores 96.9%, but with URL-text features only it reaches about 91.5%. That is the realistic ceiling for a URL-only detector. The script also prints the top 20 feature importances, which show which URL properties matter most. These guided the evasion attacks I tested later.|

| s8_url_only_5models.py |Trains 5 models (LR, DT, GB, NN, RF) on 5 train/test splits using URL-only features. It attacks in feature space (lowers nb_dots by 1) and counts evasions, then repeats with hardened models.|

| s10_real_url_hardening.py | Edits real URL text (merge the first host labels, hyphen swap), recomputes features with my extractor, and retrains with attacked "twins" of the training phishing URLs. Seed 42: evasions fell from 36 of 713 to 3 of 719.|

| s11_real_url_5seeds.py | Repeats s10 over 5 splits, adds a held-out path_dots attack and mixed (merge + hyphen) hardening, and reports mean accuracy, recall, false positives and evasion rates.|

| s12_inspect_phiusiil.py | First look at the PhiUSIIL dataset: columns, labels, duplicates.|

| s13_phiusiil_profile.py | Profiles each class for path, HTTPS and URL length. Found that all PhiUSIIL legitimate URLs are bare HTTPS homepages.|

| s14_cross_dataset.py | Trains on Kaggle and tests on 20,000 PhiUSIIL URLs. Accuracy was about 0.81 and recall about 0.63.|

| s15_mixed_training.py | Compares model A (Kaggle only) and model B (Kaggle + PhiUSIIL), and breaks down false alarms by path and HTTPS.|

| train_model.py / predict.py | train_model.py is my first baseline from the early days of the project. It reads a small starter file, urls.csv, extracts six simple features from each URL (length, dots, https, special characters, digits, hyphens), splits the data 80/20, trains a Logistic Regression model, reports accuracy and a classification report on the held-out 20%, tests one example URL and saves the model as model.pkl. predict.py is the demo that goes with it: it loads model.pkl, extracts the same six features from a URL given on the command line, and prints Phishing or Legitimate with a confidence score. Together they proved the training-to-prediction path worked before I moved to the Kaggle dataset, the 43-feature extractor and Random Forest. Phase E will replace predict.py with the full pipeline behind a Flask API.|

| docs/experiment_log.md | Results and method for each phase.|

| docs/project_journey.md | The story of the project and the decisions I made.|