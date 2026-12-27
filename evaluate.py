"""Run the same detector as the application against the bundled India sample."""
from pathlib import Path
import pandas as pd
from engine import detect, load

def iou(a,b):
    x,y,r,t=a
    u,v,s,h=b
    area=max(0,min(r,s)-max(x,u))*max(0,min(t,h)-max(y,v))
    return area/((r-x)*(t-y)+(s-u)*(h-v)-area)

def evaluate(pathname,filename):
    model=load(pathname)
    records=[]
    for path in sorted(Path('samples').glob('*.jpg')):
        truth={'Pothole':[], 'Crack':[]}
        for line in path.with_suffix('.txt').read_text().splitlines():
            if not line.strip(): continue
            k,x,y,w,h=map(float,line.split())
            if k not in (0,3,5,6): continue
            truth['Pothole' if k==6 else 'Crack'].append((x-w/2,y-h/2,x+w/2,y+h/2))
        pred=[]
        detect(model,path.read_bytes(),.099,pred)
        for threshold in (.1,.15,.2,.25,.35,.5):
            for label,original in truth.items():
                boxes=original.copy()
                tp=fp=0
                for name,score,box in sorted(pred,key=lambda row:-row[1]):
                    if name!=label or score<=threshold: continue
                    best=max(boxes,key=lambda gt:iou(gt,box),default=None)
                    if best and iou(best,box)>=.5:
                        tp+=1
                        boxes.remove(best)
                    else: fp+=1
                records.append([threshold,path.stem,label,tp,fp,len(boxes)])
    df=pd.DataFrame(records,columns=['threshold','image','class','TP','FP','FN'])
    df.to_csv('sweep_'+filename,index=False)
    df=df[df.threshold==.35].drop(columns='threshold')
    df.to_csv(filename,index=False)
    stats=df.groupby('class')[['TP','FP','FN']].sum()
    stats['precision']=stats.TP/(stats.TP+stats.FP)
    stats['recall']=stats.TP/(stats.TP+stats.FN)
    print(stats)
    print(df[df.TP>0])
if __name__=='__main__':
    evaluate('road.onnx','benchmark.csv')
    evaluate('pothole.onnx','baseline.csv')
