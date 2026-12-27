import streamlit as st
import pandas as pd

def render():
    with st.expander('CPU training experiment · Crack or pothole?',expanded=True):
        from train_crops import examples,classify
        import numpy as np
        from PIL import Image,ImageOps
        import io
        st.subheader('Classification of marked defects')
        st.write('The classifier gets a cropped defect. YOLO has the harder job of locating defects in a complete photograph.')
        cv=pd.read_csv('crop_predictions.csv')
        correct=cv.truth==cv.prediction
        a,b,c=st.columns(3)
        a.metric('Correct',f'{correct.sum()} / {len(cv)}')
        b.metric('Accuracy',f'{correct.mean():.1%}')
        c.metric('Majority baseline',f'{cv.truth.value_counts(normalize=True).max():.1%}')
        st.caption('Five folds grouped by source image. Only training crops were mirrored. The 65 crops come from 28 photos. This small study does not measure whole-image detection.')
        st.dataframe(pd.crosstab(cv.truth,cv.prediction).rename(index={0:'Actual crack',1:'Actual pothole'},columns={0:'Predicted crack',1:'Predicted pothole'}))
        @st.cache_data
        def crop_lookup():
            return {(name,i):crop for name,i,_,crop in examples()}
        review=st.selectbox('Review predictions',['Mistakes','Correct predictions'])
        subset=cv[correct if review=='Correct predictions' else ~correct]
        idx=st.selectbox('Held-out example',subset.index.tolist(),format_func=lambda k:f"{cv.loc[k,'image']} · box {cv.loc[k,'box_index']+1}")
        row=cv.loc[idx]
        labels=['Crack','Pothole']
        l,r=st.columns([1,2])
        l.image(crop_lookup()[row.image,row.box_index],width=210)
        r.write(f'Annotation **{labels[row.truth]}** · Prediction **{labels[row.prediction]}**')
        r.caption(f'Test fold {row.fold}. This photograph was excluded when fitting that fold.')
        custom=st.file_uploader('Try a tightly cropped defect',type=['jpg','jpeg','png'],key='crop_upload')
        if custom:
            try:
                patch=Image.open(io.BytesIO(custom.getvalue()))
                if patch.width*patch.height>24000000: raise ValueError('Resize to under 24 megapixels.')
                patch=ImageOps.exif_transpose(patch).convert('L')
                with np.load('crop_ridge.npz') as model:
                    predicted=classify(model,np.asarray(patch))
                st.write(f'Prediction **{labels[predicted]}**')
                st.caption('The final classifier uses all 65 crops and always selects one of two labels, even for irrelevant photos.')
            except (ValueError,OSError) as e:
                st.error(str(e))
