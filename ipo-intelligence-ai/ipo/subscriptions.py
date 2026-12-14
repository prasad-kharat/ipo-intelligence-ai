import pandas as pd
import numpy as np

def validate_snapshots(df):
    need=['snapshot_at','qib_x','nii_x','retail_x','source_url']
    if not set(need).issubset(df):raise ValueError('Required columns: '+', '.join(need))
    x=df.copy()
    if not x.snapshot_at.astype(str).str.contains(r'(?:Z|[+-]\d{2}:?\d{2})$',regex=True).all():raise ValueError('Use timezone-aware timestamps.')
    x['snapshot_at']=pd.to_datetime(x.snapshot_at,utc=True,errors='coerce')
    if x.snapshot_at.isna().any() or x.snapshot_at.duplicated().any():raise ValueError('Snapshot timestamps must be valid and unique.')
    for c in need[1:4]:
        x[c]=pd.to_numeric(x[c],errors='coerce')
        if x[c].isna().any() or (x[c]<0).any() or np.isinf(x[c]).any():raise ValueError(f'Invalid {c}.')
    if not x.source_url.astype(str).str.startswith(('https://','synthetic://')).all():raise ValueError('Every snapshot must have provenance.')
    return x.sort_values('snapshot_at')
