from pathlib import Path
import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from ipo.schema import FEATURES,TARGET
from ipo.model import train_models,forecast
from ipo.documents import TOPICS,parse_pdf,search_pages,extract_tables
from ipo.sources import SOURCES,filing_links,official_pdf,exchange_tables
from ipo.sentiment import analyze_news
from ipo.subscriptions import validate_snapshots
from ipo.financials import analyze_financials,valuation
from ipo.market import market_features
from ipo.news_api import discover_news

ROOT=Path(__file__).parent; DATA=ROOT/'data'
st.set_page_config(page_title='IPO Intelligence AI',page_icon='📊',layout='wide')
st.markdown('''<style>.block-container{max-width:1220px;padding-top:2rem}.stMetric{border:1px solid #d9e5e5;border-radius:12px;padding:15px;background:#f4f8f8}.stMetric label{color:#35515b}.stAlert{border-radius:10px}</style>''',unsafe_allow_html=True)
st.title('IPO Intelligence AI')
st.caption('INDIAN PRIMARY MARKET  /  OPEN RESEARCH LAB  /  NO GMP INPUTS')
st.info('Educational research prototype. No investment recommendations or live listing-price targets. Synthetic results are not evidence of real-market accuracy.')
section=st.sidebar.radio('Research modules',['Start here','Official data sources','Financial analysis','Subscription tracker','Prospectus intelligence','News & market','Model laboratory','Research methodology'])
st.sidebar.caption('Public sources • auditable calculations • chronological evaluation')

def download_template(name):
    st.download_button('Download CSV template',data=(DATA/name).read_bytes(),file_name=name,mime='text/csv',key='dl_'+name)

def read_upload(upload):
    if upload.size>8*1024*1024:raise ValueError('CSV exceeds 8 MB.')
    df=pd.read_csv(upload)
    if len(df)>10000:raise ValueError('CSV exceeds 10,000 rows.')
    return df

def cutoff_input(key):
    return st.text_input('Information cutoff (ISO 8601 with timezone)',value=pd.Timestamp.now(tz='Asia/Kolkata').isoformat(timespec='seconds'),key=key)

@st.cache_data(ttl=900,max_entries=8,show_spinner=False)
def get_filings(url):return filing_links(url)

@st.cache_data(ttl=300,max_entries=8,show_spinner=False)
def get_tables(url):return exchange_tables(url)

@st.cache_resource(max_entries=3,show_spinner='Training and evaluating chronological model splits…')
def fit_history(csv_bytes):
    import io
    return train_models(pd.read_csv(io.BytesIO(csv_bytes)))

if section=='Start here':
    st.header('Evidence before speculation')
    a,b,c=st.columns(3);a.metric('Analytical inputs',len(FEATURES));b.metric('Model comparisons',9);c.metric('Data modes','Demo / observed')
    st.markdown('''The project investigates whether financial fundamentals, investor demand, broader market conditions and news improve out-of-sample predictions of IPO opening returns. It deliberately excludes grey-market premiums. Start with official source discovery, then verify financials and timestamped subscription data. The model laboratory compares feature groups and reports performance against a historical baseline.''')
    st.subheader('Fictional issuer • sample financial analysis')
    fin,features=analyze_financials(pd.read_csv(DATA/'financials_demo.csv'))
    col1,col2,col3=st.columns(3);col1.metric('Revenue CAGR',f"{features['revenue_cagr_pct']:.1f}%");col2.metric('PAT margin',f"{features['pat_margin_pct']:.1f}%");col3.metric('ROCE',f"{features['roce_pct']:.1f}%")
    st.plotly_chart(px.bar(fin,x='year',y=['revenue_cr','pat_cr'],barmode='group',labels={'value':'₹ crore','variable':'Metric'},title='Fictional historical financial performance'),use_container_width=True)
    st.markdown('**Workflow:** Official data → verified features → time-aware training → out-of-sample evaluation → transparent interpretation.')
    st.warning('No historical observed dataset is bundled. Use the synthetic dataset for software demonstration and a separately verified observed CSV for academic conclusions.')

