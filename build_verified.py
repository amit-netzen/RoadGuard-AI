from prepare_verified import *
import nbformat as nb
excluded={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('samples').glob('India_*.jpg')}
assert len(excluded)==80,len(excluded)
labels=prepare(Path('training_data/official.part'),excluded)
print('sample absent',len(set(excluded)-labels.keys()))
for split in ['train','val','samples']:
    folder=Path('training_data/large',split,'labels') if split!='samples' else Path('samples')
    files=[folder/(Path(p).stem+'.txt') for p in Path('training_data/large',split+'.txt').read_text().splitlines()] if split!='samples' else [folder/(k+'.txt') for k in excluded]
    pairs=[(sum(s.split()[0]==('6' if split=='samples' else '1') for s in p.read_text().splitlines() if s.strip()),sum(s.startswith('1 ') for s in labels[p.stem])) for p in files]
    print(split,len(files),sum(a for a,b in pairs),sum(b for a,b in pairs),sum(a!=b for a,b in pairs))
n=nb.read('RoadGuard-GPU.ipynb',4)
c=n.cells
c[0].source="""# RoadGuard AI | Official India annotations
Use a free T4 GPU and Run all. Allow Drive access for checkpoints. This run uses 3,000 training and 500 validation photos from [RDD2022](https://doi.org/10.6084/m9.figshare.21431547). D00, D10 and D20 are cracks. D40 is pothole. Other categories are ignored. The 80 benchmark IDs and exact image hashes are excluded. Nearby frames may still be related."""
c[2].source=c[2].source.replace('/content/roadguard','/content/verified')
c[3].source='\n'.join(l for l in c[3].source.splitlines() if 'aiswarya' not in l)+"""
archive=root/'official.part'
if not archive.exists() or archive.stat().st_size!=526709192:
    subprocess.run(['curl','-fsSL','--retry','3','--range','609341032-1136050223','--max-filesize','526710000','https://ndownloader.figshare.com/files/38030910','-o',str(archive)],check=True)"""
c[4].source=Path('prepare_verified.py').read_text()+'\nexcluded='+repr(excluded)
c[5].source="""labels=prepare(archive,excluded,root)
config=root/'roads.yaml'
config.write_text(chr(10).join([f'path: {root}','train: train/images','val: val/images','names: [crack, pothole]']))"""
c[7].source=c[7].source.replace('gpu_%','verified_%')
for cell in c:
    if cell.cell_type=='code': compile(cell.source,'cell','exec')
nb.validate(n)
nb.write(n,'RoadGuard-Verified.ipynb')
