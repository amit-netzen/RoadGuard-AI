from pathlib import Path
import nbformat as nb
n=nb.v4.new_notebook()
def add(s):
    compile(s,'cell','exec')
    n.cells.append(nb.v4.new_code_cell(s))
add("""from pathlib import Path
from google.colab import drive
import subprocess,sys,zipfile,hashlib,io
drive.mount('/content/drive')
folder=Path('/content/drive/MyDrive/RoadGuardAI/gpu_20261226_065841')
best=folder/'weights/best.pt'
assert best.exists()
subprocess.check_call([sys.executable,'-m','pip','install','-q','ultralytics==8.4.260'])
archive=Path('/content/India.zip')
if not archive.exists():
    subprocess.run(['curl','-fsSL','--retry','3','https://huggingface.co/datasets/aiswarya9302/RDD_2022India/resolve/main/RDD2022_India.zip','-o',str(archive)],check=True)
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='dc78c7203aa5631c5b6a9ebcee0b0009d545a0664064692df77bbb86d54dfab3'
print('Checkpoint and dataset ready')""")
add('refs='+repr({p.stem:p.read_text() for p in sorted(Path('samples').glob('*.txt'))}))
s=Path('evaluate.py').read_text()
add(s[s.index('def iou'):s.index('def evaluate')]+'''from ultralytics import YOLO
from PIL import Image
import pandas as pd
model=YOLO(str(best))
assert model.names=={0:'crack',1:'pothole'}
records=[]
z=zipfile.ZipFile(archive)
paths={Path(p).stem:p for p in z.namelist() if p.endswith('.jpg')}
for stem,text in refs.items():
    im=Image.open(io.BytesIO(z.read(paths[stem]))).convert('RGB')
    out=model.predict(im,conf=.099,iou=.45,imgsz=640,rect=False,verbose=False)[0].boxes
    pred=[(model.names[int(k)].title(),float(c),b) for k,c,b in zip(out.cls.tolist(),out.conf.tolist(),out.xyxyn.tolist())]
    truth={'Pothole':[], 'Crack':[]}
    for line in text.splitlines():
        if not line.strip(): continue
        k,x,y,w,h=map(float,line.split())
        if k in (0,3,5,6):truth['Pothole' if k==6 else 'Crack'].append((x-w/2,y-h/2,x+w/2,y+h/2))
'''+ '\n'.join(l[4:] for l in s[s.index('        for threshold'):s.index('    df=pd.')].replace('path.stem','stem').splitlines())+'''
df=pd.DataFrame(records,columns=['threshold','image','class','TP','FP','FN'])
assert len(df)==960
df.to_csv(folder/'benchmark80.csv',index=False)
print(df.groupby(['threshold','class'])[['TP','FP','FN']].sum().to_string())
print('Finished 80 photos')''')
nb.write(n,'RoadGuard-Eval80.ipynb')
