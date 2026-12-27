"""CPU experiment: classify annotated crops, never use test crops during fitting."""
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

def features(crop):
    patch=cv2.resize(crop,(64,64),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    dy,dx=np.gradient(patch)
    bins=np.floor((np.arctan2(dy,dx)%np.pi)*9/np.pi).astype(int)%9
    votes=np.eye(9)[bins]*np.hypot(dx,dy)[:,:,None]
    cells=votes.reshape(8,8,8,8,9).sum(axis=(1,3))
    blocks=np.lib.stride_tricks.sliding_window_view(cells,(2,2),axis=(0,1)).reshape(49,36)
    return (blocks/(np.linalg.norm(blocks,axis=1,keepdims=True)+1e-6)).ravel()

def classify(model,crop):
    return int(features(crop) @ model['weights'] + model['bias'] >= 0)

def examples():
    for file in sorted(Path('samples').glob('*.jpg')):
        image=cv2.imread(str(file),cv2.IMREAD_GRAYSCALE)
        h,w=image.shape
        for index,line in enumerate(file.with_suffix('.txt').read_text().splitlines()):
            if not line.strip(): continue
            k,x,y,bw,bh=map(float,line.split())
            if k not in (0,3,5,6): continue
            l,t,r,b=np.rint([(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]).astype(int)
            crop=image[max(t,0):min(b,h),max(l,0):min(r,w)]
            assert crop.size
            yield file.stem,index,int(k==6),crop

def fit(rows):
    x,y=[],[]
    for _,_,label,crop in rows:
        for view in (crop,cv2.flip(crop,1)):
            x.append(features(view))
            y.append(label)
    x=np.asarray(x)
    target=np.asarray(y)*2.-1.
    mean=x.mean(axis=0)
    x=x-mean
    weights=x.T @ np.linalg.solve(x@x.T+np.eye(len(x)),target-target.mean())
    return dict(weights=weights,bias=target.mean()-mean@weights)

def run():
    rows=list(examples())
    groups=sorted(set(row[0] for row in rows))
    folds=np.array_split(groups,5)
    predictions=[]
    for i,group in enumerate(folds,1):
        train=[row for row in rows if row[0] not in group]
        model=fit(train)
        for name,index,label,crop in rows:
            if name in group:
                result=classify(model,crop)
                predictions.append((i,name,index,label,result))
    df=pd.DataFrame(predictions,columns=['fold','image','box_index','truth','prediction'])
    assert len(df)==len(rows) and df.groupby('image').fold.nunique().max()==1
    df.to_csv('crop_predictions.csv',index=False)
    print(len(groups),len(rows),pd.crosstab(df.truth,df.prediction),sep='\n')
    print('Accuracy', (df.truth==df.prediction).mean())
    np.savez('crop_ridge.npz',**fit(rows))
    assert np.load('crop_ridge.npz')['weights'].shape==(1764,)

if __name__=='__main__':
    run()
