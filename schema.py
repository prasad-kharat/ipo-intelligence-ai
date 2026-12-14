"""One snapshot per IPO at a consistent decision horizon; units are explicit."""
import numpy as np
import pandas as pd

FEATURES = {
    'revenue_cagr_pct': 'Revenue CAGR (%)', 'pat_margin_pct': 'PAT margin (%)',
    'debt_equity': 'Debt / equity', 'roce_pct': 'ROCE (%)',
    'operating_cash_flow_cr': 'Operating cash flow (₹ crore)',
    'issue_size_cr': 'Issue size (₹ crore)', 'ofs_pct': 'OFS / total issue (%)',
    'pe_relative': 'IPO P/E / peer median P/E', 'qib_x': 'QIB subscription (x)',
    'nii_x': 'NII subscription (x)', 'retail_x': 'Retail subscription (x)',
    'nifty_20d_pct': 'NIFTY 50 trailing 20-session return (%)',
    'india_vix': 'India VIX', 'news_sentiment': 'News sentiment (−1 to +1)',
}
META = ['ipo_id','company','snapshot_at','listed_at','source_url','horizon','data_kind']
TARGET = 'listing_return_pct'
NONNEG = ['issue_size_cr','qib_x','nii_x','retail_x','india_vix']

def validate_history(frame):
    df=frame.copy()
    missing=set(META+list(FEATURES)+[TARGET])-set(df.columns)
    if missing: raise ValueError('Missing columns: '+', '.join(sorted(missing)))
    if len(df)<60: raise ValueError('Provide at least 60 distinct IPOs for the three-way split; more is strongly recommended.')
    if df['ipo_id'].isna().any() or df['ipo_id'].astype(str).str.strip().eq('').any() or df['ipo_id'].duplicated().any():
        raise ValueError('IPO identifiers must be nonblank and unique; one row per IPO.')
    if df['company'].isna().any() or df['company'].astype(str).str.strip().eq('').any(): raise ValueError('Company name is required.')
    if df['data_kind'].nunique()!=1 or not df['data_kind'].isin(['synthetic','observed']).all(): raise ValueError('Use exclusively synthetic or exclusively observed data.')
    if not df['horizon'].eq('pre_close').all(): raise ValueError('Use pre_close snapshots only (before the application deadline).')
    for c in ['snapshot_at','listed_at']:
        # Require explicit timezone, so a date-only string cannot masquerade as a precise timestamp.
        if not df[c].astype(str).str.contains(r'(?:Z|[+-]\d{2}:?\d{2})$',regex=True).all(): raise ValueError(f'{c}: require ISO timestamps with timezone offsets.')
        df[c]=pd.to_datetime(df[c],utc=True,errors='coerce')
    if df[['snapshot_at','listed_at']].isna().any().any() or (df.snapshot_at>=df.listed_at).any(): raise ValueError('Each snapshot must precede listing.')
    if df.source_url.isna().any() or df.source_url.astype(str).str.strip().eq('').any(): raise ValueError('Provenance is required on every row.')
    if df.data_kind.iloc[0]=='observed' and not df.source_url.astype(str).str.startswith('https://').all(): raise ValueError('Observed rows need HTTPS provenance links.')
    for c in list(FEATURES)+[TARGET]:
        raw=df[c]; df[c]=pd.to_numeric(raw,errors='coerce')
        if (raw.notna() & df[c].isna()).any() or np.isinf(df[c]).any(): raise ValueError(f'Invalid numeric values: {c}')
    if df[TARGET].isna().any() or (df[TARGET]<-100).any(): raise ValueError('Listing returns must be present and at least −100%.')
    for c in NONNEG:
        if (df[c]<0).any(): raise ValueError(f'{c} must be nonnegative.')
    if ((df.ofs_pct<0)|(df.ofs_pct>100)).any(): raise ValueError('OFS percentage must be in [0,100].')
    if (df.news_sentiment.abs()>1).any(): raise ValueError('Sentiment must be in [−1,1].')
    if (df[list(FEATURES)].notna().sum(axis=1)<5).any(): raise ValueError('Each IPO needs at least five known features.')
    return df.sort_values('snapshot_at').reset_index(drop=True)

def listing_return(issue, opening):
    if issue<=0 or opening<0: raise ValueError('Invalid issue/opening price.')
    return (opening/issue-1)*100

def cagr(first,last,years):
    if first<=0 or last<0 or years<=0: return np.nan
    return ((last/first)**(1/years)-1)*100

def ratio(n,d,mult=1):
    return n/d*mult if d!=0 else np.nan
