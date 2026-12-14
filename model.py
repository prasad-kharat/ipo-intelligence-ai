"""Chronological evaluation, purging labels unavailable at partition boundaries."""
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, roc_auc_score,brier_score_loss,mean_absolute_error,mean_squared_error,r2_score)
from .schema import FEATURES,TARGET,validate_history

GROUPS={
 'A · Fundamentals':list(FEATURES)[:8],
 'B · + Subscription':list(FEATURES)[:11],
 'C · + Market':list(FEATURES)[:13],
 'D · + Sentiment':list(FEATURES),
}

def split(df):
    dates=df.snapshot_at.sort_values().drop_duplicates().reset_index(drop=True)
    if len(dates)<12: raise ValueError('Insufficient unique snapshot timestamps.')
    b1=dates.iloc[int(len(dates)*.60)]; b2=dates.iloc[int(len(dates)*.80)]
    train=df[(df.snapshot_at<b1)&(df.listed_at<b1)]
    cal=df[(df.snapshot_at>=b1)&(df.snapshot_at<b2)&(df.listed_at<b2)]
    test=df[df.snapshot_at>=b2]
    if min(map(len,[train,cal,test]))<10: raise ValueError('Insufficient samples after chronological purge.')
    return train,cal,test

def pipeline(est): return make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),est)

def train_models(frame):
    df=validate_history(frame); tr,cal,te=split(df)
    ytr=tr[TARGET]; yc=cal[TARGET]; yt=te[TARGET]; bt=(yt>0).astype(int); br=(ytr>0).astype(int)
    if br.nunique()!=2: raise ValueError('Training data must contain positive and nonpositive listings.')
    models={}; rows=[]
    base=float(ytr.median()); bp=float(br.mean())
    rows.append(dict(model='Historical baseline',mae=mean_absolute_error(yt,np.full(len(te),base)),rmse=np.sqrt(mean_squared_error(yt,np.full(len(te),base))),r2=r2_score(yt,np.full(len(te),base)),accuracy=accuracy_score(bt,np.full(len(te),int(bp>=.5))),balanced_accuracy=balanced_accuracy_score(bt,np.full(len(te),int(bp>=.5))),auc=.5 if bt.nunique()==2 else np.nan,brier=brier_score_loss(bt,np.full(len(te),bp)),interval_coverage=np.nan))
    for label,requested in GROUPS.items():
        cols=[c for c in requested if tr[c].notna().any()]
        if not cols: continue
        for kind in ['Linear','Forest']:
            clf=pipeline(LogisticRegression(max_iter=1000) if kind=='Linear' else RandomForestClassifier(n_estimators=120,max_depth=5,min_samples_leaf=5,random_state=42,n_jobs=1))
            reg=pipeline(Ridge(alpha=5) if kind=='Linear' else RandomForestRegressor(n_estimators=120,max_depth=5,min_samples_leaf=5,random_state=42,n_jobs=1))
            clf.fit(tr[cols],br); reg.fit(tr[cols],ytr)
            cp=reg.predict(cal[cols]); residual=np.sort(np.abs(yc.to_numpy()-cp)); idx=min(len(residual)-1,int(np.ceil((len(residual)+1)*.90))-1); q=float(residual[idx])
            pp=clf.predict_proba(te[cols])[:,1]; rp=reg.predict(te[cols]); pred=(pp>=.5).astype(int)
            name=f'{label} / {kind}'
            rows.append(dict(model=name,mae=mean_absolute_error(yt,rp),rmse=np.sqrt(mean_squared_error(yt,rp)),r2=r2_score(yt,rp),accuracy=accuracy_score(bt,pred),balanced_accuracy=balanced_accuracy_score(bt,pred),auc=roc_auc_score(bt,pp) if bt.nunique()==2 else np.nan,brier=brier_score_loss(bt,pp),interval_coverage=float(np.mean(np.abs(yt.to_numpy()-rp)<=q))))
            models[name]=dict(clf=clf,reg=reg,cols=cols,q=q,kind=kind,test=pd.DataFrame({'company':te.company,'snapshot_at':te.snapshot_at,'actual':yt,'prediction':rp,'probability':pp}))
    return dict(models=models,metrics=pd.DataFrame(rows),sizes=[len(tr),len(cal),len(te)],kind=df.data_kind.iloc[0],dates=[str(tr.snapshot_at.min()),str(te.snapshot_at.min()),str(te.snapshot_at.max())])

def forecast(model, values):
    cols=model['cols']; x=pd.DataFrame([{k:values.get(k,np.nan) for k in cols}]); reg=model['reg']; clf=model['clf']
    if x.notna().sum(axis=1).iloc[0]<min(5,len(cols)): raise ValueError('Too few known model features.')
    r=float(reg.predict(x)[0]); p=float(clf.predict_proba(x)[0,1]); q=model['q']
    explanation=None
    if model['kind']=='Linear':
        z=reg[:-1].transform(x)[0]; coef=reg[-1].coef_; explanation=pd.DataFrame({'feature':[FEATURES[c] for c in cols],'contribution_pp':z*coef,'imputed':x.iloc[0].isna().to_numpy()})
    return dict(return_pct=r,positive_score=p,lower=max(-100,r-q),upper=max(-100,r+q),explanation=explanation,missing=int(x.isna().sum(axis=1).iloc[0]),intercept=float(reg[-1].intercept_) if model['kind']=='Linear' else None)
