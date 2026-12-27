from pathlib import Path
import hashlib, zipfile, random, xml.etree.ElementTree as ET
from collections import Counter

def prepare(archive, excluded, root=None):
    with archive.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='d6225aff9076c242a776857acf0781e753ecbab75f975136ceca763b0cd59df4'
    seen=set(excluded.values())
    labels={}
    photos={}
    with zipfile.ZipFile(archive) as z:
        images={Path(n).stem:n for n in z.namelist() if '/train/' in n and n.endswith('.jpg')}
        for n in z.namelist():
            if not n.endswith('.xml'): continue
            k=Path(n).stem
            xml=ET.fromstring(z.read(n))
            w,h=[int(xml.findtext('size/'+s)) for s in ('width','height')]
            boxes=[]
            for obj in xml.findall('object'):
                code=obj.findtext('name')
                if code not in ('D00','D10','D20','D40'): continue
                a,b,c,d=[max(0,min(1,float(obj.findtext('bndbox/'+s))/lim)) for s,lim in zip(('xmin','ymin','xmax','ymax'),(w,h,w,h))]
                if c>a and d>b:
                    boxes.append(f'{int(code=="D40")} {(a+c)/2:.6f} {(b+d)/2:.6f} {c-a:.6f} {d-b:.6f}')
            labels[k]=boxes
            if k in excluded or k not in images: continue
            digest=hashlib.sha256(z.read(images[k])).hexdigest()
            if digest in seen: continue
            seen.add(digest)
            photos[k]=images[k]
        keys=sorted(photos)
        random.Random(42).shuffle(keys)
        assert len(keys)>=3500
        for split,subset in [('train',keys[:3000]),('val',keys[3000:3500])]:
            counts=Counter(line[0] for k in subset for line in labels[k])
            print(split,len(subset),'cracks',counts['0'],'potholes',counts['1'])
            assert min(counts['0'],counts['1'])>0
            if root:
                for folder in ('images','labels'):
                    (root/split/folder).mkdir(parents=True,exist_ok=True)
                for k in subset:
                    (root/split/'images'/(k+'.jpg')).write_bytes(z.read(photos[k]))
                    (root/split/'labels'/(k+'.txt')).write_text(chr(10).join(labels[k]))
        return labels
