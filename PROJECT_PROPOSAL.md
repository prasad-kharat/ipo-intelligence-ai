# Trimester project proposal

## Title
**IPO Intelligence AI: Evidence-Based Indian IPO Analytics and Listing Return Prediction Without Grey Market Premium**

## Abstract
Indian IPO research often requires combining large prospectuses, investor demand, valuation, financial results and changing market information. This project designs a reproducible open-source platform for extracting verifiable evidence and testing whether public information available before IPO closure improves prediction of listing opening returns. The research uses chronological validation and compares incremental feature groups with simple baselines. A public dashboard presents source-linked document snippets, financial calculations, subscription history, sentiment and retrospective evaluation. No GMP input is used. Synthetic data support demonstration; observed data must be independently acquired and verified before empirical conclusions are drawn.

## Objectives and deliverables
1. Develop an official-source discovery and document retrieval pipeline with page-level evidence.
2. Build a normalized, timestamped IPO data schema, financial and valuation analytics, and quality checks.
3. Compare baseline, logistic/ridge and forest models across feature groups with leakage-aware evaluation.
4. Quantify prediction error, discrimination, probability quality and interval coverage, then explain model limitations.
5. Release reproducible code, test suite, data templates, methodology and a public research dashboard through GitHub and Streamlit Community Cloud.

## Architecture
Official SEBI / exchange sources → permitted retrieval and manual verification → normalized feature tables → chronological train/calibration/test → metrics and explainability → Streamlit research dashboard. Prospectus retrieval uses TF-IDF and source page references; optional future work includes semantic retrieval and citation-grounded generation. The actual prototype does not claim autonomous business forecasting or automatic extraction of every figure.

## Novelty and evaluation
The main contribution is the empirical feature-ablation study excluding GMP and documenting point-in-time provenance, not the claim of an unprecedented IPO tool. Primary hypothesis: adding subscription and market features reduces held-out MAE over financials alone; adding headline sentiment may or may not help. A negative result is valid. Report cohort definition, coverage, missingness, chronological boundaries, baseline comparisons, errors by subgroup, limitations and reproducibility steps.

## Suggested 10-week plan
| Week | Deliverable |
|---|---|
| 1 | Define scope, cutoff, regulatory boundary and source inventory |
| 2–3 | Build and verify observed historical cohort; prioritize reliable snapshots |
| 4 | EDA, missingness, financial features and peer methodology |
| 5 | Baseline, regression, classification and chronological split |
| 6 | Feature ablation, errors, interpretability and robustness |
| 7 | Prospectus retrieval and source citation evaluation |
| 8 | Subscription/news/market integration and dashboard |
| 9 | Verification, test coverage and public deployment |
| 10 | Final report, slides, viva and reproducibility demonstration |

## Acceptance criteria
- Official-source discovery with clear error handling; no unauthorized collection.
- At least 60 unique observed IPOs for software split validation, preferably several hundred for meaningful research. If inaccessible, narrow scope and report limitations instead of fabricating records.
- Accurate financial calculations verified against selected filing pages.
- No look-ahead leakage; reproducible held-out results with baseline comparison.
- Working public app with explicit distinction between synthetic and observed data.
- Report explains failure cases, bias, data availability and regulatory constraints.

## Viva questions
Why opening return rather than closing return? Why exclude GMP? Why chronological splits? What is data leakage? How do category-wise bids differ from subscription? Why use MAE, ROC-AUC and Brier? Why is high accuracy misleading in imbalanced data? How is a Ridge contribution calculated? Why do synthetic metrics not prove real-world performance? What if sentiment has no incremental value? What risks arise from deployment?
