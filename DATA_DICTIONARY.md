# Data dictionary and collection checklist

`history_template.csv`: one IPO / one pre-close snapshot. A verified observed dataset is not included.

| Column | Unit / definition |
|---|---|
| ipo_id | Stable unique exchange identifier or documented internal key |
| company | Issuer legal name |
| snapshot_at | ISO 8601, timezone required; consistent pre-close decision horizon |
| listed_at | Actual listing timestamp, timezone required |
| source_url | HTTPS primary source, with per-feature audit ledger maintained separately |
| horizon | Literal `pre_close` |
| data_kind | `observed` or `synthetic`; never mix |
| revenue_cagr_pct | Full-year revenue CAGR, percentage points |
| pat_margin_pct | Latest full-year PAT / revenue × 100 |
| debt_equity | Interest-bearing debt / positive equity |
| roce_pct | EBIT / positive year-end capital employed × 100 |
| operating_cash_flow_cr | Latest full-year operating cash flow, INR crore |
| issue_size_cr | Total issue size at upper price band, INR crore |
| ofs_pct | OFS value / total issue value × 100 |
| pe_relative | IPO P/E / median P/E of comparable positive-earnings peers; NA if invalid |
| qib_x | QIB subscription multiple, consistent basis |
| nii_x | NII subscription multiple, consistent basis |
| retail_x | Retail subscription multiple, consistent basis |
| nifty_20d_pct | Trailing 20 completed session index return, percentage points |
| india_vix | Most recent completed session India VIX |
| news_sentiment | Mean eligible headline score between −1 and 1 |
| listing_return_pct | 100 × (official opening price / issue price − 1) |

Missing numeric values are empty cells. Negative equity, losses and unavailable denominators require missing ratios, not zero. Do not use actual final issue price to calculate a pre-close valuation unless it was public at cutoff. Use the upper band consistently. Never infer current subscription from stale data or treat bid figures as valid subscription without confirmation.

## Other templates
* `financials_template.csv`: `year` = fiscal year ending, remaining monetary fields INR crore. `capex_cr` is positive cash capital expenditure. `capital_employed_cr` uses consistent definition and year-end values. `ebit_cr` is earnings before interest and tax. The application computes FCF = operating cash flow minus cash capex.
* `subscription_template.csv`: timestamp, three category multiples, source URL. Keep source and capture time; verify which issue each file represents. Record changes/revisions rather than replacing historical snapshots.
* `news_template.csv`: publication timestamp, original headline, permitted HTTPS source. Provide company-specific articles only; use a fixed lookback (e.g. 14 calendar days before cutoff), deduplicate syndicated items and exclude GMP-related content.
* `market_template.csv`: session close timestamp, NIFTY close, India VIX, source URL. Use a permitted exchange export and align sessions. Minimum 21 sessions.
* `audit_ledger_template.csv`: recommended companion ledger, not validated by the model. Record feature-specific URL, page/table, source publication time, fetch time, deadline, units, raw and normalized value, verification notes.

## Collection protocol
1. Select a historical cohort; record mainboard/SME and financial-sector inclusion criteria.
2. Link each RHP and amendments to the issue; record physical PDF page and printed page if different.
3. Collect point-in-time subscription snapshots from permitted archives. If only final data are available, use a separately declared post-close research design, not this pre-close model.
4. Obtain point-in-time index and peer valuations; freeze news corpus at cutoff.
5. Extract official listing opening price and final issue price; check labels manually.
6. Deduplicate by IPO ID, preserve missingness, inspect audit ledger, and export normalized history CSV.
