from survey_tools import compare,video,map_view,get_model
from pathlib import Path
import hashlib
import sqlite3
import pandas as pd
import streamlit as st
from engine import load,detect,report,names

st.set_page_config(page_title='RoadGuard AI',layout='wide')
st.markdown("""<style>
.stMainBlockContainer{max-width:1220px;padding-top:4rem}
[data-testid=stMetric]{background:white;border:1px solid #d6e3e0;border-radius:16px;padding:15px 21px}
[data-testid=stMetricValue]{color:#087966;font-weight:650}
[data-testid=stImage] img{border-radius:12px}
[data-testid=stTabs] [role=tablist]{gap:1.5rem;margin-bottom:1rem}
[data-testid=stTabs] [role=tab]{height:48px}
[data-testid=stTabs] [aria-selected=true] p{font-weight:700}
.brand{background:linear-gradient(110deg,#0c2835,#10504c);padding:20px 26px;color:white;border-radius:18px;display:flex;justify-content:space-between;align-items:center}
.brand b{font-size:24px;letter-spacing:-.8px}.brand span{color:#72e4c3}
.brand small{letter-spacing:1.6px;font-weight:600;font-size:11px}
@media(max-width:650px){.brand small{display:none}.brand{padding:12px 16px}h1{font-size:28px!important}}
</style><div class="brand"><b>RoadGuard <span>AI</span></b><small>ROAD SURVEY &nbsp; / &nbsp; HOSTED CPU</small></div>""",unsafe_allow_html=True)
st.title('Road surface inspection')
st.caption('Uploads are processed on this server. Avoid sensitive images and coordinates. Session history resets on refresh. Export the CSV to keep it.')
db=sqlite3.connect(':memory:')
if 'survey_bytes' in st.session_state:
    db.deserialize(st.session_state.survey_bytes)
db.execute("""CREATE TABLE IF NOT EXISTS inspections
(id TEXT PRIMARY KEY, saved TEXT DEFAULT (datetime('now','localtime')),
potholes INTEGER, cracks INTEGER, coverage REAL, grade TEXT, lat REAL, lon REAL, threshold REAL)""")
if 'detector' not in [col[1] for col in db.execute('PRAGMA table_info(inspections)')]:
    db.execute("ALTER TABLE inspections ADD COLUMN detector TEXT DEFAULT 'SafeVixAI YOLOv8n'")
    db.commit()
scan,motion,history,results,lab=st.tabs(['Inspect a photo','Video review','Survey dashboard','Model comparison','Training lab'])
models={'SawantTej YOLO11n':'road.onnx','SafeVixAI YOLOv8n':'pothole.onnx'}
if Path('verified.onnx').exists():
    models['RoadGuard Verified YOLO11n']='verified.onnx'
if Path('pilot.onnx').exists():
    models['RoadGuard CPU pilot']='pilot.onnx'
examples={'Pothole · 278':'India_000278','Crack · 222':'India_000222','Mixed results · 043':'India_000043'}
with scan:
    left,right=st.columns([4,7],gap='large')
    with left.container(border=True):
        st.subheader('Road photo')
        source=st.radio('Image source',['Upload','Try a sample'],horizontal=True,label_visibility='collapsed',key='photo_source')
        if source=='Upload':
            f=st.file_uploader('Choose a clear view of the road',type=['png','jpg','jpeg'])
            raw=f.getvalue() if f else None
        else:
            example=examples[st.selectbox('RDD2022 India',list(examples),key='photo_choice')]
            raw=Path('samples',example+'.jpg').read_bytes()
            st.caption('Arya et al. · RDD2022 via ashmeera · CC BY-SA 4.0')
        detector=st.selectbox('Detector',list(models))
        if detector=='RoadGuard CPU pilot': st.warning('Experimental 10-epoch CPU run. The separate 50-epoch Colab model is reported in Model comparison.')
        threshold=st.slider('Minimum confidence',0.1,0.9,0.25,0.05)
        lat=lon=None
        if st.checkbox('Add a map location'):
            lat=st.number_input('Latitude',-90.,90.,value=None,format='%.6f')
            lon=st.number_input('Longitude',-180.,180.,value=None,format='%.6f')
        st.caption('Inference runs on the hosted CPU. Map tiles require internet.')
    with right.container(border=True):
        if raw is None:
            st.subheader('Explore a sample inspection')
            st.caption('Example 278 · RDD2022 India · Arya et al. via ashmeera · CC BY-SA 4.0')
            st.image('samples/India_000278.jpg',width='stretch')
            def use_sample():
                st.session_state.photo_source='Try a sample'
                st.session_state.photo_choice=list(examples)[0]
            st.button('Inspect this example',on_click=use_sample,type='primary')
        else:
            key=hashlib.sha256(raw).hexdigest()
            try:
                if st.session_state.get('last')!=(key,threshold,detector):
                    with st.spinner('Inspecting road surface...'):
                        st.session_state.result=detect(get_model(models[detector]),raw,threshold)
                        st.session_state.last=(key,threshold,detector)
                im,rows,cov,grade=st.session_state.result
            except (OSError,ValueError) as e:
                st.error(str(e))
                st.stop()
            compare(raw,im)
            counts=[sum(r[0].lower().endswith(n.lower()) for r in rows) for n in names]
            if rows:
                st.caption('   •   '.join(f'{label} {score:.0%}' for label,score in rows))
            else:
                st.warning('No detections at this threshold. Check the photo manually for missed damage.')
            for col,n,v in zip(st.columns(3 if detector=="SafeVixAI YOLOv8n" else 2),names,counts): col.metric(n+'s',v)
            summary=f'{counts[0]} potholes | {counts[1]} cracks | {cov:.2f}% coverage | {grade} | Threshold {threshold:.0%}'
            st.write(f'**Visual severity · {grade}**  /  {cov:.2f}% damage box coverage')
            st.caption('Low below 5%, medium from 5%, high from 15%. Experimental image-based estimate only. Verify on site.')
            if (lat is None)!=(lon is None): st.warning('Enter both coordinates to include a location.')
            else:
                loc='Location unspecified' if lat is None else f'Coordinates: {lat}, {lon}'
                if source=='Try a sample': loc+=f' | {example} - Arya et al. RDD2022 / ashmeera (CC BY-SA 4.0)'
                a,b=st.columns(2)
                if a.button('Save inspection',type='primary'):
                    with db:
                        db.execute('INSERT OR REPLACE INTO inspections(id,potholes,cracks,coverage,grade,lat,lon,threshold,detector) VALUES(?,?,?,?,?,?,?,?,?)',(key,*counts[:2],round(cov,3),grade,lat,lon,threshold,detector))
                    st.success('Saved. Re-saving this photo updates its record.')
                b.download_button('Download PDF',report(im,rows,summary,loc,detector),'inspection.pdf','application/pdf')
