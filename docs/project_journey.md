# Project journey: Phishing Website Detection Using Machine Learning

BSc Cyber Security honours dissertation (CMP6200), Birmingham City University.
Supervisor: Dr Hamza Mutaher.

This is my single running record of the project, compiled from my development notes, experimental results, and repository logs. It serves as a **working record, not final report text**.

---

## The short version

I started by building a tiny model that could tell phishing web addresses from safe ones. I then moved to a real dataset, compared models, attacked the best one to see how easily it could be fooled, hardened it, and checked everything across several random splits. On 14 December I realised the model cannot read a raw web address, which blocks everything I still need to do (a bigger dataset, my own dataset and a Chrome extension). So I built and checked my own tool for turning an address into numbers, and used it to train a model that could work from the address bar alone.

---

## Stage 1: Prototype (summer 2026)

- Built the whole pipeline end to end on 16 hand-made URLs (8 safe, 8 phishing).
- Six features worked out from the address text: length, dots, HTTPS, hyphens, special characters, digits. Logistic regression classifier.
- Result: 100% on 16 URLs. That proves the pipeline works, not that the model is good, because 16 is far too few.
- A malformed address (`http://ww/.google.com`) was called safe with 99.79% confidence, because the model sees only counts and cannot understand typosquatting.
- Packaged in Docker so it runs on any machine.

**What I learned:** a perfect score on a tiny dataset means very little. This is where I started thinking about limitations.

## Stage 2: A real dataset

- Moved to the Kaggle phishing dataset: 11,430 URLs, 87 pre-measured features, balanced 50/50.
- Scaled the features after splitting the data, so nothing from the test set leaks into training.
- Result: about 96% accuracy.

**What I learned:** the order of scaling and splitting matters. Getting it wrong quietly inflates results.

## Stage 3: Comparing models

- Compared logistic regression, random forest and a neural network on the same split (test set of 2,286 URLs).
- Random forest won on every measure: 28 safe sites wrongly flagged and 42 phishing sites missed, the fewest of the three.

**Decision:** random forest becomes the base model for everything after this.

## Stage 4: Attacking and hardening the model (September to October 2026)

- Asked a harder question: how easily could an attacker change a phishing address to slip past the model?
- Found that **`nb_dots`** (the number of dots) is the dominant weak point. Removing one dot fooled the model on 4 phishing URLs. Changing the HTTPS feature fooled it on 1, and changing hyphens fooled it on 0.
- Hardened the model by retraining with modified copies ("twins") of phishing examples.
- **My first version leaked data.** I made the twins before splitting, so copies of the same URL could end up in both training and test, and the "0 evasions" result was not valid. I archived that script and rebuilt it: split first, make twins from training rows only, attack the test rows only.
- Corrected result: evasions fell from 3 to 1 on 1,129 unseen phishing URLs, with clean accuracy about 97% either way.

**What I learned:** I only found the leak because I distrusted a result that looked too good. Reporting the mistake honestly is better than hiding it.

## Stage 5: Master experiments (October to November 2026)

My supervisor asked for the same attack and hardening on all the other models, a comparison table, a bigger dataset, and fuller documentation.

- Ran five models (logistic regression, decision tree, random forest, gradient boosting, neural network) over five different random splits (seeds 1, 7, 42, 99, 123).
- Random forest was the strongest and the hardest to fool. Logistic regression and the neural network were far easier to evade (12 evasions at one dot removed, and 29 and 45 at three), and hardening brought those to 0.
- Hardening has a trade-off: slightly more phishing caught (recall 0.96 to 0.97) but slightly more safe sites wrongly flagged (0.98 to 0.97).
- Evasion counts are small (0 to 4 per split for the random forest), so I read them as a trend, not exact rates.
- **Precision note:** the five "seeds" change the train/test split. The model's own random seed stayed fixed at 42, so these are five different splits, not five different model initialisations.

On 20 November I tidied the repo: scripts renamed by stage, README rewritten, and the hardened model regenerated from the leak-free script.

## The literature gap (confirmed by search)

Papers exist on phishing detection with Chrome extensions (for example NoPhish) and on adversarial attacks on phishing detectors (for example Sabir et al. 2022, and Multi-SpacePhish). The closest overlap is Chaudhuri and Mohankumar (2026), who harden a random forest but do not deploy it. I found no paper that combines browser deployment with adversarial robustness testing. That combination is my contribution, and I should describe it as a specific combination, not as "the first".

---

## 14 December 2026: the problem I had not seen

Going through the repo file by file, I realised the production model cannot read a web address. It needs 87 pre-measured features, and many of them depend on information beyond the address text: the page's contents (links, forms) and outside lookups (domain age, search-engine indexing). My plan for a bigger dataset, my own dataset and a Chrome extension all start from a raw address, so I needed my own measuring tool first.

## 15 to 16 December 2026: building and checking the extractor

**Plan:** write a function that turns any address into numbers, and use the dataset's own values as an answer key to check it.

