from train_yolo import ROOT
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from PIL import Image
import random, io, re, sys
data=ROOT/'training_data'/'large'
run=ROOT/'runs'/'india_50'

def prepare():
    rng=random.Random(42)
    exclude=list(Path('samples').glob('*.jpg'))+list(Path('training_data/val/images').glob('*.jpg'))
    ids={p.stem for p in exclude}
    hashes={sha256(p.read_bytes()).digest() for p in exclude}
    with ZipFile('training_data/India.zip') as z:
        for split in ('train','val'):
            counts=Counter()
            quota={'crack':500,'pothole':500,'background':200} if split=='train' else {'any':200}
            folder=data/split
            for k in ('images','labels'): (folder/k).mkdir(parents=True,exist_ok=True)
            files=[f for f in z.namelist() if re.fullmatch(split+r'/images/India_\d+\.jpg',f)]
            rng.shuffle(files)
            manifest=[]
            for f in files:
                if not sum(quota.values()): break
                stem=Path(f).stem
                if stem in ids: continue
                lines=[]
                for line in z.read(f'{split}/labels/{stem}.txt').decode().splitlines():
                    if not line.strip():continue
                    k,x,y,w,h=map(float,line.split())
                    assert k in range(4) and 0<=x<=1 and 0<=y<=1 and 0<w<=1 and 0<h<=1
                    lines.append(f'{int(k==3)} {x} {y} {w} {h}')
                group='any' if split=='val' else 'pothole' if any(l.startswith('1 ') for l in lines) else 'crack' if lines else 'background'
                if not quota[group]: continue
                raw=z.read(f)
                digest=sha256(raw).digest()
                if digest in hashes:continue
                with Image.open(io.BytesIO(raw)) as im: im.verify()
                ids.add(stem)
                hashes.add(digest)
                quota[group]-=1
                counts.update(l[0] for l in lines)
                if not lines: counts['background']+=1
                path=folder/'images'/Path(f).name
                path.write_bytes(raw)
                (folder/'labels'/(stem+'.txt')).write_text('\n'.join(lines))
                manifest.append(str(path))
            assert not sum(quota.values()),quota
            (data/(split+'.txt')).write_text('\n'.join(manifest))
            print(split,len(manifest),counts,flush=True)
    (data/'roads.yaml').write_text(f'path: {data.as_posix()}\ntrain: train.txt\nval: val.txt\nnames: [crack, pothole]\n')

if __name__=='__main__':
    if 'prepare' in sys.argv: prepare()
    else:
        import torch
        torch.set_num_threads(2)
        from ultralytics import YOLO
        if 'resume' in sys.argv:
            YOLO(str(run/'weights/last.pt')).train(resume=True,device='cpu')
        else:
            YOLO('yolo11n.pt').train(data=str(data/'roads.yaml'),device='cpu',epochs=50,
                imgsz=640,batch=2,workers=0,cache=False,amp=False,optimizer='AdamW',
                lr0=.001,seed=42,plots=False,mosaic=.4,close_mosaic=5,fliplr=.5,
                degrees=4,scale=.25,project=str(run.parent),name=run.name,save=True)
