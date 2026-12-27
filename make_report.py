from template_info import *
from docx.shared import Pt, Inches,RGBColor
from docx.oxml import OxmlElement
from pathlib import Path
def put(p,v):
 r=p.runs or [p.add_run()]
 r[0].text=v
 for a in r[1:]:a.text=''
def add(i,lines):
 for j,v in enumerate(lines.split('|')):put(P[i+j],v)
def cell(c,v):
 put(c.paragraphs[0],v)
 for p in c.paragraphs[1:]:p._p.getparent().remove(p._p)
def table(i,rows):
 t=T[i]
 for r,vals in zip(t.rows,rows):
  r._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c,v in zip(r.cells,vals):cell(c,v)
def person(i,col,lines):
 for p,v in zip(T[i].cell(0,col).paragraphs,lines):put(p,v)
title='RoadGuard AI: Intelligent Road Damage Detection'
add(1,'A Mini Project Report on\n'+title)
add(8,'SESSION (2025–2026)')
person(9,0,['Submitted by','Amit Mehta','Roll No. ______________','CSE (AI & ML)','Semester VII',''])
person(9,1,['Under the supervision of','_______________________','Designation ______________'])
add(12,'I thank my project guide and the faculty of the Department of Computer Science and Engineering at KCC Institute of Technology and Management for their guidance during this mini project.|I acknowledge the contribution of the RDD2022 authors, who made annotated Indian road photographs available for research. Their original labels made it possible to check discrepancies in the converted data.|I also acknowledge the developers of Ultralytics, OpenCV and ONNX Runtime. Their tools supported training on a remote GPU and inference on a laptop.|I thank my classmates and friends for their encouragement.')
add(17,'I, Amit Mehta, declare that the seventh-semester mini project entitled “'+title+'” is a record of my work in the Department of Computer Science and Engineering (AI & ML), KCC Institute of Technology and Management, Greater Noida, under the guidance of ____________________. The report identifies the datasets, pretrained models and software used in the project.|Date ____________________')
person(20,0,['Place: Greater Noida'])
person(20,1,['Amit Mehta','Roll No. ______________','','Signature ______________',''])
add(22,'Guide’s certification: The above statement is correct to the best of my knowledge.\n\nName and signature ____________________________')
add(23,'Table of Contents')
add(33,'RoadGuard AI helps reviewers locate cracks and potholes in Indian road photographs. The project compares lightweight object detectors and tests whether a custom model can run directly in a browser. An audit found discrepancies in pothole counts on 669 of the first 1,200 training photographs. The second experiment used the original RDD2022 annotations and fine-tuned YOLO11n on 3,000 images. On a separate comparison set of 80 photographs, the model matched 20 of 65 annotated defects at 25% confidence. Precision reached 60.6% and recall reached 30.8%. The public application processes photographs on the user’s device. A desktop version supports video review and survey records. Because the model missed 45 defects, a human reviewer must still examine the original scene.')
add(37,'A road photograph can contain several defects. A reviewer may need to locate a long crack across the lane and distinguish it from small potholes in the same scene. The RDD2022 dataset provides annotated photographs for studying this task [1].|This project focuses on the India subset. A dark patch can be a shadow, a previous repair or an actual depression. Camera angle also changes the apparent size of the damage.|A photograph and a written note can preserve evidence, but the note may leave the exact location of the defect unclear. A marked photograph lets a second reviewer examine the same region.|YOLO11n estimates a class score and a bounding box for each candidate region [2]. Its compact export fits a student laptop with 8 GB of RAM and integrated graphics.|RoadGuard AI presents the predicted regions alongside confidence scores. The reviewer can adjust the threshold and save an annotated photograph.')
add(43,'Challenges for photo reviewers|A single frame can show both damaged and undamaged pavement. A reviewer needs a way to inspect small defects and distinguish duplicate boxes from different defects.')
add(46,'A single label for the entire image cannot show which part of the road caused the prediction. A count without an image is equally difficult to verify.')
add(48,'The detector must identify enough genuine defects to assist review while limiting false alarms. The design therefore has four requirements.|Locate several candidate defects in one image.|Keep cracks and potholes separate.|Show the score that supports each displayed box.|Retain the original image for manual checks.')
add(54,'An adjustable threshold lets the reviewer decide whether a larger number of tentative boxes is worth the extra review time.')
add(56,'The application combines three components.|A detector trained on annotated road photographs.|A filter that suppresses duplicate detections of the same class.|A review screen that draws predictions and exports a marked image.')
add(61,'A clear screen can mean that the model missed damage. A useful inspection tool must make that limitation visible.')
add(63,'The project aims to build and evaluate a low-cost tool for locating visible road damage on ordinary devices.|A model trained with a GPU runs on a CPU after conversion to ONNX. The browser handles individual photographs, while the desktop application supports surveys.|The evaluation measures both missed annotations and incorrect predictions.')
add(67,'The project has five measurable objectives.|Prepare two target classes from the Indian RDD2022 annotations.|Train a compact detector and retain its best validation checkpoint.|Compare predictions against the same 80 reference photographs.|Run inference on a laptop without a dedicated GPU.|Publish a browser demonstration with adjustable confidence.')
add(74,'The implemented scope covers the following tasks.|Inspect a photograph and draw bounding boxes.|Sample video frames in the desktop application.|Export an annotated image or an inspection summary.|The following tasks remain outside the project scope.|Measuring physical depth or pavement strength from one photograph.|Assigning repair budgets or certifying a road as safe.')
add(82,'Three groups can use the prototype.|Students comparing machine learning models.|Survey reviewers checking photographs from a route.|Supervisors reviewing exported inspection evidence.')
table(88,[['Review task','RoadGuard AI'],['Locate a defect','Boxes identify regions for closer inspection.'],['Check model uncertainty','Each prediction includes a confidence score.'],['Compare detectors','The desktop selector runs different models on the same input.'],['Keep a record','The reviewer can export a marked photo.'],['Use modest hardware','The exported detector runs on CPU.']])
add(92,'Arya et al. released RDD2022 with bounding boxes and damage codes [1]. The India subset supports a two-class experiment by grouping D00, D10 and D20 as cracks and retaining D40 as potholes. Other categories fall outside this evaluation.|Ultralytics provides pretrained YOLO11 weights [2]. Fine-tuning adapts those weights to the two target classes. The Sawant [3] and SafeVixAI [4] checkpoints provide external comparisons.|Three issues affect how the results should be interpreted.|A conversion can change which annotations belong to a photo.|Nearby frames can contain nearly identical pavement.|External checkpoints may have seen some comparison images.|These issues motivated an audit of the source labels and a separate record of the comparison set.|Manual road inspection|A conventional photo review may involve two records.|A photograph of the road surface.|An inspection note describing the observed damage.|These records can be difficult to compare across visits.|Different camera positions change the apparent area.|Two observations may refer to the same defect.|Reviewers may disagree on the boundary of a crack.|Object detection for road inspection|The Sawant detector uses an 800-pixel input. The student model uses 640 pixels. The desktop application maps outputs to common class names so that both detectors can be compared against the same reference boxes.')
add(110,'The first training run exposed four practical issues.|Label quality. Pothole counts differed on 669 of 1,200 images despite matching image checksums.|Class performance. The first model matched 14 cracks and zero potholes at 25% confidence.|Sampling. The first 24 photographs helped select the desktop default, limiting independence.|Deployment. A laptop with integrated graphics needs a CPU inference path.')
add(115,'Table 2.1 Detector comparison on 80 photographs')
table(116,[['Detector','Matches / false detections / F1 at 25% confidence'],['Sawant YOLO11n','22 matches, 5 false detections, 47.8% F1'],['Verified YOLO11n','20 matches, 13 false detections, 40.8% F1'],['First custom run','14 matches, 17 false detections, 29.2% F1'],['SafeVixAI YOLOv8n','3 matches, 19 false detections, 6.9% F1']])
add(118,'A fair comparison requires consistent evaluation rules.|Use the same 80 photographs and 65 target annotations.|Match each annotation to at most one prediction of its class.|Apply the same confidence and overlap thresholds.')
add(123,'The project uses the original XML annotations to reduce conversion errors and exports the trained detector for ONNX Runtime Web [5].|Intersection over union and detection metrics|Intersection over union (IoU) divides the overlap area of two boxes by their combined area. Predictions are processed in descending confidence order. A valid match requires at least 0.50 IoU with an unused box of the same class.|Precision measures the share of predictions that match an annotation.|Recall measures the share of annotations the detector finds.|F1 is the harmonic mean of precision and recall.|Rationale for RoadGuard AI|The comparison supports three design choices.|Keep the strongest overall detector as the desktop default.|Publish the student model so its behavior can be inspected directly.|Allow reviewers to change confidence without retraining.|The project therefore supports both model comparison and practical demonstrations of detection errors.')
add(137,'A basic manual workflow records a photograph and notes. Matching observations across files requires the reviewer to identify the affected region again.')
add(139,'RoadGuard places a rectangle and score on each candidate region. The user can compare these predictions with the original scene before retaining any findings.')
add(141,'Training and inspection are separate. Training produced the model once in Colab. A visitor downloads the exported weights and uses the browser for subsequent predictions.')
add(143,'Decode the image and preserve its proportions.|Run the model on normalized RGB values.|Filter candidate boxes and calculate their combined area.|Render the result and provide export controls.')
add(149,'Accept JPG, PNG and WebP photographs in the browser.|Adjust minimum confidence from 10% to 90%.|Show the annotated photograph and counts by class.')
add(153,'Usability. Provide a sample so a first-time user can test the detector.|Reliability. Report invalid files and model loading errors.|Privacy. Process the selected photo in the browser.|Portability. Support CPU inference without a CUDA installation.')
add(158,'The reviewer selects an input, inspects possible defects and decides whether to export the result. Desktop users can also retain an inspection record.')
add(163,'The implementation separates the cost of GPU training from the requirements for everyday use.')
table(165,[['Feasibility type','Evidence'],['Technical','The ONNX model ran on an Intel CPU and in a web browser.'],['Economic','The demonstration uses a free static Hugging Face Space.'],['Operational','A sample photo and confidence slider support a guided demonstration.']])
add(168,'The public application serves static files [6]. The desktop version uses Python and Streamlit. Both can load the same student ONNX weights. Only the desktop version maintains a survey database.')
add(172,'YOLO11n detection pipeline|The 640 × 640 input preserves the aspect ratio by padding unused pixels. The model returns 8,400 candidates with four location values and two class scores.')
add(178,'Scale the longer edge to 640 pixels and center the image.|Divide channel values by 255 and arrange them in RGB planes.|Choose the higher class score and apply the user threshold.|Suppress lower-scoring boxes of the same class above 0.45 IoU.')
add(183,'The browser downloads the weights during the first inspection. Later confidence changes reuse candidate boxes for the current photograph.')
add(187,'The sequence separates three actions.|Loading the model initializes the inference session.|Selecting a new image clears the previous results.|Moving the slider redraws the retained predictions.')
add(192,'An invalid input returns the reviewer to file selection. A valid input can still produce zero boxes, in which case the app recommends manual review.')
add(197,'The desktop app creates one SQLite table named inspections. Saving the same image again replaces its summary. The browser demo keeps the current results in memory.')
add(201,'The schema supports the following operations.|Identify an inspection using an image-derived key.|Store optional coordinates with counts and the detector name.|Export the inspection history to CSV.')
add(206,'The first screen provides a sample photograph and a threshold control. The results screen adds class counts and the fraction of image pixels inside at least one retained box.')
add(213,'The browser provides three review controls.|Choose a different photograph or restore the example.|Move the confidence slider to inspect borderline detections.|Download the marked image or print the view as a PDF.')
add(218,'The following excerpts from inspect.js show how the public application runs inference. The browser calls the model directly, so it does not require a prediction API.')
table(230,[['Design issue','Implemented response'],['Repeated scoring','Reuse scores when the slider changes.'],['Duplicate boxes','Apply suppression separately to each class.'],['Overlapping regions','Count each covered pixel only once.'],['Private photographs','The browser processes images on the device.'],['Uncertain findings','The original photo remains available for comparison.']])
add(232,'These controls let reviewers examine how threshold choices affect the evidence they retain.')
add(234,'A typical inspection follows four steps.|Select a photograph and check that the image is readable.|Run the detector at 25% confidence.|Inspect boxes against the original road surface.|Save the marked image and note any missed defects.|The output supports a follow-up inspection. It cannot determine pavement depth or certify road condition.')
def fig(j,title,content):
 i=[160,170,175,185,194,199,208,211,220,223,226][j-1]
 put(P[i-1],f'Figure 3.{j} {title}');P[i-1].paragraph_format.keep_with_next=True
 cell(T[27].cell(j,2),title)
 t=T[i];r=t.rows[0];r.height=None;r._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
 c=t.cell(0,0);p=c.paragraphs[0];p.clear();p.alignment=1
 p.paragraph_format.line_spacing=1.0
 if j in (7,8):
  p.add_run().add_picture(str(i)+'.png',width=Inches(5.72))
 elif j>=9:
  p.alignment=0
  for k,line in enumerate(content):
   a=p.add_run(('\n' if k else '')+line.strip());a.font.name='Consolas';a.font.size=Pt(8.5)
 else:
  for k,line in enumerate(content.split('|')):
   a=p.add_run(('\n' if k else '')+line);a.font.name='Times New Roman';a.font.size=Pt(11);a.bold=k==0
   if k==0:a.font.color.rgb=RGBColor.from_string('164D43')
