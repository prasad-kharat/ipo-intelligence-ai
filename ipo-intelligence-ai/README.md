# IPO Intelligence AI

An open-source research prototype for **Indian IPO analytics without grey market premium (GMP)**. It combines prospectus evidence, financial fundamentals, IPO valuation, subscription snapshots, headline sentiment, market context and chronological machine-learning experiments. Built for an undergraduate Data Science and AI trimester project.

> **Status:** Functional research MVP. Synthetic demonstration data are bundled; no verified historical Indian IPO dataset, live price target or investment recommendation is supplied. Automated public-page retrieval is opt-in and best effort. No claim of empirical market accuracy.

## Run the application

Python 3.11 or 3.12 recommended. Clone the repository after publishing, or extract the ZIP. From the project root:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the localhost link printed in the terminal. No API key or GPU needed. Choose **Model laboratory → Run chronological evaluation** to demonstrate the synthetic dataset, or use the other modules with verified files. Public source retrieval requires an internet connection. The app does not write uploads to disk, though the model cache retains derived results in server memory; do not upload confidential documents or datasets.

## What works

| Module | Implemented | Boundary |
|---|---|---|
| Source directory | Official SEBI / NSE / BSE links, public HTML retrieval, export | External changes, blocking and JavaScript-only pages may require manual permitted export |
| Financial analysis | CSV ingestion, CAGR, margin, leverage, ROCE, cash flow, post-issue P/E | Verify extracted figures and comparable peers |
| Subscription | Timestamped CSV chart, cutoff filter | No guaranteed direct real-time subscription API |
| Prospectus | Official SEBI direct PDF or upload; TF-IDF search with page citations; selected-page table extraction | Not an LLM, no OCR, no autonomous whole-document financial extraction |
| News & market | Opt-in GDELT news discovery, headline lexical sentiment, GMP filtering, cutoff-aware index/VIX calculations | GDELT discovery is not verified publication data; permitted exports required for training; no validated FinBERT |
| ML laboratory | Ridge/logistic, random forests, baseline, feature-group ablation, chronological evaluation, residual intervals, exact Ridge contributions | Synthetic only until verified historical data supplied; observed results retrospective only |
| Documentation | Proposal, data dictionary, research protocol, publishing guide, data templates, CI/tests | University-specific assessment criteria not verified |

## Architecture

```mermaid
flowchart TD
 A[SEBI filings and permitted exchange sources] --> B[Download or verified CSV import]
 B --> C[Financial, subscription, news and market features]
 B --> D[PDF page search and table extraction]
 C --> E[Chronological train / calibration / test]
 E --> F[Baseline, linear models and forests]
 F --> G[Metrics, residual intervals and explanations]
 D --> H[Streamlit research dashboard]
 G --> H
```

## Publish the public repository

1. Create a new **public** repository at https://github.com/new named `ipo-intelligence-ai`. Leave it empty (do not initialize README if using Git below).
2. Extract this project and open a terminal inside its folder. With Git installed:

```bash
git init
git add .
git commit -m "Initial IPO Intelligence AI research MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ipo-intelligence-ai.git
git push -u origin main
```

Authenticate through Git Credential Manager or GitHub's supported method. Replace `YOUR_USERNAME` with your actual username. Alternatively upload the extracted contents via GitHub's web upload, ensuring hidden `.github` and `.streamlit` directories are included.

3. To make the **running application** accessible to anyone, sign into https://share.streamlit.io/ with GitHub. Choose **Create app**, select your public repository, branch `main`, and main file `app.py`. Deploy. Share the actual `streamlit.app` URL provided by the service. GitHub hosts code; Streamlit hosts the Python app. GitHub Pages alone cannot execute this Python backend. Free hosting may have resource and availability limits.
4. GitHub Actions runs the included tests on push and PR. Check the Actions tab before sharing. Add the deployed URL to this README after the app is live.

## Commands

```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m ipo.demo
python -m ipo.cli evaluate data/synthetic_history.csv --out metrics.csv
python -m ipo.cli filings --out filings.csv
python -m ipo.cli pdf 'DIRECT_OFFICIAL_SEBI_PDF_URL' --out prospectus.pdf
```

Use only authorized data access. The latter two commands are optional network operations and may fail. Never bypass CAPTCHAs, authentication or access restrictions.

## Research documents

- [Academic project proposal](docs/PROJECT_PROPOSAL.md)
- [Research methodology](docs/METHODOLOGY.md)
- [Data dictionary and collection protocol](docs/DATA_DICTIONARY.md)
- [Official source and deployment references](docs/SOURCES.md)
- [Test notes](docs/TESTING.md)

## Next research milestone

Collect a real point-in-time cohort of mainboard IPOs. Use a consistent pre-close decision cutoff, verify sources per feature, and do not use final subscriptions or later news if they were unavailable at cutoff. `data/audit_ledger_template.csv` supports this audit. Replace the fictional dataset with your own verified `observed` CSV; the application reports observed retrospective results without public live recommendations. Do not commit proprietary historical data or copyrighted prospectuses without permission.

## Disclaimer
Educational and research use only. Not investment advice, a research recommendation, or a guaranteed prediction. SEBI issued a GMP advisory on 23 November 2026; this project excludes GMP and does not claim regulatory approval. Review applicable SEBI rules before any commercial or stock-specific predictive deployment. Code license does not grant third-party data rights.

Code: MIT license. Demo data: synthetic, generated by `ipo/demo.py`.