- Wrote a glossary of all 87 features and sorted them into three groups: measurable from the address text (about 55), needing the page's HTML (24), and needing an outside lookup (8).
- Built the extractor in batches and checked each feature against the dataset after every batch. **43 features now match at 97.6 to 100%.**
- The mismatches taught me what the dataset's authors actually did:
  - A handful of stored URLs are cut off, while the measurements came from the full address (`length_url` 99.9%).
  - Spaces are counted whether written as a space or as `%20`.
  - `nb_com` ignores the domain's real ending, including country endings like `.com.au`, and counts upper and lower case alike (98%).
  - `prefix_suffix` does not mean "hyphen in the domain". It fires on a hyphen in the path.
  - `https_token` is 1 for **non-HTTPS** addresses and 0 for HTTPS ones.
  - `nb_subdomains` is not a subdomain count. It is a three-level bucket of the dots in the whole address.
  - `ip` also fires on long runs of hex digits, with a run of 7 or more matching best (99.9%).
  - Word-length features split on `- . / ? = @ & % : _`, take words from the host (without its ending) and the path including the query string.

**What I learned:** a feature's name does not tell you what it does. Checking against the data found rules I would never have guessed.

### Results: how much does going URL-only cost?

| Features | Accuracy (split seed 42) |
|---|---|
| All 87 (baseline) | 96.9% |
| All 55 address-text columns (the ceiling for URL-only) | 91.5% |
| My first 32 | 86.6% |
| **My 43** | **90.1%** |
| 43, measured by my own extractor | 89.9% |

- A model that works from the address bar alone gives up about 7 points compared with one that also reads the page and looks up the domain. That is the price of being deployable.
- Training on my extractor's own output (89.9%) matches training on the dataset's numbers (90.1%), so it is a safe stand-in for deployment.
- I stopped adding features once I was within 1.4 points of the ceiling.

---

## Where it stands, and what is left

| Phase | Work | Status |
|---|---|---|
| A. Extractor | 43 URL features, checked against the dataset | done |
| B. Redo the experiment on URL-only features | Five models, five splits, then attack and hardening. The attack can now change the real address text and recompute every feature, which fixes the "narrow attack" limitation | done |
| C. Bigger dataset | Find a much larger public dataset, retrain, and test across datasets | to do |
| D. My own dataset | Collect URLs from public feeds (text only, never visiting the sites), dedupe by domain, label, measure, retrain, write a datasheet | to do |
| E. Deployment | Save the hardened model as one pipeline, Flask API with logging, Chrome extension, updated Docker image | to do |
| F. Write-up | Literature review (5 of 10 papers), report, demo, viva | ongoing |

Key dates: Final Progress Review (oral) w/c 22 February 2027; Final Report and artefact 26 April 2027; Demo and Viva w/c 3 May 2027.

**Known limitations to state honestly:** one dataset only; small evasion counts; the attack so far removes dots in feature space, not in real addresses; the URL-only model is about 7 points less accurate than the full one; `model_real.pkl` does not include its scaler; the Docker image still runs the prototype only.

---

## Log (new entries from here, newest first)

## 2026-12-17: Attacking real URLs and hardening against them
**Question:** Does the URL-only model still hold up when the attack edits the real URL text instead of just changing the dot count in the feature table, and does hardening still help?

**What I did:** I re-ran the five models over five splits on my 43 URL-only features (s8). Then I wrote attacks that change the actual URL and recompute every feature with my own extractor: merge the first two host labels, turn the first host dot into a hyphen, and remove dots from the path (s9 to s11). I hardened the Random Forest by adding attacked copies of training phishing URLs only (first merge only, then merge and hyphen) and tested on test URLs only. The path-dots attack was never used in training, so it shows whether hardening carries over to a new trick.

**Result:** Random Forest was still the best model on the URL-only features (accuracy 0.897, against 0.842 to 0.893 for the others). Mean over five splits:

| Model | Accuracy | False alarms | merge evaded | hyphen evaded | path dots evaded (held out) |
|---|---|---|---|---|---|
| Original | 0.898 | 114 | 4.8% | 5.5% | 9.6% |
| Hardened (merge) | 0.895 | 135 | 0.8% | 3.5% | 7.0% |
| Hardened (merge + hyphen) | 0.888 | 161 | 0.7% | 0.8% | 5.3% |

**What I learned / decided:**
- Attacking only the dot count in the feature table made the model look stronger than it is. On the real URL the same model lost roughly three to four times as many phishing sites, because removing a real dot also changes other features it reads (word lengths, hostname length, the subdomain bucket).
- Hardening mostly teaches the specific trick it trained on. Merge-only hardening cut merge evasions from 4.8% to 0.8%, but the unseen path-dots attack only fell from 9.6% to 7.0%. Training on two attacks cut it to 5.3%, so variety in the training attacks matters.
- It costs something. Mixed hardening lost about 1 point of accuracy and added about 47 false alarms per split, in return for catching about 24 more phishing sites. For a browser extension, false alarms are what annoy users, so I need to decide whether that trade is acceptable before deployment.
- Limits: one dataset, Random Forest only, and three attacks that all target dot-related features.

**Next:** Phase C, a bigger dataset. Re-run the same experiment on it, and add attacks that target other features (length, digits, keywords).

### 2026-12-24
Started Phase D, building my own dataset. After finding that PhiUSIIL's legitimate URLs are all bare homepages, I decided to collect current data myself: phishing URLs from the OpenPhish community feed (a few snapshots over several days) and legitimate URLs with realistic paths from Tranco domains plus Common Crawl. The first snapshot (300 URLs) showed half the URLs sit on pages.dev, so I will cap URLs per hosting platform and include legitimate sites on the same platforms. I expected drift (more HTTPS, fewer paths than the Kaggle data) to hurt my old model, but its recall was 88.3% against 89.5% on Kaggle, so that idea was not supported. The real unknown is false alarms, which need the legitimate half.