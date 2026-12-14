"""Auditable financial calculations; input figures must use consistent units."""
import numpy as np
import pandas as pd
from .schema import cagr,ratio

COLS=['year','revenue_cr','pat_cr','ebit_cr','debt_cr','equity_cr','capital_employed_cr','operating_cash_flow_cr','capex_cr']

def analyze_financials(frame):
    if not set(COLS).issubset(frame): raise ValueError('Missing columns: '+', '.join(set(COLS)-set(frame)))
    x=frame[COLS].copy()
    for c in COLS:
        x[c]=pd.to_numeric(x[c],errors='raise')
        if x[c].isna().any() or np.isinf(x[c]).any(): raise ValueError(f'Missing or invalid value: {c}')
    if len(x)<2 or x.year.duplicated().any() or (x.year%1!=0).any():raise ValueError('Provide at least two distinct full financial years.')
    if (x[['revenue_cr','debt_cr','capex_cr']]<0).any().any():raise ValueError('Revenue, debt and cash capex must be nonnegative.')
    x=x.sort_values('year').reset_index(drop=True)
    x['pat_margin_pct']=np.where(x.revenue_cr>0,x.pat_cr/x.revenue_cr*100,np.nan)
    x['debt_equity']=np.where(x.equity_cr>0,x.debt_cr/x.equity_cr,np.nan)
    x['roce_pct']=np.where(x.capital_employed_cr>0,x.ebit_cr/x.capital_employed_cr*100,np.nan)
    x['free_cash_flow_cr']=x.operating_cash_flow_cr-x.capex_cr
    last=x.iloc[-1]; first=x.iloc[0]
    features={k:float(last[k]) for k in ['pat_margin_pct','debt_equity','roce_pct','operating_cash_flow_cr']}
    features['revenue_cagr_pct']=cagr(first.revenue_cr,last.revenue_cr,last.year-first.year)
    return x,features

def valuation(price,post_shares_cr,pat_cr,peer_pe,issue_cr,ofs_cr):
    if not all(np.isfinite([price,post_shares_cr,pat_cr,peer_pe,issue_cr,ofs_cr])):raise ValueError('Finite values required.')
    if price<=0 or post_shares_cr<=0 or issue_cr<=0 or not 0<=ofs_cr<=issue_cr:raise ValueError('Invalid IPO offer values.')
    market_cap=price*post_shares_cr
    pe=market_cap/pat_cr if pat_cr>0 else np.nan
    return {'market_cap_cr':market_cap,'ipo_pe':pe,'pe_relative':pe/peer_pe if peer_pe>0 else np.nan,'issue_size_cr':issue_cr,'ofs_pct':ofs_cr/issue_cr*100}
