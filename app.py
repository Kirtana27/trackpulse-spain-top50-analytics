from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from html import escape
from urllib.parse import urlparse
PALETTE=["#FF7849","#FF398A","#BD8AFF","#FF4655","#FFC078","#E9A5D9"]
px.defaults.color_discrete_sequence=PALETTE
from src.analytics import load,tracks,rotation,kpis
st.set_page_config(page_title='TRACKPULSE | Spain',page_icon='🎧',layout='wide')
st.markdown("""<style>
.stApp{background:radial-gradient(ellipse at top right,#352034,#101018 55%)}
[data-testid="stSidebar"]{background:#191722}
[data-testid="stMetric"]{background:linear-gradient(135deg,#29212e,#1c1b25);border:1px solid #493142;border-radius:18px;padding:18px}
[data-testid="stMetricValue"]{color:#ff956e}
h1,h2,h3{letter-spacing:-.7px} .hero{padding:28px;border-radius:22px;background:linear-gradient(110deg,#522b29,#392039 70%,#241e32);border:1px solid #744054;margin:8px 0 24px}.hero small{color:#ffab90;letter-spacing:2px}.hero h2{font-size:38px;margin:8px 0}.hero p{color:#e8dce8;margin:0}.tracktile{background:#211c2b;border:1px solid #493142;border-radius:16px;padding:14px;overflow:hidden}.tracktile img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px}.tracktile strong{color:#ff956e}.tracktile h3{margin:8px 0 0;font-size:19px}.tracktile p{color:#c6b8c8;margin:0}.artfallback{aspect-ratio:1;background:linear-gradient(135deg,#713a42,#392039);border-radius:10px;display:grid;place-items:center;font-size:42px}
</style>""",unsafe_allow_html=True)
@st.cache_data
def get():
    p=Path('data/raw/Atlantic_Spain.csv'); return load(p) if p.exists() else pd.read_csv('data/processed/chart.csv',parse_dates=['date'])
@st.cache_data(max_entries=12)
def summarize(frame):
    return tracks(frame)
@st.cache_data(max_entries=12)
def get_rotation(frame):
    return rotation(frame)
d=get(); st.title('🎧 TRACKPULSE.'); st.caption('SPAIN TOP 50  /  MUSIC LIFECYCLE INTELLIGENCE')
st.sidebar.markdown('### 🎧 TRACKPULSE')
page=st.sidebar.radio('Explore', ['The Pulse','Track DNA','Lifecycle Lab','Rotation Radar','Content Intelligence','Track Battle','Strategy Studio','Behind the Data'])
lo,hi=d.date.min().date(),d.date.max().date();
def reset():
    st.session_state.update(tp_dates=(lo,hi), tp_stages=sorted(d.stage.unique()), tp_content='All', tp_formats=sorted(d.album_type.unique()), tp_snapshot=d.date.min(), tp_race_launch=False)
    for key in ('tp_race_range','tp_race_step'):
        st.session_state.pop(key,None)
