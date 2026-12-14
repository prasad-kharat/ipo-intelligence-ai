"""Transparent lexical baseline, optionally replaceable by a validated FinBERT adapter."""
import re
import pandas as pd
POS={'growth','profit','profitable','expansion','strong','surge','improve','improved','upgrade','gain','record','increase','increased','opportunity','robust','beat','positive','demand'}
NEG={'loss','losses','decline','debt','litigation','fraud','weak','downgrade','risk','risks','fall','slump','concern','negative','default','slowdown','penalty','uncertainty'}

def score(text):
    words=re.findall(r'[a-z]+',str(text).lower()); p=sum(w in POS for w in words); n=sum(w in NEG for w in words)
    return (p-n)/(p+n) if p+n else 0.0

def analyze_news(df,cutoff):
    cols={'published_at','headline','source_url'}
    if not cols.issubset(df):raise ValueError('News CSV needs published_at, headline, source_url.')
    x=df.copy()
    if not x.published_at.astype(str).str.contains(r'(?:Z|[+-]\d{2}:?\d{2})$',regex=True).all():raise ValueError('News timestamps require timezone.')
    x['published_at']=pd.to_datetime(x.published_at,utc=True,errors='coerce'); cutoff=pd.Timestamp(cutoff)
    if cutoff.tzinfo is None:raise ValueError('Cutoff requires timezone.')
    if x.published_at.isna().any() or x.headline.isna().any() or not x.source_url.astype(str).str.startswith('https://').all():raise ValueError('Invalid article timestamp, headline or URL.')
    x=x[x.published_at<=cutoff].drop_duplicates('headline').copy(); x['sentiment']=x.headline.map(score)
    return x.sort_values('published_at',ascending=False)
