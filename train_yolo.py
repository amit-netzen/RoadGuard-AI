from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.update(YOLO_CONFIG_DIR=str(ROOT/'.yolo'),OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',YOLO_AUTOINSTALL='false')
from collections import Counter
from hashlib import sha256
from PIL import Image

def prepare():
    data=ROOT/'training_data'
    seen={sha256(p.read_bytes()).digest() for p in Path('samples').glob('*.jpg')}
    ids={p.stem for p in Path('samples').glob('*.jpg')}
    for split in ('train','val'):
        boxes=Counter()
        paths=[]
        for label in sorted((data/split/'labels').glob('*.txt')):
            photo=label.parent.parent/'images'/(label.stem+'.jpg')
            digest=sha256(photo.read_bytes()).digest()
            if digest in seen or photo.stem in ids: continue
            with Image.open(photo) as im: im.verify()
            ids.add(photo.stem)
            seen.add(digest)
            for line in label.read_text().splitlines():
                k,x,y,w,h=map(float,line.split())
                assert k in range(2) and 0<=x<=1 and 0<=y<=1 and 0<w<=1 and 0<h<=1
                boxes[int(k)]+=1
            paths.append(str(photo))
        print(split,len(paths),'photos',dict(boxes),flush=True)
        assert paths and len(boxes)==2
        (data/(split+'.txt')).write_text('\n'.join(paths))
    config=data/'roads.yaml'
    config.write_text(f'path: {data.as_posix()}\ntrain: train.txt\nval: val.txt\nnames: [crack, pothole]\n')
    return config

if __name__=='__main__':
    config=prepare()
    import torch
    torch.set_num_threads(2)
    from ultralytics import YOLO
    model=YOLO('yolo11n.pt')
    model.train(data=str(config),device='cpu',epochs=10,imgsz=416,batch=2,
                workers=0,cache=False,amp=False,freeze=10,optimizer='AdamW',
                lr0=.001,seed=42,plots=False,mosaic=0,close_mosaic=0,
                project=str(ROOT/'runs'),name='india_cpu',save=True)