with motion:
    video(models)
with history:
    df=pd.read_sql_query('SELECT saved,potholes,cracks,coverage,grade,lat,lon,threshold,detector FROM inspections ORDER BY saved DESC',db)
    a,b,c=st.columns(3)
    a.metric('Saved inspections',len(df))
    b.metric('Potholes',int(df.potholes.sum()))
    c.metric('Cracks',int(df.cracks.sum()))
    if df.empty: st.info('Save your first inspection to start a survey.')
    else:
        points=df.dropna(subset=['lat','lon'])
        if len(points): map_view(points)
        else: st.caption('Add coordinates when saving a photo to enable the heatmap.')
        st.subheader('Survey trends')
        timeline=df.assign(day=df.saved.str[:10]).groupby('day')[['potholes','cracks']].sum()
        st.bar_chart(timeline,color=['#ed8150','#087966'],height=240)
        st.caption('Detections by day · Multiple photos may show the same damage.')
        st.subheader('Inspections by visual severity')
        st.bar_chart(df.groupby('grade').size().rename('Inspections'),color='#159579',height=210)
        st.dataframe(df,hide_index=True)
        st.download_button('Export survey CSV',df.to_csv(index=False),'survey.csv')
db.commit()
st.session_state.survey_bytes=db.serialize()
db.close()
with results:
    st.subheader('How often did the models find labeled damage?')
    st.write('80 RDD2022 India photos · 50% minimum box overlap')
    st.caption('These pretrained models may have seen some photos during training. The first 24 helped select the default detector. This is a diagnostic comparison.')
    level=st.select_slider('Benchmark confidence',options=[10,15,20,25,35,50],value=25,format_func=lambda v:f'{v}%')
    subset=st.radio('Photos',['All 80','First 24','Next 56'],horizontal=True)
    if subset=='All 80':
        table=pd.read_csv('Model-comparison-80.csv')
        totals=table[table.Class=='Overall']
        st.caption('Verified YOLO11n used 3,000 official India training photos. Custom YOLO11n is the earlier 1,200-photo experiment.')
        st.subheader('Overall F1 by confidence threshold')
        st.line_chart(totals.pivot(index='Confidence',columns='Model',values='F1'),height=240)
        scores=table[table.Confidence==level/100].drop(columns='Confidence')
        st.dataframe(scores,hide_index=True)
    stats=[]
    for model,file in zip(models,['benchmark.csv','baseline.csv']):
        data=pd.read_csv('sweep_'+file)
        data=data[data.threshold==level/100]
        if subset=='First 24': data=data.iloc[:48]
        if subset=='Next 56': data=data.iloc[48:]
        for label,g in data.groupby('class'):
            tp,fp,fn=g[['TP','FP','FN']].sum()
            stats.append([model,label,tp,fp,fn,f'{tp/(tp+fp):.1%}' if tp+fp else '—',f'{tp/(tp+fn):.1%}' if tp+fn else '—'])
    if subset!='All 80': st.dataframe(pd.DataFrame(stats,columns=['Model','Damage','Matches','False alarms','Missed','Precision','Recall']),hide_index=True)
    st.info('Precision asks how many predictions matched a label. Recall asks how many labeled defects were found. All three models miss many potholes. Always inspect the original photo.')
    st.caption('Crack types D00, D10 and D20 are grouped together. D40 is counted as pothole. Other labels are excluded. Each annotation can match only once.')
    st.markdown('[RDD2022 India dataset](https://huggingface.co/datasets/ashmeera/rdd2022-yolo) · [YOLO11n](https://huggingface.co/SawantTej/road-damage-yolo) · [YOLOv8n](https://huggingface.co/SafeVixAI/pothole-detector-yolov8n)')



with lab:
    import crop_panel
    crop_panel.render()
