from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pathlib import Path
import csv,os
rows=list(csv.DictReader(open('Model-comparison-80.csv')))
os.chdir('Submission')
url='https://amitmehta-ai26-roadguard-ai.static.hf.space/index.html'
c=Canvas('RoadGuard-Report.pdf',pagesize=(595,842))
c.setTitle('RoadGuard AI - Road damage detection')
ink='#113932';green='#00735c'
def t(x,y,v,n=11,b=False,col=ink):
 f='Helvetica-Bold' if b else 'Helvetica'
 assert x+c.stringWidth(v,f,n)<581,v
 c.setFont(f,n);c.setFillColor(HexColor(col));c.drawString(x,y,v)
def page(i,title):
 global y
 if i>1:c.showPage()
 t(46,793,'ROADGUARD AI     /     CSE  (AI & ML)                                     SEMESTER  7',10,True,green)
 t(46,735,title,25,True);t(46,32,'Amit Mehta     /     Mini project report',9);t(525,32,'%02d'%i,10,True)
 y=696
def para(v):
 global y
 for l in simpleSplit(v,'Helvetica',11.5,501):
  t(46,y,l,11.5);y-=15
 y-=11
 assert y>42,y
def h(v):
 global y
 y-=9;t(46,y,v,15,True,green);y-=25
def table(data):
 global y
 for i,row in enumerate(data):
  if not i%2:c.setFillColor(HexColor('#e5f3ee'));c.rect(45,y-7,505,20,fill=1,stroke=0)
  for x,v in zip([51,201,245,285,323,410,492],row):t(x,y,str(v),10,i==0)
  y-=21
 y-=9
page(1,'RoadGuard AI')
t(46,696,'Intelligent road damage detection in Indian road photos',17,True,green)
t(46,654,'Amit Mehta',16,True)
for j,k in enumerate(['Roll number','College','Project guide']):
 t(46,608-34*j,k,11,True)
 c.acroForm.textfield(name=k,tooltip=k,x=142,y=601-34*j,width=404,height=23,borderWidth=0,fillColor=HexColor('#edf5f2'),fontSize=11)
y=491
h('Abstract')
para('RoadGuard AI helps a reviewer locate visible cracks and potholes in a photograph. I fine-tuned YOLO11n on 3,000 Indian road images and exported the model to ONNX so that a browser can run it on the device. A separate desktop application supports video review and survey records.')
para('On 80 comparison photos, the custom detector matched 20 of 65 annotated defects at 25% confidence. It identified seven potholes, compared with five for the desktop default. The default produced fewer false detections overall. The results support using the model as an aid to visual review. A person must still check the road.')
c.drawImage('Demo-QR.png',42,82,152,152)
t(213,183,'Live demonstration',16,True,green);t(213,155,'Scan the code or click here to open RoadGuard AI.',11)
t(213,130,'Choose Detect damage to inspect the sample.',11)
c.linkURL(url,(42,75,549,224))
page(2,'Data preparation and training')
h('Research question')
para('Can a lightweight detector identify potholes and cracks in ordinary road photographs on a laptop with integrated graphics? The project compares how many defects each detector finds and how many incorrect boxes a reviewer must check.')
h('Why the annotations changed')
para('I compared an early converted dataset with the original RDD2022 India release by Arya et al. The image checksums matched for all 1,200 training photos, but the pothole counts differed on 669. The first detector failed to match a pothole on the 80 comparison photos at 25% confidence.')
para('For the second run, I parsed the original XML boxes, clipped them to image boundaries and converted them to normalized center coordinates, width and height. D00, D10 and D20 represent longitudinal, transverse and alligator cracks. I grouped them as crack and used D40 for pothole. I ignored other categories.')
h('Splitting the images')
para('I excluded the 80 comparison photos by filename and SHA-256 hash, removed exact duplicate images and shuffled the remaining IDs with seed 42. Adjacent road frames can still be similar. Images without a target box provided background examples.')
table([['Split','Photos','', '','Cracks','Potholes','Empty'],['Training','3,000','','','1,414','1,152','1,772'],['Validation','500','','','239','209','286']])
h('Training configuration')
para('I fine-tuned pretrained YOLO11n weights on a Google Colab Tesla T4 for 50 epochs in about 49.5 minutes. The run used 640 x 640 inputs, batches of eight and AdamW with an initial learning rate of 0.001. Augmentation included horizontal flips and mosaic images. Mosaic stopped for the final five epochs.')
para('The best checkpoint achieved 37.1% mean average precision at 0.50 overlap on validation. Averaging across overlap thresholds from 0.50 to 0.95 gave 15.3%. These figures describe the 500 validation photos used for model selection.')
page(3,'System design and demonstration')
h('How a photograph becomes a prediction')
para('The browser scales the input while preserving its proportions, adds gray padding and divides RGB values by 255. ONNX Runtime Web passes the three color channels into YOLO11n. Each of 8,400 candidate boxes has a center, width, height and two class scores.')
para('The app selects the higher class score for each box and filters predictions by confidence. Within each class, non-maximum suppression removes overlapping duplicates at 0.45 intersection over union. The app maps the boxes back to the display image and counts covered pixels once, even where boxes overlap.')
c.drawImage('Prediction.jpg',46,298,260,260)
t(325,534,'Sample 043',15,True,green)
for j,l in enumerate(simpleSplit('The desktop custom model marked three potholes in orange and one crack in yellow at 25% confidence. The web demo marked four potholes and one crack on the same photo. The two versions use different image resizing implementations. Further checks would be needed to isolate the cause.','Helvetica',11,218)):t(325,505-16*j,l,11)
t(46,279,'Arya et al., RDD2022 India, via ashmeera. RoadGuard annotations. CC BY-SA 4.0.',9)
y=250
h('Two ways to use the project')
para('The public Hugging Face Static Space downloads the custom model and runs it locally in the browser. Select a JPG, PNG or WebP file, choose Detect damage and adjust the threshold. The app can download the marked photo or print a report. It keeps the chosen photo on the device.')
para('The Python desktop app uses Streamlit, OpenCV and ONNX Runtime on CPU. It also samples video frames and stores local inspection summaries in SQLite. The same defect may appear in several frames. A bounding box measures image area and cannot establish depth or repair priority.')
page(4,'Evaluation on 80 photographs')
h('Matching protocol')
para('The comparison set contains 32 crack and 33 pothole annotations. Each prediction can match one unused box of the same class if their intersection divided by their union is at least 0.50. The table uses 25% confidence. TP counts matches, FP counts unmatched predictions and FN counts missed annotations.')
def row(name,r):
 return [name,r['TP'],r['FP'],r['FN']]+[f'{100*float(r[k]):.1f}%' for k in ('Precision','Recall','F1')]
