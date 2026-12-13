import pandas as pd
import numpy as np

def load(path, snapshot='last'):
    d=pd.read_csv(path); d['date']=pd.to_datetime(d.date,format='%d-%m-%Y'); d['track']=d.song.str.normalize('NFKC').str.strip().str.replace(r'\s+',' ',regex=True).str.casefold()+' | '+d.artist.str.normalize('NFKC').str.strip().str.replace(r'\s+',' ',regex=True).str.casefold()
    d=d.drop_duplicates(['date','position'],keep=snapshot).sort_values(['date','position']).reset_index(drop=True)
    assert d.groupby('date').size().eq(50).all() and d.position.between(1,50).all()
    assert not d.duplicated(['date','track']).any()
    dates=sorted(d.date.unique()); d['snapshot']=d.date.map({v:i for i,v in enumerate(dates)})
    d=d.sort_values(['track','date']); g=d.groupby('track'); d['spell']=g.snapshot.diff().ne(1).groupby(d.track).cumsum(); g=d.groupby(['track','spell']); d['age']=g.cumcount()+1; d['change']=g.position.diff(); d['pop_change']=g.popularity.diff(); d['stage']=np.select([d.age.le(7),d.position.le(10)&d.change.abs().le(2),d.change.lt(-2),d.change.gt(2)],['New entry','Peak','Growth','Decline'],default='Mature'); return d

def tracks(d):
    g=d.sort_values('date').groupby('track'); t=g.agg(song=('song','first'),artist=('artist','first'),entry=('date','min'),last=('date','max'),days=('date','nunique'),peak=('position','min'),pop_peak=('popularity','max'),explicit=('is_explicit','first'),album_type=('album_type','first'),duration=('duration_ms','first'),album_size=('total_tracks','first'),spells=('spell','nunique'),rank_sd=('position','std'),cover=('album_cover_url','first'),number_one=('position',lambda x:(x==1).sum())); p=d.sort_values(['position','date']).drop_duplicates('track').set_index('track').date; q=d.sort_values(['popularity','date'],ascending=[False,True]).drop_duplicates('track').set_index('track').date; t['time_to_peak']=(p-t.entry).dt.days; t['pop_peak_day']=(q-t.entry).dt.days; return t.reset_index()

def rotation(d):
    rows=[]; prev=None; last=None
    for date,g in d.groupby('date'):
        cur=set(g.track)
        if prev is not None and (date-last).days==1: rows.append((date,len(cur-prev),len(prev-cur),len(prev&cur)/50, len(prev-cur)/50))
        prev=cur; last=date
    return pd.DataFrame(rows,columns=['date','entries','exits','stability','churn'])

def kpis(t,r):
    def ratio(a,b): return a/b if pd.notna(b) and b else np.nan
    e=t.groupby('explicit').days.mean(); a=t.groupby('album_type').days.mean()
    return [t.days.mean(),t.time_to_peak.mean(),r.churn.mean()*100,r.stability.mean()*100,ratio(e.get(True,np.nan),e.get(False,np.nan)),ratio(a.get('single',np.nan),a.get('album',np.nan))]
