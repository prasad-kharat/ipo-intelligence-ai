"""Conservative, opt-in retrieval of official filings; no login/captcha bypass."""
from urllib.parse import urlparse,urljoin,parse_qs
import requests
from bs4 import BeautifulSoup

SEBI_INDEX='https://www.sebi.gov.in/filings/public-issues.html'
SEBI_HOSTS={'www.sebi.gov.in','sebi.gov.in'}
SOURCES={
 'SEBI public issues':SEBI_INDEX,
 'NSE upcoming issues':'https://www.nseindia.com/market-data/all-upcoming-issues-ipo',
 'BSE public issues':'https://www.bseindia.com/publicissue.html',
 'SEBI market data directory':'https://www.sebi.gov.in/Curation_Links_for_Securities_Market_Data.html',
 'SEBI GMP advisory':'https://www.sebi.gov.in/media-and-notifications/press-releases/nov-2026/advisory-regarding-unregulated-pre-listing-premium-often-called-as-grey-market-premium-gmp-for-upcoming-initial-public-offers-ipos-_105942.html',
}

def allowed(url):
    p=urlparse(url)
    try: return p.scheme=='https' and p.hostname in SEBI_HOSTS and p.port in (None,443) and not p.username and not p.password
    except ValueError: return False

def fetch(url,limit=25*1024*1024):
    for _ in range(4):
        if not allowed(url): raise ValueError('Only official HTTPS SEBI URLs are permitted.')
        with requests.get(url,timeout=(8,20),stream=True,allow_redirects=False,headers={'User-Agent':'IPO-Intelligence-Academic/1.0 (public filings research)'}) as r:
            if r.is_redirect:
                url=urljoin(url,r.headers['Location']); continue
            r.raise_for_status(); data=bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>limit: raise ValueError('Remote file exceeds configured limit.')
            return bytes(data),url
    raise ValueError('Too many redirects.')

def filing_links(url=SEBI_INDEX):
    data,final=fetch(url,3*1024*1024)
    soup=BeautifulSoup(data,'html.parser'); out=[]; seen=set()
    for a in soup.select('a[href]'):
        href=urljoin(final,a['href']); text=' '.join(a.stripped_strings) or a.get('title','')
        if allowed(href) and href not in seen and ('.pdf' in href.lower() or 'public-issues' in href or 'doListing' in href or '/filings/' in href):
            seen.add(href); out.append({'title':text or href.split('/')[-1],'url':href})
    for tag in soup.select('iframe[src],embed[src],object[data]'):
        href=urljoin(final,tag.get('src') or tag.get('data',''))
        candidates=[href,*parse_qs(urlparse(href).query).get('file',[])]
        for candidate in candidates:
            candidate=urljoin(final,candidate)
            if allowed(candidate) and '.pdf' in urlparse(candidate).path.lower() and candidate not in seen:
                seen.add(candidate);out.append({'title':'Embedded official PDF','url':candidate})
    return out[:100]

def official_pdf(url):
    data,final=fetch(url)
    if not data.startswith(b'%PDF'): raise ValueError('Link did not return a PDF. Open the filing page and copy its direct PDF link.')
    return data,final

# Only these known public exchange hosts can be queried; no arbitrary remote URL proxy.
EXCHANGE_HOSTS={'www.nseindia.com','nseindia.com','www.nseindia.in','nseindia.in','www.nse.in','www.bseindia.com','bseindia.com','data.nseindia.com'}

def exchange_tables(url):
    """Retrieve public HTML tables only; schemas vary and are never guessed."""
    import io
    import pandas as pd
    for _ in range(4):
        p=urlparse(url)
        if p.scheme!='https' or p.hostname not in EXCHANGE_HOSTS or p.port not in (None,443) or p.username or p.password:
            raise ValueError('Only HTTPS official exchange pages are supported.')
        with requests.get(url,timeout=(8,20),stream=True,allow_redirects=False,headers={'User-Agent':'IPO-Intelligence-Academic/1.0'}) as r:
            if r.is_redirect:
                url=urljoin(url,r.headers['Location']);continue
            r.raise_for_status(); data=bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>3*1024*1024:raise ValueError('Page exceeds size limit.')
            try:return pd.read_html(io.StringIO(bytes(data).decode('utf-8',errors='replace'))),url
            except ValueError:raise ValueError('No accessible HTML table. Use an authorized export; JavaScript, authentication and blocking are not bypassed.')
    raise ValueError('Too many redirects.')
