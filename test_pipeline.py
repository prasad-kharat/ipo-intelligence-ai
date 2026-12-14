import numpy as np
import pandas as pd
import pytest
import fitz
from ipo.schema import validate_history,listing_return,cagr,FEATURES
from ipo.demo import generate
from ipo.model import train_models,split,forecast
from ipo.documents import parse_pdf,search_pages
from ipo.sources import allowed
from ipo.sentiment import analyze_news
from ipo.subscriptions import validate_snapshots
from ipo.financials import analyze_financials,valuation
from ipo.market import market_features

@pytest.fixture(scope='module')
def trained():return train_models(generate())

def test_returns():
    assert listing_return(100,120)==pytest.approx(20)
    assert cagr(100,121,2)==pytest.approx(10)
    assert np.isnan(cagr(0,121,2))

def test_invalid_future_snapshot():
    x=generate();x.loc[0,'snapshot_at']=x.loc[0,'listed_at'];
    with pytest.raises(ValueError):validate_history(x)

def test_no_mixed_data():
    x=generate();x.loc[0,'data_kind']='observed'
    with pytest.raises(ValueError):validate_history(x)

def test_split_purge():
    a,b,c=split(validate_history(generate()));assert a.listed_at.max()<b.snapshot_at.min();assert b.listed_at.max()<c.snapshot_at.min();assert set(a.ipo_id).isdisjoint(c.ipo_id)

def test_model_metrics(trained):
    assert len(trained['metrics'])==9;assert trained['kind']=='synthetic';assert np.isfinite(trained['metrics'].mae).all();assert all(s>=10 for s in trained['sizes'])

def test_forecast_explanation(trained):
    m=trained['models']['D · + Sentiment / Linear'];x=generate().iloc[0].to_dict();f=forecast(m,x);assert 0<=f['positive_score']<=1;assert f['lower']<=f['upper'];assert f['intercept']+f['explanation'].contribution_pp.sum()==pytest.approx(f['return_pct'])

def test_document_search():
    doc=fitz.open();doc.new_page().insert_text((72,72),'Revenue operations and restated financial information.');doc.new_page().insert_text((72,72),'Material outstanding litigation and legal disputes.');data=doc.tobytes();doc.close();pages,digest=parse_pdf(data);assert len(digest)==64;assert search_pages(pages,'litigation legal')[0]['page']==2

def test_url_allowlist():
    assert allowed('https://www.sebi.gov.in/filings/public-issues.html');assert not allowed('https://sebi.gov.in.evil.example/file.pdf');assert not allowed('http://sebi.gov.in/');assert not allowed('https://sebi.gov.in:8080/');assert not allowed('https://user@sebi.gov.in/')

def test_news_cutoff():
    df=pd.DataFrame({'published_at':['2026-01-01T09:00:00+05:30','2026-01-03T09:00:00+05:30'],'headline':['Strong profit growth','Weak demand'],'source_url':['https://example.com/a','https://example.com/b']});x=analyze_news(df,'2026-01-02T09:00:00+05:30');assert len(x)==1 and x.sentiment.iloc[0]==1

def test_subscription_validation():
    df=pd.DataFrame({'snapshot_at':['2026-01-01T10:00:00+05:30'],'qib_x':[2],'nii_x':[3],'retail_x':[1],'source_url':['https://example.com/']});assert len(validate_snapshots(df))==1;df.loc[0,'qib_x']=-1
    with pytest.raises(ValueError):validate_snapshots(df)

def test_financials():
    x=pd.read_csv('data/financials_demo.csv');a,f=analyze_financials(x);assert f['pat_margin_pct']==pytest.approx(155/1200*100);assert a.free_cash_flow_cr.iloc[-1]==82;v=valuation(250,10,155,28,850,500);assert v['market_cap_cr']==2500;assert v['ofs_pct']==pytest.approx(500/850*100)

def test_market_cutoff():
    df=pd.DataFrame({'session_at':pd.date_range('2025-01-01',periods=22,tz='Asia/Kolkata').astype(str),'nifty_close':range(100,122),'india_vix':range(10,32),'source_url':'https://example.com/'});v=market_features(df,'2025-01-21T23:00:00+05:30');assert v['nifty_20d_pct']==pytest.approx(20);assert v['india_vix']==30

def test_gdelt_discovery_normalization():
    from ipo.news_api import normalize_articles
    x=normalize_articles([{'title':'Issuer strong profit growth','url':'https://example.com/ipo','seendate':'20261214T040000Z'},{'title':'IPO GMP rises','url':'https://example.com/gmp','seendate':'20261214T040000Z'}]);assert len(x)==1;assert x.sentiment.iloc[0]==1;assert 'published_at' not in x.columns
