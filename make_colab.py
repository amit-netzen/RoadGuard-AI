from pathlib import Path
import nbformat as nb, json, re
n=nb.v4.new_notebook(metadata={'accelerator':'GPU','kernelspec':{'name':'python3','display_name':'Python 3'}})
def md(s): n.cells.append(nb.v4.new_markdown_cell(s))
def code(s):
    compile(s,'colab','exec')
    n.cells.append(nb.v4.new_code_cell(s))
md("""# RoadGuard AI · YOLO11n on a Colab GPU
Select **Runtime → Change runtime type → GPU**, then **Runtime → Run all**. Approve the Google Drive mount to save checkpoints. This independent run starts from COCO weights and uses the same 1,200 training and 200 validation images as the laptop. It does not upload your laptop files or resume its optimizer.

The two classes are crack and pothole. Source [RDD2022, Arya et al.](https://doi.org/10.6084/m9.figshare.21431547) via the [India archive](https://huggingface.co/datasets/aiswarya9302/RDD_2022India). Class IDs 0–2 become crack and 3 becomes pothole. [YOLO11n](https://huggingface.co/Ultralytics/YOLO11) uses the Ultralytics AGPL-3.0 license.""")
code("""import torch, sys, subprocess
if not torch.cuda.is_available():
    raise RuntimeError('No CUDA GPU attached. Select a GPU runtime and reconnect before running again.')
print('GPU:',torch.cuda.get_device_name(0))
subprocess.check_call([sys.executable,'-m','pip','install','-q','ultralytics>=8.3.40,<9','matplotlib','polars','scipy','seaborn'])""")
code("""from google.colab import drive
from pathlib import Path
drive.mount('/content/drive')
project=Path('/content/drive/MyDrive/RoadGuardAI')
project.mkdir(parents=True,exist_ok=True)
root=Path('/content/roadguard')
root.mkdir(exist_ok=True)
print('Saving checkpoints and plots under',project)""")
code("""import subprocess, hashlib
def download(url,path,expected):
    def verified():
        with path.open('rb') as f:
            return hashlib.file_digest(f,'sha256').hexdigest()==expected
    if not path.exists() or not verified():
        subprocess.run(['curl','-fLsS','--retry','3',url,'-o',str(path)],check=True)
    assert verified(),f'File changed upstream: {path}. Check the source before continuing.'
download('https://huggingface.co/datasets/aiswarya9302/RDD_2022India/resolve/main/RDD2022_India.zip',root/'India.zip','dc78c7203aa5631c5b6a9ebcee0b0009d545a0664064692df77bbb86d54dfab3')
download('https://huggingface.co/Ultralytics/YOLO11/resolve/main/yolo11n.pt',root/'yolo11n.pt','0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1')""")
ids={s:[int(re.search(r'India_(\d+)',p)[1]) for p in Path('training_data/large',s+'.txt').read_text().splitlines()] for s in ['train','val']}
code('ids='+repr(ids))
code("""from zipfile import ZipFile
from collections import Counter
assert len(set(ids['train']))==1200 and len(set(ids['val']))==200
assert not set(ids['train']).intersection(ids['val'])
with ZipFile(root/'India.zip') as archive:
    for split, numbers in ids.items():
        counts=Counter()
        paths=[]
        for kind in ('labels','images'):
            (root/split/kind).mkdir(parents=True,exist_ok=True)
        for number in numbers:
            name=f'India_{number:06d}'
            image=f'{split}/images/{name}.jpg'
            label=f'{split}/labels/{name}.txt'
            rows=[]
            for line in archive.read(label).decode().splitlines():
                if not line.strip(): continue
                k,x,y,w,h=map(float,line.split())
                assert k in range(4) and 0<=x<=1 and 0<=y<=1 and 0<w<=1 and 0<h<=1
                c=int(k==3)
                counts[c]+=1
                rows.append(f'{c} {x} {y} {w} {h}')
            (root/image).write_bytes(archive.read(image))
            (root/label).write_text(chr(10).join(rows))
            paths.append(str(root/image))
        assert dict(counts)=={'train':{0:1017,1:653},'val':{0:86,1:42}}[split]
        (root/f'{split}.txt').write_text(chr(10).join(paths))
        print(split,len(paths),dict(counts))
config=root/'roads.yaml'
config.write_text(chr(10).join([f'path: {root}','train: train.txt','val: val.txt','names: [crack, pothole]']))""")
md("""## Train for 50 epochs
The GPU batch size is 8. Reduce to 4 if memory runs out. Each fresh run gets a separate directory. To resume after disconnection, rerun the setup cells and set RESUME to the full path of your own unfinished weights/last.pt file.""")
code("""from ultralytics import YOLO
from datetime import datetime, timezone
RESUME = ''
if RESUME:
    model=YOLO(RESUME)
    model.train(resume=True,device=0)
else:
    model=YOLO(str(root/'yolo11n.pt'))
    model.train(data=str(config),device=0,epochs=50,imgsz=640,batch=8,workers=2,
        cache=False,amp=True,optimizer='AdamW',lr0=.001,seed=42,plots=True,
        mosaic=.4,close_mosaic=5,fliplr=.5,degrees=4,scale=.25,
        project=str(project),name=datetime.now(timezone.utc).strftime('gpu_%Y%m%d_%H%M%S'),save=True)
run=Path(model.trainer.save_dir)
print('Results:',run)""")
md('## Review validation metrics and plots\nValidation scores are used for model selection. They are not an independent test result. Keep the app detector unchanged until a separate evaluation.')
code("""from IPython.display import Image, display
best=run/'weights/best.pt'
assert best.exists()
metrics=YOLO(str(best)).val(data=str(config),device=0,batch=8,imgsz=640,plots=True,project=str(run),name='review')
print('Best model:',best)
print('mAP50:',metrics.box.map50,'mAP50-95:',metrics.box.map)
for p in [run/'results.png',Path(metrics.save_dir)/'confusion_matrix.png']:
    if p.exists(): display(Image(filename=str(p),width=900))""")
nb.validate(n)
nb.write(n,'RoadGuard-GPU.ipynb')
print('Notebook valid',len(n.cells))
