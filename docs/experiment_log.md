# Experiment log

Results record for the URL-only phishing detector. Every number here comes from a script in this repo; the script name is given next to each result so it can be re-run.

Dataset: `dataset_phishing.csv` (11,430 URLs, 50/50 legitimate/phishing). Train/test split 80/20. Random Forest uses `n_estimators=100, random_state=42` in every experiment; the "seed" only changes the train/test split.

---

## Phase A: URL feature extractor (15 to 16 Dec 2026)

Script: `extract_url_features.py`, checked with `check_features.py`.

- 43 features computed from the URL text alone.
- Each feature was compared with the dataset's own column. Match rate: 97.6% to 100% per feature.
- Known mismatches: 6 dataset URLs are stored truncated (`length_url`, `ratio_digits_url`, `punycode` 99.9%); `nb_com` 98.0%.

Accuracy by feature set (Random Forest, split seed 42):

| Features | Accuracy | Script |
|---|---|---|
| All 87 dataset features | 96.9% | earlier stages |
| All 55 URL-text columns (ceiling for URL-only) | 91.47% | `s6_url_only_retrain.py` |
| First 32 of my features | 86.61% | `s6_url_only_retrain.py` |
| My 43 features (dataset values) | 90.07% | `s6_url_only_retrain.py` |
| My 43 features (computed by my extractor) | 89.94% | `s7_train_on_own_features.py` |

---

## Phase B step 1: five models, five splits, URL-only features (17 Dec 2026)

Script: `s8_url_only_5models.py`. Output: `results_url_only_5seeds.csv`. Splits: seeds 1, 7, 42, 99, 123.

Attack in this step: subtract dots from the `nb_dots` feature value only (feature-space attack). Hardening: add modified copies ("twins") of training phishing rows with one dot fewer.

Mean accuracy over five splits:

| Model | Original | Hardened |
|---|---|---|
| Logistic Regression | 0.842 | 0.830 |
| Decision Tree | 0.858 | 0.856 |
| Gradient Boosting | 0.882 | 0.871 |
| Neural Network | 0.893 | 0.894 |
| Random Forest | 0.897 | 0.898 |

Total evasions over five splits, one dot removed (original to hardened): Logistic Regression 800 to 0; Neural Network 467 to 10; Decision Tree 71 to 18; Gradient Boosting 57 to 18; Random Forest 52 to 6.

Random Forest, mean over five splits: recall 0.894 to 0.909 with hardening; false positives 113.0 to 128.0.

Note: evasion counts for the tree models are small. Read them as a trend.

---

## Phase B step 2: attacks on real URL text (17 Dec 2026)

Scripts: `s9_real_url_attack.py` (first test, seed 42), `s10_real_url_hardening.py` (seed 42), `s11_real_url_5seeds.py` (five splits). Output: `results_real_url_5seeds.csv`.

Here the attack edits the actual URL string and every feature is recomputed with `extract_url_features.py`. Twins for hardening are made only from training phishing URLs; evaluation uses test phishing URLs only.

Attacks:

| Name | What it does | Example |
|---|---|---|
| merge | joins the first two host labels | `login.secure.example.com` becomes `loginsecure.example.com` |
| hyphen | turns the first host dot into a hyphen | `login.secure.example.com` becomes `login-secure.example.com` |
| path_dots | removes dots from the URL path | `/files/update.php` becomes `/files/updatephp` |

IP-address hosts and hosts without a dot to edit are skipped, so each attack runs on a subset of the test phishing URLs.

Models: `original` (no twins); `hardened_merge` (twins from merge); `hardened_mixed` (twins from merge and hyphen). `path_dots` is never used in training, so it is the held-out attack.

Mean over five splits (evasion rate = attacked phishing URLs that were caught before the attack and missed after it):

