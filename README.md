# Phishing Website Detection Using Machine Learning

BSc Cyber Security honours dissertation (CMP6200), Birmingham City University.

This project detects phishing websites from numerical URL features, then asks a harder question: how easily can an attacker change a phishing URL to slip past the model, and can retraining make the model harder to fool? It moves from a 16-URL prototype to a comparison of five models on a real 11,430-URL dataset, tested across five random seeds.

## The story at a glance

| Stage | Files | Headline result |
|---|---|---|
| 1. Prototype | `create_dataset.py`, `train_model.py`, `predict.py` | 100% accuracy on 16 URLs |
| 2. Production baseline | `s2_train_lr_production.py` | 96% accuracy on 11,430 real URLs |
| 3. Model comparison | `s3_compare_lr_rf_mlp.py` | Random forest is the best model |
| 4. Adversarial test and hardening | `s4_attack_hardening_v2.py`, `s4_attack_hardening_5seed.py` | Retraining removes most evasions |
| 5. Master experiments | `s5_master_experiment_v2_FINAL_5models.py`, `s5_plot_model_comparison.py` | Five models, five seeds, one chart |

1. **Prototype.** I built the full pipeline on 16 hand-made URLs, extracting 6 lexical features (length, dots, HTTPS, hyphens, special characters, digits) and classifying with logistic regression. The 100% score proves the pipeline works, not that the model is good, because 16 URLs is far too few.
2. **Production baseline.** I moved to the Kaggle dataset (11,430 URLs, 87 pre-extracted features). Features are scaled with `StandardScaler` fitted on the training split only, so no information from the test set leaks in.
3. **Model comparison.** I compared logistic regression, random forest and an MLP on one split. Random forest won on every metric, so it became the base model for the rest of the project.
4. **Adversarial testing and hardening.** I attacked the random forest by removing dots from phishing URLs (the model leans heavily on `nb_dots`) and counted how many were then classified as legitimate. I hardened the model by retraining with modified copies ("twins") of training phishing rows. My first version made the twins before splitting the data, so copies of the same URL could land on both sides of the split and its results were invalid. The fixed version splits first and makes twins from training rows only.
5. **Master experiments.** I repeated the comparison, the attack and the hardening for five models over five seeds (1, 7, 42, 99, 123), so the findings do not depend on one lucky split. The first master script covered three models and is kept as superseded. The second is the final one, and a plotting script turns its results into one four-panel chart.

## Results

### Model comparison (seed 42, test set of 2,286 URLs)

| Model | Accuracy | Precision | Recall | F1 | False positives | False negatives |
|---|---|---|---|---|---|---|
| Logistic Regression | 95.6% | 95.9% | 95.1% | 95.5% | 46 | 55 |
| Decision Tree | 93.6% | 93.4% | 93.6% | 93.5% | 75 | 72 |
| Random Forest | 96.9% | 97.5% | 96.3% | 96.9% | 28 | 42 |
| Gradient Boosting | 95.9% | 95.8% | 95.9% | 95.9% | 47 | 46 |
| Neural Network (MLP) | 95.9% | 95.9% | 95.8% | 95.8% | 46 | 48 |

Source: `results_all_models_seed42.csv`.

### Evasions after removing dots from phishing URLs (seed 42, original to hardened)

| Model | 1 dot | 2 dots | 3 dots | Accuracy, original to hardened |
|---|---|---|---|---|
| Logistic Regression | 12 to 0 | 25 to 0 | 29 to 0 | 95.6% to 94.9% |
| Decision Tree | 3 to 0 | 6 to 0 | 7 to 0 | 93.6% to 92.7% |
| Random Forest | 3 to 1 | 2 to 0 | 3 to 0 | 96.9% to 96.9% |
| Gradient Boosting | 2 to 0 | 2 to 1 | 3 to 1 | 95.9% to 95.9% |
| Neural Network (MLP) | 12 to 0 | 35 to 0 | 45 to 0 | 95.9% to 95.8% |

### Random forest across five seeds (original to hardened)

| Seed | 1 dot | 2 dots | 3 dots | Accuracy |
|---|---|---|---|---|
| 1 | 2 to 0 | 2 to 0 | 2 to 0 | 96.2% to 96.5% |
| 7 | 1 to 0 | 3 to 0 | 3 to 0 | 96.7% to 96.9% |
| 42 | 3 to 1 | 2 to 0 | 3 to 0 | 96.9% to 96.9% |
| 99 | 4 to 0 | 3 to 0 | 3 to 0 | 95.8% to 95.9% |
| 123 | 3 to 1 | 3 to 0 | 3 to 0 | 95.8% to 96.1% |

Source: `results_seeds.csv` and `results_all_models_5seeds.csv`, which agree for the random forest. The chart `model_comparison.png` summarises the five-seed results for all five models.

### Key findings