fig(1,'RoadGuard use cases','Photo reviewer|↓|Select photo → Detect damage → Review predictions|↙                                      ↘|Browser user                                  Desktop surveyor|Export image or PDF                       Save inspection or CSV')
fig(2,'System architecture','Training photographs and XML labels|↓|Colab training → Best checkpoint → ONNX export|↙                                            ↘|Browser                                              Desktop|ONNX Runtime Web                           Python ONNX Runtime|Canvas and downloads                       Streamlit and SQLite')
fig(3,'Image processing pipeline','Road photograph|↓|Resize and pad to 640 × 640|↓|YOLO11n → 8,400 candidate boxes|↓|Confidence filter → Class-wise suppression|↓|Original coordinates, counts and coverage')
fig(4,'Photo inspection sequence','Reviewer                       Browser                       Model|Choose photograph   →   Decode image|Detect damage           →   Prepare tensor       →   Run YOLO11n|Display boxes             ←   Filter results           ←   Return scores|Adjust slider               →   Reuse scores|Save image                 ←   Export PNG')
fig(5,'Review and export decisions','Choose a photograph|↓|Can the browser decode it?     No → Choose another file|Yes ↓|Run detector and apply confidence filter|↓|Any boxes?     No → Inspect the original manually|Yes ↓|Check predictions → Adjust threshold or export')
fig(6,'Inspections table and primary key','inspections  (single entity)|id  TEXT  PRIMARY KEY|saved  TEXT     detector  TEXT|potholes  INTEGER     cracks  INTEGER|coverage  REAL     grade  TEXT|lat  REAL     lon  REAL     threshold  REAL')
fig(7,'Browser sample before detection',None)
fig(8,'Browser results for sample 043',None)
src=Path('public-demo/inspect.js').read_text(encoding='utf-8-sig').splitlines()
for j,title2,terms in [(9,'ONNX session and tensor input',['ort.env','model??','const out=']),(10,'Class scores and candidate boxes',['const crack=','if(score','const x=(d','boxes.push']),(11,'Confidence filtering and suppression',['for(const a of boxes)','if(a.score','if(keep.some'])]:
 fig(j,title2,[v for v in src if any(v.strip().startswith(s) for s in terms)])