elif section=='Official data sources':
    st.header('Official source directory')
    for name,url in SOURCES.items():st.markdown(f'[{name}]({url})')
    st.caption('SEBI advisory dated 23 November 2026 (PR 75/2026): the application omits GMP data. Exchange bids may differ from final valid subscriptions.')
    st.subheader('Fetch public SEBI filing links')
    url=st.text_input('Official SEBI index or listing page',value=SOURCES['SEBI public issues'])
    if st.button('Fetch filing links'):
        try:
            df=pd.DataFrame(get_filings(url));st.dataframe(df,use_container_width=True,column_config={'url':st.column_config.LinkColumn('Official link')});st.download_button('Export discovered links',df.to_csv(index=False),'filings.csv','text/csv')
            if df.empty:st.warning('No relevant links returned. Use the official directory directly.')
        except Exception as e:st.error(f'Fetch unsuccessful: {e}. No access controls are bypassed.')
    st.subheader('Fetch public NSE / BSE HTML tables')
    st.caption('Experimental adapter. The table is returned unmodified; users must verify category definitions, date, units and whether the values are bids or valid subscriptions.')
    ex=st.text_input('Official exchange public page URL',value=SOURCES['NSE upcoming issues'])
    if st.button('Fetch public tables'):
        try:
            tables,src=get_tables(ex);st.caption(src)
            for i,t in enumerate(tables[:8]):
                st.dataframe(t,use_container_width=True);st.download_button(f'Export table {i+1}',t.to_csv(index=False),f'exchange_table_{i+1}.csv','text/csv',key=f'table{i}')
        except Exception as e:st.error(f'Fetch unsuccessful: {e}. Use a permitted exchange export or manually verified CSV.')

elif section=='Financial analysis':
    st.header('Financial and peer valuation analysis')
    download_template('financials_template.csv');upload=st.file_uploader('Verified financial-year CSV (₹ crore)',type='csv'); st.caption('Use full fiscal years on a consistent restated consolidated basis; record filing page references separately.')
    try:
        x,features=analyze_financials(read_upload(upload) if upload else pd.read_csv(DATA/'financials_demo.csv'))
        st.caption('User-provided data; independently unverified' if upload else 'Fictional example')
        st.dataframe(x,use_container_width=True);st.plotly_chart(px.line(x,x='year',y=['revenue_cr','pat_cr','free_cash_flow_cr'],markers=True,title='Financial trends (₹ crore)'),use_container_width=True)
        c=st.columns(3);c[0].metric('Revenue CAGR',f"{features['revenue_cagr_pct']:.1f}%");c[1].metric('PAT margin',f"{features['pat_margin_pct']:.1f}%");c[2].metric('Debt / equity',f"{features['debt_equity']:.2f}x")
        st.subheader('Post-issue valuation');a,b=st.columns(2)
        price=a.number_input('Upper band / issue price (₹)',min_value=0.01,value=250.0); shares=b.number_input('Post-issue shares (crore)',min_value=0.001,value=10.0); peer=a.number_input('Comparable peer median P/E',min_value=0.0,value=28.0);size=b.number_input('Total issue size (₹ crore)',min_value=0.01,value=850.0);ofs=a.number_input('OFS (₹ crore)',min_value=0.0,value=500.0)
        vals=valuation(price,shares,float(x.pat_cr.iloc[-1]),peer,size,ofs);st.json({k:(round(v,4) if np.isfinite(v) else None) for k,v in vals.items()});st.download_button('Export calculated model features',pd.DataFrame([{**features,**{k:v for k,v in vals.items() if k in FEATURES}}]).to_csv(index=False),'financial_features.csv','text/csv')
        st.caption('ROCE uses year-end capital employed; P/E uses latest full-year PAT and post-issue equity. Different sectors may need different metrics. Negative/zero denominator ratios are unavailable, not zero.')
    except Exception as e:st.error(str(e))

elif section=='Subscription tracker':
    st.header('Subscription intelligence');download_template('subscription_template.csv');u=st.file_uploader('Timestamped QIB / NII / retail CSV',type='csv');cut=cutoff_input('sub_cutoff')
    if u:
        try:
            x=validate_snapshots(read_upload(u));t=pd.Timestamp(cut)
            if t.tzinfo is None:raise ValueError('Timezone required.')
            x=x[x.snapshot_at<=t];st.caption('User-supplied observations — verify against exchange reports.')
            if x.empty:st.warning('No eligible snapshots at cutoff.')
            else:
                last=x.iloc[-1];c=st.columns(3)
                for col,k,label in zip(c,['qib_x','nii_x','retail_x'],['QIB','NII','Retail']):col.metric(label,f'{last[k]:.2f}x')
                st.caption(f'Latest eligible snapshot: {last.snapshot_at}');st.plotly_chart(px.line(x,x='snapshot_at',y=['qib_x','nii_x','retail_x'],markers=True,labels={'value':'Subscription multiple'}),use_container_width=True);st.dataframe(x,use_container_width=True)
                st.download_button('Export eligible snapshots',x.to_csv(index=False),'eligible_subscriptions.csv','text/csv')
        except Exception as e:st.error(str(e))
    else:st.write('Upload permitted exchange snapshots. The tracker does not fabricate or estimate current subscription data.')

