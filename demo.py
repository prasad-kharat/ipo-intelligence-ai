"""Deterministic fictional data. Never represents market observations."""
from pathlib import Path
import numpy as np
import pandas as pd

def generate(n=360,seed=42):
    rng=np.random.default_rng(seed)
    date=pd.date_range('2016-01-04 14:30',periods=n,freq='10D',tz='Asia/Kolkata')
    growth=rng.normal(16,17,n); margin=rng.normal(10,8,n); debt=rng.lognormal(-.5,.7,n)
    qib=rng.lognormal(2.1,1.1,n); nii=rng.lognormal(2,.9,n); retail=rng.lognormal(1.5,.8,n)
    pe=rng.lognormal(0,.45,n); sentiment=rng.uniform(-1,1,n); market=rng.normal(1,4,n)
    y=2+0.15*growth+0.35*margin+4*np.log1p(qib)+1.8*np.log1p(nii)-9*pe+3*sentiment+1.0*market+rng.normal(0,12,n)
    df=pd.DataFrame(dict(ipo_id=[f'DEMO-{i+1:04}' for i in range(n)],company=[f'Fictional Issuer {i+1:04}' for i in range(n)],snapshot_at=date,listed_at=date+pd.Timedelta(days=4),source_url='synthetic://generator-v1',horizon='pre_close',data_kind='synthetic',revenue_cagr_pct=growth,pat_margin_pct=margin,debt_equity=debt,roce_pct=rng.normal(15,8,n),operating_cash_flow_cr=rng.normal(160,120,n),issue_size_cr=rng.lognormal(6.1,.8,n),ofs_pct=rng.uniform(0,100,n),pe_relative=pe,qib_x=qib,nii_x=nii,retail_x=retail,nifty_20d_pct=market,india_vix=rng.uniform(10,35,n),news_sentiment=sentiment,listing_return_pct=y))
    return df

if __name__=='__main__':
    generate().to_csv(Path(__file__).resolve().parents[1]/'data'/'synthetic_history.csv',index=False)
