"""Market and news features from timestamped, permitted exports."""
import pandas as pd
import numpy as np

def market_features(frame,cutoff):
    need={'session_at','nifty_close','india_vix','source_url'}
    if not need.issubset(frame):raise ValueError('Missing market columns: '+', '.join(need-set(frame)))
    x=frame.copy(); cutoff=pd.Timestamp(cutoff)
    if cutoff.tzinfo is None:raise ValueError('Timezone-aware cutoff required.')
    if not x.session_at.astype(str).str.contains(r'(?:Z|[+-]\d{2}:?\d{2})$',regex=True).all():raise ValueError('Timezone-aware session timestamps required.')
    x['session_at']=pd.to_datetime(x.session_at,utc=True,errors='coerce')
    if x.session_at.isna().any() or x.session_at.duplicated().any() or not x.source_url.astype(str).str.startswith('https://').all():raise ValueError('Invalid timestamp or provenance.')
    for c in ['nifty_close','india_vix']:
        x[c]=pd.to_numeric(x[c],errors='coerce')
        if x[c].isna().any() or (x[c]<=0).any() or np.isinf(x[c]).any():raise ValueError(f'Invalid {c}.')
    x=x[x.session_at<=cutoff].sort_values('session_at')
    if len(x)<21:raise ValueError('At least 21 available sessions are required for a 20-session return.')
    return {'nifty_20d_pct':float((x.nifty_close.iloc[-1]/x.nifty_close.iloc[-21]-1)*100),'india_vix':float(x.india_vix.iloc[-1]),'session_at':str(x.session_at.iloc[-1])}