elif section=='Prospectus intelligence':
    st.header('Prospectus intelligence');st.caption('Extractive AI retrieval (TF-IDF), not a generative chatbot. Page citations are physical PDF page numbers. Scanned filings require OCR before upload.')
    u=st.file_uploader('Upload DRHP / RHP / prospectus PDF',type='pdf');url=st.text_input('Or enter direct SEBI PDF URL');
    if st.button('Load document'):
        try:
            data,src=(u.getvalue(),u.name) if u else official_pdf(url);pages,digest=parse_pdf(data);st.session_state['prospectus']=(data,src,pages,digest)
        except Exception as e:st.session_state.pop('prospectus',None);st.error(str(e))
    if 'prospectus' in st.session_state:
        data,src,pages,digest=st.session_state['prospectus'];st.success(f'Loaded {len(pages)} text-bearing pages');st.caption(f'Source: {src} | SHA-256: {digest}')
        topic=st.selectbox('Research topic',['Custom query',*TOPICS]);q=st.text_input('Search the prospectus',value=TOPICS.get(topic,''),key='query_'+topic)
        if q:
            hits=search_pages(pages,q);st.caption('Results ordered by lexical relevance, not a verified statement of company risk.')
            if not hits:st.warning('No matching text found.')
            for hit in hits:
                with st.expander(f"PDF page {hit['page']}  ·  retrieval score {hit['relevance']:.3f}",expanded=True):st.write(hit['excerpt']);st.caption(f"{src} — PDF p. {hit['page']}")
            if hits:st.download_button('Export evidence',pd.DataFrame(hits).assign(source=src,sha256=digest).to_csv(index=False),'prospectus_evidence.csv','text/csv')
        st.subheader('Extract tables from a selected page');page=st.number_input('Physical PDF page',min_value=1,value=1,step=1)
        if st.button('Extract page tables'):
            try:
                tables=extract_tables(data,int(page));
                if not tables:st.warning('No tables detected. Consult the original page.')
                for i,t in enumerate(tables):st.dataframe(t,use_container_width=True);st.download_button(f'Export extracted table {i+1}',t.to_csv(index=False,header=False),f'page_{page}_table_{i+1}.csv','text/csv',key=f'pdf_table{i}')
                st.caption('Verify all extracted cells, units, labels and footnotes against the original PDF before using them.')
            except Exception as e:st.error(str(e))

elif section=='News & market':
    st.header('News sentiment and market context');cut=cutoff_input('market_cutoff');st.subheader('News sentiment');download_template('news_template.csv');u=st.file_uploader('Timestamped company-specific news headlines',type='csv',key='news')
    if u:
        try:
            raw=read_upload(u);raw=raw[~raw.headline.astype(str).str.contains(r'\bGMP\b|grey market|gray market|pre-listing premium',case=False,regex=True)];x=analyze_news(raw,cut);st.caption('Simple lexical baseline; not FinBERT. Verify relevance and publication times. GMP headlines are excluded.')
            if len(x):st.metric('Mean headline sentiment',f'{x.sentiment.mean():.3f}');st.dataframe(x,use_container_width=True);st.download_button('Export scored headlines',x.to_csv(index=False),'sentiment.csv','text/csv')
            else:st.warning('No eligible non-GMP headlines.')
        except Exception as e:st.error(str(e))
    st.subheader('Discover recent company news (GDELT)')
    st.caption('Experimental live discovery, not a complete historical archive. GDELT first-seen time is not a publisher-verified publication timestamp; do not use these records in historical training without verification.')
    company=st.text_input('Company legal name',key='news_company')
    if st.button('Discover recent headlines'):
        try:
            news=discover_news(company);st.dataframe(news,use_container_width=True,column_config={'source_url':st.column_config.LinkColumn('Publisher link')})
            if news.empty:st.warning('No matching eligible headlines found.')
            else:st.metric('Mean headline sentiment (unverified)',f'{news.sentiment.mean():.3f}');st.download_button('Export discovery results',news.to_csv(index=False),'discovered_news.csv','text/csv')
        except Exception as e:st.error(f'News discovery unavailable: {e}. Use a permitted verified news CSV instead.')
    st.subheader('Market conditions');download_template('market_template.csv');m=st.file_uploader('Permitted NIFTY / VIX historical export (normalized CSV)',type='csv',key='market')
    if m:
        try:st.json(market_features(read_upload(m),cut))
        except Exception as e:st.error(str(e))

