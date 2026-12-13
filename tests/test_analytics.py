from src.analytics import *
def test_chart():
    d=load('data/raw/Atlantic_Spain.csv'); t=tracks(d); r=rotation(d)
    assert len(d)==27750 and len(t)==575
    assert t.days.sum()==len(d)
    assert np.allclose(r.churn+r.stability,1)
    assert (r.entries==r.exits).all()