| Model | Accuracy | Recall | False positives | merge | hyphen | path_dots (held out) |
|---|---|---|---|---|---|---|
| original | 0.8979 | 0.8959 | 114.0 | 4.80% | 5.48% | 9.63% |
| hardened_merge | 0.8951 | 0.9088 | 135.2 | 0.81% | 3.54% | 6.97% |
| hardened_mixed | 0.8879 | 0.9170 | 161.0 | 0.66% | 0.81% | 5.27% |

Spread (std over five splits): accuracy 0.003 to 0.006; evasion rates 0.003 to 0.017.

Single split detail (seed 42, `s10`): original evaded 36 of 713 on merge; hardened_merge evaded 3 of 719.

---

## Phase C steps 1 and 2: a bigger dataset and a cross-dataset test (21 Dec 2026)

Dataset: PhiUSIIL Phishing URL Dataset (UCI repository, dataset 967; Prasad and Chandra, 2024). 235,795 rows: 134,850 legitimate and 100,945 phishing. In the source file label 1 = legitimate and 0 = phishing; my scripts flip it so 1 = phishing. 425 duplicate URLs are dropped. The CSV is not committed (listed in `.gitignore`).

Scripts: `s12_inspect_phiusiil.py`, `s13_phiusiil_profile.py`, `s14_cross_dataset.py`.

URL profile:

| Dataset and class | Has a path | Uses HTTPS | Mean URL length |
|---|---|---|---|
| PhiUSIIL legitimate | 0% | 100% | 27.2 |
| PhiUSIIL phishing | 27.1% | 48.6% | 46.2 |
| Kaggle legitimate | 61.3% | 44.5% | 47.4 |
| Kaggle phishing | 80.2% | 33.3% | 74.9 |

Finding: every legitimate URL in PhiUSIIL is a bare HTTPS homepage, so a model trained on it could score highly from "has a path" or "not HTTPS" alone. It is not used as a training set on its own.

Cross-dataset test (`s14`): Random Forest trained on all 11,430 Kaggle URLs (43 extractor features), tested on a random 20,000 PhiUSIIL URLs.

| Test set | URLs | Accuracy | Recall | False positives | False negatives |
|---|---|---|---|---|---|
| PhiUSIIL sample, all URLs | 20,000 | 0.8135 | 0.6268 | 542 | 3,188 |
| PhiUSIIL sample, no-path URLs only | 17,589 | 0.8001 | 0.5149 | 542 | 2,974 |

Within its own dataset the same model scores about 0.90 accuracy. The extractor processed about 31,000 URLs without errors. Possible explanation (not yet tested): 80% of Kaggle phishing URLs have paths, so the model may have learned that short, clean URLs are legitimate.

Next: step 3, train on a mix of both datasets and test on held-out parts of each.

---
## Phase C step 3: mixed training (22 Dec 2026)

Script: `s15_mixed_training.py`. Kaggle (11,430 URLs) and a random 30,000-URL PhiUSIIL sample, each split 80/20 (seed 42). Model A trained on Kaggle train only; model B on Kaggle train plus PhiUSIIL train. Random Forest, 43 extractor features.

| Test set | Model | Accuracy | Recall | False positives | False negatives |
|---|---|---|---|---|---|
| Kaggle test | A | 0.8994 | 0.8946 | 111 | 119 |
| Kaggle test | B | 0.8898 | 0.9327 | 176 | 76 |
| PhiUSIIL test (all) | A | 0.7893 | 0.6249 | 313 | 951 |
| PhiUSIIL test (all) | B | 0.9902 | 0.9779 | 3 | 56 |
| PhiUSIIL test (no-path) | A | 0.7716 | 0.5093 | 313 | 895 |
| PhiUSIIL test (no-path) | B | 0.9913 | 0.9764 | 3 | 43 |

Share of legitimate Kaggle test URLs wrongly flagged:

| Group | A | B |
|---|---|---|
| With path | 10.5% | 14.7% |
| Without path | 8.1% | 16.0% |
| HTTPS | 7.6% | 11.6% |
| Not HTTPS | 11.3% | 18.3% |

