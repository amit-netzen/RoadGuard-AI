import io
import numpy as np
import cv2
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageOps
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader

names = ['Pothole','Crack','Manhole']
colors = ['#ff563c','#ffd447','#4ecae3']

def load(path='road.onnx'):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    return ort.InferenceSession(path, opts, providers=['CPUExecutionProvider'])

def detect(model, raw, threshold, details=None):
    im = Image.open(io.BytesIO(raw))
    if im.width*im.height > 24000000:
        raise ValueError('Please resize to under 24 megapixels.')
    im.thumbnail((1400,1400))
    im = ImageOps.exif_transpose(im).convert('RGB')
    w,h = im.size
    size = model.get_inputs()[0].shape[2] if hasattr(model,'get_inputs') else 640
    s = size/max(w,h)
    a,b = max(1,round(w*s)),max(1,round(h*s))
    x,y = (size-a)//2,(size-b)//2
    pad = Image.new('RGB',(size,size),(114,)*3)
    pad.paste(im.resize((a,b)),(x,y))
    tensor = np.asarray(pad,dtype=np.float32).transpose(2,0,1)[None]/255
    output = model.run(None,{model.get_inputs()[0].name if hasattr(model,'get_inputs') else 'images':tensor})[0][0]
    if size==416 or (size==640 and output.shape==(6,8400)):
        # Both custom exports emit cx,cy,w,h,crack,pothole without NMS.
        pred=np.zeros((output.shape[1],7),dtype=np.float32)
        pred[:,:6]=output[[0,1,2,3,5,4]].T
    elif size==800:
        output=output[output[:,4]>threshold]
        pred=np.zeros((len(output),7),dtype=np.float32)
        pred[:,:2]=(output[:,:2]+output[:,2:4])/2
        pred[:,2:4]=output[:,2:4]-output[:,:2]
        pred[:,4]=np.where(output[:,5]==3,output[:,4],0)
        pred[:,5]=np.where(output[:,5]!=3,output[:,4],0)
    else:
        pred=output.T
    draw = ImageDraw.Draw(im)
    mask = np.zeros((h,w),np.uint8)
    rows = []
    for i,label in enumerate(names):
        p = pred[(pred[:,4+i]>threshold)&(pred[:,4:].argmax(1)==i)]
        boxes = p[:,:4].copy()
        boxes[:,:2] -= boxes[:,2:]/2
        for j in np.asarray(cv2.dnn.NMSBoxes(boxes.tolist(),p[:,4+i].tolist(),threshold,0.45)).flatten():
            l,t,bw,bh = boxes[int(j)]
            L,T,R,B = np.clip(np.rint([(l-x)/s,(t-y)/s,(l+bw-x)/s,(t+bh-y)/s]),0,[w,h,w,h]).astype(int)
            if R<=L or B<=T: continue
            if i!=2: mask[T:B,L:R]=1
            score = float(p[int(j),4+i])
            display=label
            if size==800 and i==1:
                source=output[output[:,5]!=3][int(j)]
                display=['Longitudinal crack','Transverse crack','Alligator crack'][int(source[5])]
            rows.append((display,score))
            if details is not None:
                details.append((label,score,(L/w,T/h,R/w,B/h)))
            draw.rectangle((L,T,R-1,B-1),outline=colors[i],width=3)
            draw.text((L,max(0,T-21)),f'{display} {score:.0%}',fill=colors[i],stroke_width=2,stroke_fill='black',font_size=16)
    coverage = float(mask.mean()*100)
    grade = 'High' if coverage>=15 else 'Medium' if coverage>=5 else 'Low' if coverage else 'None detected'
    return im, rows, coverage, grade

def report(im,rows,summary,location,detector='SawantTej YOLO11n'):
    buf = io.BytesIO()
    c = Canvas(buf,pagesize=(595,842))
    c.setFont('Helvetica-Bold',22)
    c.drawString(40,785,'RoadGuard AI  /  Inspection')
    c.setFont('Helvetica',11)
    for i,line in enumerate([summary,location,'Visual coverage only. Depth and repair urgency require field inspection.',f'Detector: {detector} | Manholes excluded from damage.']):
        c.drawString(40,750-i*18,line)
    c.drawImage(ImageReader(im),40,242,515,425,preserveAspectRatio=True)
    for j,(label,score) in enumerate(rows):
        if j==10 or (j>10 and (j-10)%42==0): c.showPage()
        c.drawString(40, (215-j*17) if j<10 else 790-(j-10)%42*17,f'{j+1}. {label}   {score:.1%}')
    c.save()
    return buf.getvalue()