st.sidebar.button('Reset filters',on_click=reset)
dates=st.sidebar.date_input('Chart window',(lo,hi),min_value=lo,max_value=hi,key="tp_dates"); dates=dates if len(dates)==2 else ((dates[0],dates[0]) if dates else (lo,hi)); window=d[d.date.between(pd.Timestamp(dates[0]),pd.Timestamp(dates[1]))]; stages=st.sidebar.multiselect('Lifecycle stage',sorted(d.stage.unique()),default=sorted(d.stage.unique()),key="tp_stages"); explicit=st.sidebar.selectbox('Content',['All','Explicit','Clean'],key='tp_content'); albums=st.sidebar.multiselect('Release format',sorted(d.album_type.unique()),default=sorted(d.album_type.unique()),key="tp_formats"); f=window[window.stage.isin(stages)&window.album_type.isin(albums)]; f=f if explicit=='All' else f[f.is_explicit.eq(explicit=='Explicit')]; r=get_rotation(window); t=summarize(f); st.caption('Track metrics use selected observations; rotation always uses the complete chart in the selected date window.')
if f.empty: st.warning('No matching observations. Adjust filters.'); st.stop()
LABELS={'date':'Chart date','position':'Chart rank (1 = best)','days':'Observed chart days','stage':'Lifecycle stage','song':'Track','popularity':'Popularity score','time_to_peak':'Days to best rank','album_type':'Release format','explicit':'Explicit content','duration':'Duration (minutes)','album_size':'Tracks on release','rank_sd':'Rank volatility (SD)','pop_change':'Popularity change','pop_peak_day':'Days to peak popularity','month':'Month','churn':'Churn','stability':'Retention','count':'Observations'}
px.defaults.labels=LABELS
def chart(fig, bottom=30): st.plotly_chart(fig.update_layout(template='plotly_dark',font=dict(color='#E9DFEA'),margin=dict(l=20,r=35,t=55,b=bottom),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)'),width="stretch")
def table(x): st.dataframe(x,width="stretch",hide_index=True)
def journey(x): chart(px.line(x.sort_values('date'),x='date',y='position',color='song',line_group='track',markers=True,title='Chart rank journey').update_yaxes(autorange='reversed'))
def pick(label, options=None, index=0):
    lookup=t.set_index('track'); options=list(t.track if options is None else options); return st.selectbox(label,options,index=index,format_func=lambda k: lookup.loc[k,'song']+' — '+lookup.loc[k,'artist'])
def card(k):
    a=t.set_index('track').loc[k]; c,b=st.columns([1,3]); c.image(a.cover,width=140); b.subheader(a.song); b.caption(a.artist); b.write(f'{a.days} observed days · Peak #{a.peak} · {a.spells} chart spells'); return a
if page=='The Pulse':
    st.markdown('<div class="hero"><small>SPAIN TOP 50 · MUSIC INTELLIGENCE</small><h2>Beyond the charts.</h2><p>Discover the rise, reign and decline of music.</p></div>',unsafe_allow_html=True)
    day=st.select_slider('Chart snapshot',options=sorted(f.date.unique()),format_func=lambda x:pd.Timestamp(x).strftime('%d %b %Y'),key='tp_snapshot')
    z=f[f.date.eq(day)].sort_values('position')
    st.subheader('Featured tracks · '+pd.Timestamp(day).strftime('%d %b %Y'))
    for c,(_,row) in zip(st.columns(3),z.head(3).iterrows()):
        url=str(row.album_cover_url); valid=urlparse(url).scheme in ('https','http') and bool(urlparse(url).netloc)
        art=f'<img src="{escape(url,quote=True)}" alt="Album artwork">' if valid else '<div class="artfallback">♫</div>'
        c.markdown(f'<div class="tracktile">{art}<strong>#{int(row.position):02d}</strong><h3>{escape(str(row.song))}</h3><p>{escape(str(row.artist))}</p></div>',unsafe_allow_html=True)
    st.subheader('Performance at a glance')
    c1,c2=st.columns(2); c1.metric('Unique tracks',f'{len(t):,}'); c2.metric('Observed chart dates',f'{f.date.nunique():,}')
    names=['Average days on playlist','Entry-to-peak time (days)','Playlist churn (%)','Retention stability (%)','Explicit lifecycle score','Single / album longevity']; vals=kpis(t,r)
    for i in range(0,6,3):
        for c,n,v in zip(st.columns(3),names[i:i+3],vals[i:i+3]): c.metric(n,(f'{v:.2f}%' if '(%)' in n else f'{v:.2f}×' if n in names[4:] else f'{v:.2f}') if pd.notna(v) else 'N/A')
    st.subheader('Chart Time Machine'); st.dataframe(z[['position','album_cover_url','song','artist','popularity','stage']],column_config={'album_cover_url':st.column_config.ImageColumn('Artwork')},hide_index=True,width="stretch")
    st.subheader('Hall of fame'); chart(px.bar(t.nlargest(10,'days').sort_values('days'),x='days',y='song',orientation='h',color='days',color_continuous_scale=['#FF398A','#FF7849'],hover_data=['artist'],labels={'days':'Observed chart days','song':'Track'}).update_layout(coloraxis_showscale=False)); table(t.nlargest(10,'days')[['song','artist','days','number_one','peak']])
    st.subheader('Chart race')
    st.caption('Compare the eight longest-charting tracks in the selected filters. Higher bars indicate better ranks (51 − rank). Only observed appearances are shown.')
    if st.checkbox('Launch Chart Race',key='tp_race_launch'):
        a=f[f.track.isin(t.nlargest(8,'days').track)].copy()
        available=sorted(f.date.dt.date.unique())
        if len(available)>1:
            bounds=st.select_slider('Animation date range',options=available,value=(available[0],available[-1]),key='tp_race_range')
        else:
            bounds=(available[0],available[0])
        step=st.selectbox('Animation detail',['Fast (up to 60 frames)','Detailed (up to 120 frames)'],key='tp_race_step')
        days=[x for x in available if bounds[0]<=x<=bounds[1]]
        limit=60 if step.startswith('Fast') else 120
        if len(days)>limit:
            days=[days[round(i*(len(days)-1)/(limit-1))] for i in range(limit)]
        labels=(a[['track','song','artist']].drop_duplicates('track').set_index('track').assign(label=lambda x:x.song+' — '+x.artist).label)
        a=a[a.date.dt.date.isin(days)].copy()
        by_day={date:group.set_index('track').position for date,group in a.groupby(a.date.dt.date)}
        def bars(day):
            ranks=by_day.get(day,pd.Series(dtype=float)).reindex(labels.index)
            return go.Bar(x=[51-int(v) if pd.notna(v) else None for v in ranks],y=labels.tolist(),orientation='h',marker_color=[PALETTE[i%len(PALETTE)] for i in range(len(labels))],text=[f'#{int(v)}' if pd.notna(v) else '' for v in ranks],textposition='outside',hovertemplate='%{y}: %{text}<extra></extra>')
        frames=[go.Frame(name=str(day),data=[bars(day)]) for day in days]
        fig=go.Figure(data=[bars(days[0])],frames=frames)
        fig.update_layout(showlegend=False,xaxis=dict(range=[0,55],title='Chart rank score'),yaxis=dict(autorange='reversed'),updatemenus=[dict(type='buttons',direction='right',x=0,y=1.04,xanchor='left',yanchor='bottom',showactive=False,buttons=[dict(label='Play',method='animate',args=[None,dict(frame=dict(duration=250,redraw=True),transition=dict(duration=0),fromcurrent=True)]),dict(label='Pause',method='animate',args=[[None],dict(mode='immediate',frame=dict(duration=0,redraw=False),transition=dict(duration=0))])])],sliders=[dict(x=0,y=-0.12,len=1,xanchor='left',yanchor='top',pad=dict(t=10,b=10),steps=[dict(label=str(day),method='animate',args=[[str(day)],dict(mode='immediate',frame=dict(duration=0,redraw=True),transition=dict(duration=0))]) for day in days])])
        st.caption(f'{len(days)} sampled chart dates for animation only. All analytics retain the complete selected observations.')
        chart(fig.update_layout(height=650), bottom=130)
    else:
        st.info('Launch the animation when needed to keep the overview responsive.')

elif page=='Track DNA':
    k=pick('Search track'); card(k); x=f[f.track.eq(k)]; journey(x); chart(px.line(x,x='date',y='popularity',color='stage',markers=True,title='Popularity across lifecycle stages')); table(x[['date','position','popularity','stage','spell']])
elif page=='Lifecycle Lab':
    chart(px.histogram(f,x='stage',color='stage',title='Lifecycle stage distribution')); chart(px.histogram(t,x='time_to_peak',title='How quickly tracks reach their best rank')); k=pick('Lifecycle timeline'); journey(f[f.track.eq(k)]); chart(px.scatter(t,x='days',y='peak',hover_name='song',color='album_type',title='Longevity versus best chart rank')); st.caption('Observed days are not release age. Spells bridge missing snapshots; exit timing is uncertain across gaps.')
    from lifelines import KaplanMeierFitter
    s=d.groupby(['track','spell']).agg(start=('date','min'),end=('date','max'),days=('date','size')).reset_index(); s=s[s.start.gt(d.date.min()) & s.track.isin(t.track)]; s['event']=s.end.lt(d.date.max()); s=s[~s.end.isin(d.date.drop_duplicates().sort_values().loc[lambda x:x.diff().shift(-1).dt.days.gt(1)])];
    if not s.empty:
        km=KaplanMeierFitter().fit(s.days,event_observed=s.event); chart(px.line(km.survival_function_.reset_index(),x='timeline',y='KM_estimate',title='Observed spell persistence (full history)'))
elif page=='Rotation Radar':
    chart(px.line(r,x='date',y=['entries','exits'],title='Daily chart arrivals and departures')); chart(px.line(r,x='date',y=['churn','stability'],title='Daily churn and retention').update_yaxes(tickformat='.0%')); m=r.assign(month=r.date.dt.to_period('M').astype(str)).groupby('month',as_index=False).churn.mean(); chart(px.bar(m,x='month',y='churn',title='Monthly average chart churn').update_yaxes(tickformat='.1%')); table(t[t.spells.gt(1)].sort_values('spells',ascending=False)[['song','artist','spells']]); st.download_button('Download rotation',r.to_csv(index=False),'rotation.csv')
elif page=='Content Intelligence':
    st.subheader('What makes tracks stay?')
    c1,c2=st.columns(2)
    with c1: chart(px.box(t.assign(content=t.explicit.map({True:'Explicit',False:'Clean'})),x='content',y='days',color='content',title='Longevity by content type'))
    with c2: chart(px.box(t,x='album_type',y='days',color='album_type',title='Longevity by release format'))
    c1,c2=st.columns(2)
    with c1: chart(px.scatter(t.assign(duration=t.duration/60000),x='duration',y='days',hover_name='song',title='Track duration and longevity'))
    with c2: chart(px.scatter(t,x='album_size',y='rank_sd',hover_name='song',title='Release size and rank volatility'))
    chart(px.box(f,x='stage',y='pop_change',color='stage',title='Popularity change by lifecycle stage')); chart(px.histogram(t,x='pop_peak_day',title='Time to peak popularity')); st.caption('Rank standard deviation measures volatility; lower is more stable. Popularity change is within observed spells.')
elif page=='Track Battle':
    st.subheader('Head-to-head track comparison')
    if len(t)<2: st.info('Select filters that include at least two tracks.'); st.stop()
    c1,c2=st.columns(2)
    with c1: a=pick('Track A'); card(a)
    with c2: b=pick('Track B',t.loc[t.track.ne(a),'track']); card(b)
    journey(f[f.track.isin([a,b])]); table(t[t.track.isin([a,b])][['song','days','peak','time_to_peak','pop_peak','rank_sd']].rename(columns=LABELS))
elif page=='Strategy Studio':
    st.subheader('Evidence for release and promotion planning')
    formats=t.groupby('album_type').days.agg(['count','mean','median']).reset_index(); content=t.groupby('explicit').days.agg(['count','mean','median']).reset_index(); content['Content']=content.explicit.map({True:'Explicit',False:'Clean'})
    c1,c2=st.columns(2)
    with c1: chart(px.bar(formats,x='album_type',y='mean',color='album_type',title='Average longevity by release format',labels={'mean':'Mean observed days'},text_auto='.1f'))
    with c2: chart(px.bar(content,x='Content',y='mean',color='Content',title='Average longevity by content',labels={'mean':'Mean observed days'},text_auto='.1f'))
    if len(formats)>1:
        best=formats.loc[formats['mean'].idxmax()]; st.info(f"{best.album_type.title()} tracks have the highest observed mean longevity ({best['mean']:.1f} days) in this selection. Compare sample sizes before planning a release.")
    table(formats.round(2)); table(content.drop(columns='explicit').round(2)); st.markdown('### Recommended actions'); st.write('Test promotion around observed decline; compare formats using segment size and longevity. Do not infer causal effects or actual release freshness. Government stakeholders may use aggregate content trends for monitoring, not individual targeting.')
else:
    st.subheader('Methodology and data quality'); st.write('555 observed dates; duplicate date resolved by retaining last row per rank; missing dates excluded from rotation. Track identity: normalized title + artist. Metadata uses first selected observation. New entry: first seven observed spell days; peak: top 10 and rank change ≤2; growth/decline: improvement/deterioration >2; otherwise mature (residual category).'); st.write('KPIs: mean observed days; mean calendar days to first best rank; mean daily exits / 50; mean overlap / 50; explicit / clean mean days; single / album mean days. No actual release dates or confirmed exit dates.'); table(t.assign(duration=(t.duration/60000).round(2)).rename(columns=LABELS)); st.download_button('Download track summary',t.rename(columns={'duration':'duration_ms'}).to_csv(index=False),'tracks.csv')