Findings: mixing raised recall on Kaggle (0.895 to 0.933) but raised false positives from 111 to 176 and lowered accuracy by about 1 point. The near-perfect PhiUSIIL score is likely explained by that dataset's artefact (all legitimate URLs are bare HTTPS homepages), so it is not evidence of better detection. False alarms rose across path, no-path, HTTPS and non-HTTPS groups alike, so neither a path shortcut nor an HTTPS shortcut explains the increase. Likely reading (untested): PhiUSIIL phishing URLs resemble Kaggle legitimate URLs in URL-text features, so catching them requires flagging more of everything.

---
## Phase D step 1: own data collection (OpenPhish) and drift test

**Goal:** start building my own dataset with current phishing URLs, avoiding the homepage-only problem found in PhiUSIIL.

**Source and method:** the OpenPhish Community Phishing Feed (free, non-commercial, updated every 12 hours, active URLs only). The feed now redirects to a public GitHub repo (openphish/public_feed). One snapshot saved on 2026-12-24 (300 URLs, text only, never visited). Raw data is not committed to the repo, because the terms of use forbid making it available to third parties; the repo will hold scripts and a datasheet only.

**s16_inspect_openphish.py (profile of the snapshot):**
- 300 URLs, 300 unique, 260 unique hostnames.
- 36.7% have a path, 71.7% use HTTPS.
- Top platforms: pages.dev 147 (49%), vercel.app 22, github.io 13, workers.dev 11, blogspot.com 8 (top five = 67%).
- The extractor ran on all 300 URLs without errors (43 features each).

**s17_drift_test.py (Kaggle-trained model on modern phishing):** Random Forest trained on Kaggle (80/20, seed 42), tested on the 300 OpenPhish URLs (all phishing, so only recall can be measured).
- Kaggle test recall: 89.5%. OpenPhish recall: 88.3%. No sign of a recall drop.
- By group: no-path 92.6% (n=190) vs path 80.9% (n=110); pages.dev 93.2% (n=147) vs other hosts 83.7% (n=153); HTTPS 88.8% vs non-HTTPS 87.1%.

**Findings:**
- The OpenPhish sample is heavily skewed to free hosting platforms, which risks a platform shortcut if legitimate URLs come from elsewhere. Fix: cap URLs per platform and include legitimate sites on the same platforms.
- Modern phishing has fewer paths and more HTTPS than Kaggle phishing (80.2% path, 33.3% HTTPS), but the Kaggle model still caught it at about the same rate.
- An earlier suggestion that data drift explained the PhiUSIIL drop (s14) is not supported by this test.

**Limitations:** one snapshot, 300 URLs (recall uncertain by about 2 points), phishing only so false alarms cannot be measured, and labels come from an automated feed.

**Next:** collect more snapshots; build the legitimate half (Tranco domains + Common Crawl URLs, matched on path share about 37% and HTTPS about 72%, capped per platform, deduplicated by hostname); repeat s17 on the balanced dataset.

---

## Limitations

- One dataset (Kaggle phishing dataset).
- Random Forest only in the real-URL experiments.
- Three attacks, all aimed at dot-related features. Attacks on other features (length, keywords, digits) are untested.
- The held-out attack is from the same family as the training attacks, so the generalisation shown is partial.
- The URL-only model (about 0.90 accuracy) is about 7 points below the 87-feature model (0.969).
- Evasion counts for single splits are small; use the five-split means.
- - Main experiments use one dataset (Kaggle). PhiUSIIL has been used only as an external test, on a 20,000-URL sample, and has its own artefact (all legitimate URLs are bare HTTPS homepages).

## How to reproduce

```
python s6_url_only_retrain.py
python s7_train_on_own_features.py
python s8_url_only_5models.py
python s10_real_url_hardening.py
python s11_real_url_5seeds.py
python s12_inspect_phiusiil.py
python s13_phiusiil_profile.py
python s14_cross_dataset.py
- s16: `python s16_inspect_openphish.py` (needs data/openphish_<date>.txt from the OpenPhish feed)
- s17: `python s17_drift_test.py`
```

`dataset_phishing.csv` must be in the repo folder.