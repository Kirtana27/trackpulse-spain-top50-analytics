from src.analytics import *
from pathlib import Path
p=Path('data/raw/Atlantic_Spain.csv')
d=load(p); t=tracks(d); r=rotation(d)
assert len(d)==27750 and d.date.nunique()==555 and t.days.sum()==len(d)
assert (r.entries==r.exits).all() and np.allclose(r.churn+r.stability,1)
print('PASS:',len(d),'rows;',len(t),'normalized tracks;',len(r),'consecutive transitions')
print('KPIs:',kpis(t,r)); print('First snapshot sensitivity:',kpis(tracks(load(p,'first')),rotation(load(p,'first'))))
Path('data/processed').mkdir(parents=True,exist_ok=True); d.to_csv('data/processed/chart.csv',index=False)