for j,i in enumerate([87,115,164,229,245,299],1):
 if i==299:add(i,'Table 4.2 RoadGuard development milestones')
 cell(T[30].cell(j,2),' '.join(P[i].text.split()[2:]))
 P[i].paragraph_format.keep_with_next=True
add(242,'The project has seven modules. Their outputs connect the training experiment to the deployed application and the local survey tool.')
mods=[
('Annotation audit','Check image identity and target labels','Compare the converted photos with the official release.|Inspect XML boxes and normalize coordinates.|Group the four target codes into two classes.','The audit found 669 disagreements in pothole counts across 1,200 training images.'),
('Dataset preparation','Build non-overlapping image sets','Exclude the 80 benchmark IDs and image hashes.|Remove exact duplicates and shuffle with seed 42.|Write 3,000 training and 500 validation images.','Training included 1,414 crack boxes and 1,152 pothole boxes. Validation included 239 cracks and 209 potholes.'),
('Model training','Adapt YOLO11n to Indian road images','Initialize from pretrained weights.|Use AdamW, a learning rate of 0.001 and batches of eight.|Train for 50 epochs at 640 pixels and retain the best checkpoint.','The Tesla T4 run took approximately 49.5 minutes. The checkpoint evaluation gave 37.1% mAP50 and 15.3% mAP50–95 on validation.'),
('Evaluation','Measure performance on the comparison set','Collect detections at six confidence levels.|Match same-class boxes at 0.50 IoU or higher.|Count true positives, false positives and missed annotations.','At 25% confidence the model matched 13 of 32 cracks and 7 of 33 potholes. Its 13 false positives included nine pothole predictions.'),
('Browser inspection','Run the exported model on the device','Decode the selected image and construct the input tensor.|Execute the model with WebAssembly.|Draw the selected boxes and count covered pixels.','The public demo marked four potholes and one crack on sample 043. On sample 278 it marked one pothole. These counts describe predictions.'),
('Desktop survey','Review photos and sampled video frames','Choose between the four local detectors.|Sample video frames for visual review.|Record inspection summaries and optional coordinates.','The desktop custom model marked three potholes and one crack on sample 043. Differences in resizing may affect scores near the threshold.'),
('Reporting','Retain evidence for follow-up','Save marked photographs in the browser.|Print a report using the browser print dialog.|Download a CSV of desktop inspection records.','The exported counts describe photographs. Repeat observations of a defect can occur in adjacent video frames.')]
table(246,[['Module','Purpose']]+[m[:2] for m in mods])
for j,(name,desc,steps,res) in enumerate(mods):
 add(248+7*j,name+'|'+desc+'.|Key functions|'+steps+'|'+res)
