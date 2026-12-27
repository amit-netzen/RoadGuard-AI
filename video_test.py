from survey_tools import analyze
from engine import detect,load
from pathlib import Path
import cv2, tempfile
paths=[Path('samples',f'India_{n:06d}.jpg') for n in [278,222,43]]
with tempfile.TemporaryDirectory() as d:
    clip=Path(d)/'demo.avi'
    writer=cv2.VideoWriter(str(clip),cv2.VideoWriter_fourcc(*'MJPG'),5.,(720,720))
    assert writer.isOpened()
    for path in paths:
        frame=cv2.resize(cv2.imread(str(path)),(720,720))
        for _ in range(5): writer.write(frame)
    writer.release()
    table,frames=analyze(clip,load(),.25,1,lambda i:None)
    assert len(frames)==3 and table.seconds.tolist()==[0,1,2]
    print(table)
    assert table.potholes.iloc[0]>=1
    table,frames=analyze(clip,load('pilot.onnx'),.25,2,lambda i:None)
    assert len(frames)==2
    print(table)