elif section=='Model laboratory':
    st.header('Out-of-sample machine learning experiments');download_template('history_template.csv');u=st.file_uploader('Verified historical IPO feature CSV',type='csv',key='history');st.caption('One pre-close snapshot per IPO. Training data must include observed listing outcomes and provenance. Do not mix observed and synthetic rows.')
    if not u:st.warning('DEMONSTRATION ONLY: the bundled 360 historical-looking IPOs are entirely fictional.')
    if st.button('Run chronological evaluation',type='primary'):
        try:
            if u:read_upload(u)
            raw=u.getvalue() if u else (DATA/'synthetic_history.csv').read_bytes(); st.session_state['model_result']=fit_history(raw); st.session_state['model_digest']=__import__('hashlib').sha256(raw).hexdigest()
        except Exception as e:st.session_state.pop('model_result',None);st.error(str(e))
    current_digest=__import__('hashlib').sha256(u.getvalue() if u else (DATA/'synthetic_history.csv').read_bytes()).hexdigest()
    if 'model_result' in st.session_state and st.session_state.get('model_digest')==current_digest:
        r=st.session_state['model_result'];st.warning('Synthetic evaluation — no real-market validity.' if r['kind']=='synthetic' else 'Observed upload — provenance and feature timestamps are user-attested, not independently verified.')
        a,b,c=st.columns(3);a.metric('Training rows',r['sizes'][0]);b.metric('Calibration rows',r['sizes'][1]);c.metric('Untouched test rows',r['sizes'][2]);st.caption(f"Test period: {r['dates'][1]} → {r['dates'][2]}")
        st.dataframe(r['metrics'].round(4),use_container_width=True);st.download_button('Download evaluation metrics',r['metrics'].to_csv(index=False),'metrics.csv','text/csv');st.plotly_chart(px.bar(r['metrics'],x='model',y='mae',title='Test MAE (percentage points) — lower is better'),use_container_width=True)
        name=st.selectbox('Inspect a fixed model (not automatically selected on test performance)',list(r['models']),index=list(r['models']).index('D · + Sentiment / Linear') if 'D · + Sentiment / Linear' in r['models'] else 0);model=r['models'][name];st.plotly_chart(px.scatter(model['test'],x='actual',y='prediction',hover_name='company',title='Held-out actual vs predicted listing returns',labels={'actual':'Observed return (%)','prediction':'Model estimate (%)'}),use_container_width=True);st.download_button('Download held-out predictions',model['test'].to_csv(index=False),'heldout_predictions.csv','text/csv')
        if r['kind']=='synthetic':
            st.subheader('Fictional IPO scenario sandbox');st.caption('The controls demonstrate model behavior only; not a real-company prediction. The output is not an official or unofficial pre-listing premium.')
            defaults=[15,10,.6,15,160,600,40,1,10,8,5,1,18,.1]; vals={};cols=st.columns(3)
            for i,k in enumerate(FEATURES):vals[k]=cols[i%3].number_input(FEATURES[k],value=float(defaults[i]),key='feature_'+k)
            if st.button('Evaluate fictional scenario'):
                try:
                    if any(vals[k]<0 for k in ['issue_size_cr','qib_x','nii_x','retail_x','india_vix']) or not 0<=vals['ofs_pct']<=100 or abs(vals['news_sentiment'])>1:raise ValueError('Input outside allowed range.')
                    f=forecast(model,vals);a,b,c=st.columns(3);a.metric('Synthetic model return',f"{f['return_pct']:.1f}%");b.metric('Positive class score',f"{f['positive_score']:.1%}");c.metric('Residual interval',f"{f['lower']:.1f}% to {f['upper']:.1f}%");st.caption('Nominal 90% split-residual interval; no coverage guarantee under market distribution shift. Class scores are not independently calibrated.')
                    if f['explanation'] is not None:st.plotly_chart(px.bar(f['explanation'].sort_values('contribution_pp'),x='contribution_pp',y='feature',orientation='h',title=f"Additive Ridge contributions (intercept {f['intercept']:.2f} pp)"),use_container_width=True)
                except Exception as e:st.error(str(e))
        else:st.info('For public research deployment, observed models expose retrospective evaluation only, not live IPO targets or recommendations.')

else:
    st.header('Research methodology & limitations');st.markdown((ROOT/'docs'/'METHODOLOGY.md').read_text(encoding='utf-8'));st.download_button('Download research methodology',(ROOT/'docs'/'METHODOLOGY.md').read_bytes(),'METHODOLOGY.md','text/markdown')