- **Random forest is the strongest model.** On seed 42 it reaches 96.9% accuracy, 97.5% precision and 96.3% recall with the fewest false positives (28) and false negatives (42). The decision tree is the weakest at 93.6%.
- **Hardening removes most evasions at little cost.** The random forest was evaded on 1 to 4 phishing URLs per seed when one dot was removed, and on 0 to 1 after hardening, with accuracy unchanged or slightly higher. Logistic regression and the neural network were far easier to evade (12 evasions at one dot, and 29 and 45 at three dots) and hardening brought those to 0. For logistic regression it cost about 0.7 points of accuracy.
- **Hardening trades one kind of error for another.** For the seed-42 random forest, phishing recall rose from 0.96 to 0.97 while legitimate recall fell from 0.98 to 0.97: slightly more phishing is caught, and slightly more safe sites are wrongly flagged.
- **The evasion counts are small.** Out of roughly 1,100 phishing test URLs, the counts range from 0 to 4 for the random forest, so they should be read as a consistent trend, not as precise rates.

## File map

| File | What it is | Stage |
|---|---|---|
| `create_dataset.py` | Builds `urls.csv` | 1 |
| `urls.csv` | 16 labelled URLs (8 legitimate, 8 phishing) | 1 |
| `train_model.py` | Trains the prototype logistic regression on 6 URL features and saves `model.pkl` | 1 |
| `predict.py` | Command-line predictor for the prototype | 1 |
| `model.pkl` | Prototype model | 1 |
| `dataset_phishing.csv` | Kaggle dataset, 11,430 URLs, 87 features | 2 |
| `s2_train_lr_production.py` | Logistic regression with `StandardScaler` on the Kaggle data, saves `model_real.pkl` | 2 |
| `s3_compare_lr_rf_mlp.py` | Compares logistic regression, random forest and MLP, saves `model_rf.pkl` and `confusion_matrices.png` | 3 |
| `s4_attack_hardening_v2.py` | Split first, twins from training phishing rows only, attack on test phishing rows, saves `model_rf_hardened.pkl` | 4 |
| `s4_attack_hardening_5seed.py` | The same experiment over five seeds, removing 1 to 3 dots | 4 |
| `model_rf.pkl`, `model_rf_hardened.pkl` | Original random forest (saved by `s3_compare_lr_rf_mlp.py`) and hardened random forest (saved by `s4_attack_hardening_v2.py`, leak-free, regenerated 20 Nov 2026) | 3 and 4 |
| `s5_master_experiment_v1_3models_superseded.py` | First master run (3 models), writes `results_seeds.csv` and `confusion_matrices_master.png` | 5 |
| `s5_master_experiment_v2_FINAL_5models.py` | Final master run (5 models), writes `results_all_models_5seeds.csv` and `results_all_models_seed42.csv` | 5 |
| `s5_plot_model_comparison.py` | Reads `results_all_models_5seeds.csv` and draws `model_comparison.png`: mean accuracy, false positives, false negatives and total 3-dot evasions, original against hardened, for all 5 models | 5 |
| `archive/Adversarial_attack_OLD_leaky.py` | First attack script, had data leakage, kept for history only. Its results are not valid | 4 |
| `Dockerfile`, `requirements.txt` | Container (runs the prototype) and dependencies | 1 |

## How to run

**With Docker** (runs the prototype only):

```bash
docker build -t phishing-detector .
docker run phishing-detector python predict.py "http://example.com"
```

**Without Docker:**

```bash
pip install -r requirements.txt
python train_model.py
python predict.py "http://example.com"
```

**Reproduce the final experiment and its chart:**

```bash
python s5_master_experiment_v2_FINAL_5models.py
python s5_plot_model_comparison.py
```

## Dataset

Kaggle Web Page Phishing Detection Dataset: 11,430 URLs with 87 pre-extracted features, balanced 50/50 between phishing and legitimate. Source: Kaggle (add link and licence here).

## Limitations

- **The prototype is a proof of concept.** It uses 6 features and 16 URLs. It classified the malformed URL `http://ww/.google.com` as legitimate with 99.79% confidence, because it cannot see typosquatting or whether a domain exists.
- **The production model cannot read a raw URL.** It needs the 87 pre-extracted features. Some of these may depend on information beyond the URL text, which matters for deployment. To be confirmed in the feature glossary.
- **The attack is narrow.** It removes dots in feature space and does not rewrite real URLs. Other features, and combinations of them, are untested.
- **The evasion counts are small** (0 to 4 per seed), and everything uses one dataset of 11,430 URLs.
- **Hardening has a cost for some models.** Logistic regression loses about 0.7 points of accuracy and the decision tree about 0.9.
- **Hardening changes the class balance.** The adversarial copies double the training phishing rows, so the hardened model trains on about 67% phishing. Accuracy was unchanged, but phishing recall rose (0.96 to 0.97) while legitimate recall fell (0.98 to 0.97).
- **`model_real.pkl` does not include its scaler**, so it cannot score new data on its own. A saved pipeline (scaler plus model) would fix this.
- **The Docker image runs the prototype only**, not the hardened random forest.

## Future work

- Test on a much larger dataset (100,000+ URLs), including one I build myself.
- Use stronger attacks: remove more dots, perturb other features, combine perturbations.
- Save the hardened random forest as a single pipeline and serve it through a Flask API.
- Deploy it as a Chrome browser extension, which means computing the model's features from a live URL.
- Compare my results with published adversarial phishing-detection work.

## Dissertation

- **Title:** Phishing Website Detection Using Machine Learning
- **Supervisor:** Dr Hamza Mutaher
- **Institution:** Birmingham City University
- **Module:** CMP6200, Individual Honours Project