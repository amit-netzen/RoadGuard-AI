from train_yolo import ROOT
import torch
from ultralytics import YOLO
from pathlib import Path
import shutil
torch.set_num_threads(1)
model=YOLO('runs/india_cpu/weights/best.pt')
assert model.names=={0:'crack',1:'pothole'}
p=model.export(format='onnx',imgsz=416,dynamic=False,opset=17,simplify=False,device='cpu')
shutil.copyfile(p,'pilot.onnx')
