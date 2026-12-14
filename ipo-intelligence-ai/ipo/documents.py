"""Page-grounded extractive retrieval. Does not invent financial values."""
import hashlib
import re
import fitz
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

TOPICS={
 'Financials':'restated consolidated financial information revenue operations profit after tax total assets cash flows',
 'Risk factors':'risk factors dependence concentration adverse material risks uncertainty',
 'Objects of issue':'objects of offer fresh issue proceeds working capital repayment debt capital expenditure',
 'Litigation':'outstanding litigation material legal proceedings tax disputes',
 'Promoters and governance':'promoters management related party transactions conflicts corporate governance',
 'Industry and future':'industry overview growth outlook competitive strengths opportunities business strategy capacity expansion',
 'Valuation':'basis for offer price price earnings ratio peer group earnings per share return on net worth',
}

def parse_pdf(data):
    if len(data)>30*1024*1024 or not data.startswith(b'%PDF'): raise ValueError('Expected a PDF of up to 30 MB.')
    pages=[]
    with fitz.open(stream=data,filetype='pdf') as doc:
        if doc.is_encrypted: raise ValueError('Encrypted PDFs are not supported.')
        if len(doc)>1200: raise ValueError('PDF exceeds 1200-page limit.')
        for i,page in enumerate(doc):
            text=page.get_text('text')
            if text.strip(): pages.append((i+1,text[:100000]))
    if not pages: raise ValueError('No embedded text found; OCR scanned filings offline before upload.')
    return pages,hashlib.sha256(data).hexdigest()

def search_pages(pages,query,k=5):
    if not query.strip(): return []
    chunks=[]
    for page,txt in pages:
        words=re.sub(r'\s+',' ',txt).split()
        for start in range(0,len(words),170):
            s=' '.join(words[start:start+220]);
            if s: chunks.append((page,s))
    if not chunks:return []
    try:
        v=TfidfVectorizer(stop_words='english',ngram_range=(1,2),max_features=60000,sublinear_tf=True)
        matrix=v.fit_transform([x[1] for x in chunks]); scores=cosine_similarity(v.transform([query]),matrix).ravel()
    except ValueError:return []
    indices=np.argsort(-scores); out=[]; used=set()
    for i in indices:
        page,txt=chunks[i]
        if scores[i]<=0 or page in used:continue
        used.add(page); out.append({'page':page,'excerpt':txt,'relevance':float(scores[i])})
        if len(out)>=k:break
    return out

def extract_tables(data,page_no,max_tables=10):
    """Explicit PDF page selection; numeric verification remains human-in-loop."""
    with fitz.open(stream=data,filetype='pdf') as doc:
        if not 1<=page_no<=len(doc): raise ValueError('Page out of range.')
        page=doc[page_no-1]
        return [pd.DataFrame(t.extract()) for t in page.find_tables().tables[:max_tables]]
