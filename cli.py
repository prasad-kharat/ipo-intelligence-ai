"""Optional local collection and evaluation commands."""
import argparse
from pathlib import Path
import pandas as pd
from .sources import filing_links,official_pdf
from .model import train_models

def main():
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest='cmd',required=True)
    a=subs.add_parser('filings'); a.add_argument('--out',default='filings.csv')
    a=subs.add_parser('pdf'); a.add_argument('url'); a.add_argument('--out',required=True)
    a=subs.add_parser('evaluate'); a.add_argument('csv'); a.add_argument('--out',default='metrics.csv')
    args=p.parse_args()
    if args.cmd=='filings':pd.DataFrame(filing_links()).to_csv(args.out,index=False)
    elif args.cmd=='pdf':
        data,url=official_pdf(args.url); Path(args.out).write_bytes(data); print('Source:',url)
    else:
        result=train_models(pd.read_csv(args.csv)); result['metrics'].to_csv(args.out,index=False); print(result['kind'],result['sizes']); print(result['metrics'].to_string(index=False))

if __name__=='__main__':main()
