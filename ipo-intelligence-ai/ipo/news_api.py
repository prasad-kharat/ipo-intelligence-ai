"""Opt-in GDELT headline discovery. First-seen timestamps are NOT publication times."""
import re
from urllib.parse import urlparse
import pandas as pd
import requests
from .sentiment import score

API='https://api.gdeltproject.org/api/v2/doc/doc'
GMP_PATTERN=r'\bGMP\b|grey market|gray market|pre-listing premium'

def normalize_articles(articles):
    rows=[]
    for a in articles:
        title=str(a.get('title','')).strip();url=str(a.get('url',''));seen=pd.to_datetime(a.get('seendate',''),format='%Y%m%dT%H%M%SZ',utc=True,errors='coerce')
        if not title or urlparse(url).scheme!='https' or pd.isna(seen) or re.search(GMP_PATTERN,title,re.I):continue
        rows.append({'first_seen_at':seen,'headline':title,'source_url':url,'sentiment':score(title)})
    x=pd.DataFrame(rows,columns=['first_seen_at','headline','source_url','sentiment'])
    return x.drop_duplicates('headline').sort_values('first_seen_at',ascending=False)

def discover_news(company,days=14):
    company=company.strip()
    if not 3<=len(company)<=100 or not re.fullmatch(r'[\w .&\-(),]+',company):raise ValueError('Enter a plain company name, 3–100 characters.')
    if not 1<=days<=30:raise ValueError('Lookback must be 1–30 days.')
    params={'query':f'"{company}" sourcelang:english','mode':'artlist','format':'json','maxrecords':75,'timespan':f'{days}d','sort':'DateDesc'}
    with requests.get(API,params=params,timeout=(8,20),allow_redirects=False,stream=True) as r:
        r.raise_for_status()
        if r.is_redirect:raise ValueError('Unexpected redirect.')
        data=bytearray()
        for chunk in r.iter_content(65536):
            data.extend(chunk)
            if len(data)>2*1024*1024:raise ValueError('News response too large.')
    import json
    return normalize_articles(json.loads(data).get('articles',[]))