table(300,[['Phase','Scope','Work completed','Evidence'],['1','Data','Compare source labels','669 count differences'],['2','Split','Prepare detector inputs','3,500 photos'],['3','Training','Fine-tune YOLO11n','50 epochs'],['4','Testing','Compare four models','80 photos'],['5','Export','Convert to ONNX','CPU inference'],['6','Release','Deploy the static site','Two photos checked']])
add(302,'The application is available for demonstrations. Evaluation on independent routes remains open.')
add(305,'RoadGuard AI locates potential cracks and potholes on an ordinary computer. The custom run improved F1 from 29.2% to 40.8%. The second run changed both the annotation source and the number of training images, so the experiment cannot isolate their individual effects.|At 25% confidence, 20 of 33 predictions matched an annotation, giving 60.6% precision. The model recovered 20 of 65 defects, giving 30.8% recall. At 10%, it found ten more defects but generated 39 additional false alarms. The Sawant model retained the best overall F1 at 25% and remains the desktop default.')
add(308,'The following experiments would strengthen the evidence.|Separate routes before training to avoid near-duplicate road scenes.|Compare both label sources on identical photographs with fixed training settings.|Collect independently labelled examples in rain and shadow.|Measure latency and memory on multiple phones and laptops.|Compare repeat frames before counting unique defects in a video.|The priority is to reduce missed defects on unfamiliar roads without overwhelming reviewers with false alarms.')
add(316,'')
for i,ref in enumerate(['D. Arya et al., “RDD2022: A multi-national image dataset for automatic road damage detection,” Figshare, 2022. doi: 10.6084/m9.figshare.21431547.','Ultralytics, “YOLO11,” Ultralytics documentation. [Online]. Available: https://docs.ultralytics.com/models/yolo11/','T. Sawant, “Road damage YOLO,” Hugging Face. [Online]. Available: https://huggingface.co/SawantTej/road-damage-yolo','SafeVixAI, “Pothole detector YOLOv8n,” Hugging Face. [Online]. Available: https://huggingface.co/SafeVixAI/pothole-detector-yolov8n','Microsoft, “ONNX Runtime Web.” [Online]. Available: https://onnxruntime.ai/docs/get-started/with-javascript/web.html','A. Mehta, “RoadGuard AI,” Hugging Face Spaces. [Online]. Available: https://huggingface.co/spaces/amitmehta-ai26/RoadGuard-AI'],317):add(i,ref)
d.add_paragraph('Figures 3.7 and 3.8 show RDD2022 India 043 by Arya et al. via ashmeera, with RoadGuard annotations in Figure 3.8. CC BY-SA 4.0. https://creativecommons.org/licenses/by-sa/4.0/')
q=d.add_paragraph();q.alignment=1;q.add_run().add_picture('Submission/Demo-QR.png',width=Inches(1.45))
q=d.add_paragraph('Live demonstration\nhttps://amitmehta-ai26-roadguard-ai.static.hf.space/index.html');q.alignment=1
d.core_properties.author='Amit Mehta';d.core_properties.title=title
d.save('Submission/RoadGuard-KCC.docx')
for idx in [9,20]:
 for cc in T[idx].rows[0].cells:
  for p in cc.paragraphs:
   for e in p._p.xpath('./w:pPr/w:numPr'):e.getparent().remove(e)
for i in range(91,135):
 if i in P:
  P[i].paragraph_format.space_after=Pt(3)
  P[i].paragraph_format.space_before=Pt(6 if P[i].style.name.startswith('Heading') else 1)
for i in (208,211):
 T[i].cell(0,0).paragraphs[0].paragraph_format.space_after=Pt(7)
for i in [250,257,264,271,278,285,292]:
 P[i].paragraph_format.keep_with_next=True
 P[i-1].paragraph_format.keep_with_next=True
d.save('Submission/RoadGuard-KCC.docx')