overall=[r for r in rows if r['Class']=='Overall']
table([['Detector','TP','FP','FN','Precision','Recall','F1']]+[row(r['Model'],r) for r in overall if r['Confidence']=='0.25'])
para('Verified YOLO11n is the second student run. It matched 13 cracks and seven potholes. Of 33 predictions, 20 were correct (60.6% precision). It recovered 20 of 65 defects (30.8% recall). F1 is the harmonic mean of these two rates.')
h('How the confidence setting changes the workload')
table([['Verified threshold','TP','FP','FN','Precision','Recall','F1']]+[row(f"{float(r['Confidence']):.0%}",r) for r in overall if r['Model'].startswith('Verified')])
para('At 10% confidence the detector found ten more defects than at 25%, but the reviewer had to reject 39 additional false detections. Both settings gave the same rounded F1. The demo starts at 25% to reduce the number of boxes to review.')
h('Model choice')
para('The Sawant model produced eight fewer false detections than the second student run and achieved the highest overall F1 at 25%. It remains the desktop default. The website demonstrates the student model. The benchmark used the Colab checkpoint for the student model, so exact browser results may vary.')
page(5,'Limitations and future work')
h('What the comparison establishes')
para('The second training run improved F1 from 29.2% to 40.8% on the comparison set. Both annotation source and training set size changed, so the improvement cannot be attributed to either change alone. A controlled follow-up would train on identical photos with each set of labels while holding all other settings fixed.')
para('The first 24 comparison images influenced the desktop default choice. The external models may also have seen related images during training. These results describe this sample and should not be treated as an independent estimate for a new city.')
h('Next experiment')
para('Collect consented photos from roads outside the original routes. Split by road segment before training so adjacent frames cannot cross partitions. Have two reviewers label a subset independently and resolve disagreements. Fix the confidence threshold on validation before evaluating the new test set once.')
para('Report precision and recall separately for cracks and potholes. Examine missed defects under shadows and rain, then test whether more examples from those conditions improve recall without increasing false alarms.')
h('Conclusion')
para('The prototype runs in a browser without a dedicated GPU. At the default threshold it missed 45 of 65 annotated defects on the comparison set. A clear output still requires human inspection.')
h('References and reproducibility')
for name,link in [('Arya et al.  RDD2022 dataset and original annotations','https://doi.org/10.6084/m9.figshare.21431547'),('Ultralytics  YOLO11 model and training documentation','https://docs.ultralytics.com/models/yolo11/'),('Tejas Sawant  Road damage detector','https://huggingface.co/SawantTej/road-damage-yolo'),('SafeVixAI  Pothole detector','https://huggingface.co/SafeVixAI/pothole-detector-yolov8n'),('RoadGuard AI  Deployed source code and ONNX model','https://huggingface.co/spaces/amitmehta-ai26/RoadGuard-AI/tree/main')]:
 t(46,y,name,11,True,green);c.linkURL(link,(46,y-3,540,y+12));y-=21
para('The accompanying CSV files contain the 50-epoch log and comparison counts. The training notebook documents the data split and optimization settings.')
c.save()

