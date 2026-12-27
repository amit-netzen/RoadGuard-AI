import io
import tempfile
from pathlib import Path
from zipfile import ZipFile
import cv2
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps
from engine import detect,load

get_model=st.cache_resource(max_entries=1)(load)

def compare(raw,im):
    view=st.radio('Photo view',['Detections','Side by side','Original','Before / after'],horizontal=True,label_visibility='collapsed')
    if view=='Detections':
        st.image(im,width='stretch')
        return
    with Image.open(io.BytesIO(raw)) as src:
        src.thumbnail((1400,1400))
        original=ImageOps.exif_transpose(src).convert('RGB')
    if view=='Before / after':
        follow=st.file_uploader('After photo · use the same viewpoint',type=['jpg','jpeg','png'],key='after')
        if not follow:return
        try:
            with Image.open(follow) as src:
                if src.width*src.height>24000000: raise ValueError('Resize to under 24 megapixels.')
                src.thumbnail((1400,1400))
                after=ImageOps.exif_transpose(src).convert('RGB')
        except (ValueError,OSError) as ex:
            st.error(str(ex))
            return
        a,b=st.columns(2)
        a.image(original,caption='Before',width='stretch')
        b.image(after,caption='After',width='stretch')
        st.caption('Visual comparison only. Detection results, saved records and reports refer to the before photo.')
        return
    if view=='Original':
        st.image(original,width='stretch')
        return
    a,b=st.columns(2)
    a.image(original,caption='Original',width='stretch')
    b.image(im,caption='AI detections',width='stretch')

def analyze(path,model,threshold,step,progress):
    cap=cv2.VideoCapture(str(path))
    results=[]
    frames=[]
    try:
        fps=cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not 0<fps<=240:
            raise ValueError('Choose a readable video with a valid frame rate.')
        # Decode forward, retaining only compressed previews for the first 60 samples.
        for i in range(60):
            if i:
                for _ in range(max(1,round(i*step*fps)-round((i-1)*step*fps))-1):
                    if not cap.grab(): break
            ok,frame=cap.read()
            if not ok: break
            raw=cv2.imencode('.jpg',frame)[1].tobytes()
            im,rows,cov,grade=detect(model,raw,threshold)
            im.thumbnail((900,600))
            buf=io.BytesIO()
            im.save(buf,'JPEG',quality=83)
            frames.append(buf.getvalue())
            results.append(dict(seconds=round(max(0,cap.get(cv2.CAP_PROP_POS_FRAMES)-1)/fps,2),
                potholes=sum(n=='Pothole' for n,_ in rows),cracks=sum(n.endswith(('crack','Crack')) for n,_ in rows),
                coverage_pct=round(cov,2),grade=grade))
            progress(i+1)
    finally:
        cap.release()
    if not results: raise ValueError('No frames decoded. Try an MP4 encoded with H.264.')
    return pd.DataFrame(results),frames

def video(models):
    st.subheader('Review a road video')
    st.caption('Up to 60 samples per clip. A defect can appear in several frames. Counts are per frame.')
    clip=st.file_uploader('MP4, MOV or AVI · up to 80 MB',type=['mp4','mov','avi'],key='clip',max_upload_size=80)
    a,b,c=st.columns(3)
    detector=a.selectbox('Video detector',list(models))
    step=b.selectbox('Seconds between frames',[1,2,5])
    conf=c.slider('Video confidence',.1,.9,.25,.05)
    if clip is None:
        st.session_state.pop('analysis',None)
        return
    key=(clip.file_id,detector,step,conf)
    if st.button('Analyze video',type='primary'):
        status=st.empty()
        try:
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/('road'+Path(clip.name).suffix.lower())
                path.write_bytes(clip.getbuffer())
                table,frames=analyze(path,get_model(models[detector]),conf,step,
                    lambda i:status.info(f'Processed {i} sampled frames…'))
            st.session_state.analysis=(key,table,frames)
        except (ValueError,OSError,cv2.error) as exc:
            st.error(str(exc))
        finally: status.empty()
    stored=st.session_state.get('analysis')
    if not stored or stored[0]!=key:return
    _,table,frames=stored
    if len(table)==60:st.info('Sample limit reached. Later footage was not analyzed.')
    a,b=st.columns([3,2])
    with a:
        selected=st.selectbox('Review timestamp',list(table.index),format_func=lambda i:f"{table.seconds[i]:.2f} s · {table.potholes[i]} potholes · {table.cracks[i]} cracks")
        st.image(frames[selected],width='stretch')
    with b:
        st.metric('Frames with detections',f'{(table.potholes+table.cracks>0).sum()} / {len(table)}')
        st.line_chart(table,x='seconds',y=['potholes','cracks'],height=220)
    table=table.assign(model=detector,confidence=conf)
    bundle=io.BytesIO()
    with ZipFile(bundle,'w') as archive:
        archive.writestr('frames.csv',table.to_csv(index=False))
        for i,frame in enumerate(frames):
            archive.writestr(f'{i+1:02}_{table.seconds[i]:.2f}s.jpg',frame)
    st.download_button('Download annotated frames and CSV',bundle.getvalue(),'road-video.zip','application/zip')

def map_view(points):
    import pydeck as pdk
    points=points.copy()
    points['detections']=points.potholes+points.cracks
    mode=st.radio('Location layer',['Inspections','Damage heatmap'],horizontal=True)
    heat=mode=='Damage heatmap'
    if heat:
        points=points[points.detections>0]
        st.caption('Warmer areas indicate more reported detections. Repeated surveys can increase intensity.')
        if points.empty:
            st.info('No mapped inspections contain damage detections.')
            return
    layer=(pdk.Layer('HeatmapLayer',points,get_position=['lon','lat'],get_weight='detections',radius_pixels=45)
           if heat else pdk.Layer('ScatterplotLayer',points,get_position=['lon','lat'],get_fill_color=[0,150,125,210],radius_min_pixels=8,pickable=True))
    view=pdk.data_utils.compute_view(points[['lon','lat']].values.tolist()) if len(points[['lon','lat']].drop_duplicates())>1 else pdk.ViewState(latitude=float(points.lat.iloc[0]),longitude=float(points.lon.iloc[0]),zoom=13)
    st.pydeck_chart(pdk.Deck(layers=[layer],initial_view_state=view,map_style='light',tooltip={'text':'{saved} · {detections} detections'}),height=320)
