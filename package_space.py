from pathlib import Path
import shutil, zipfile
out=Path('hf-space')
out.mkdir(exist_ok=True)
for f in 'engine.py survey_tools.py crop_panel.py train_crops.py crop_predictions.csv crop_ridge.npz Model-comparison-80.csv sweep_benchmark.csv sweep_baseline.csv road.onnx pothole.onnx pilot.onnx verified.onnx AGPL-3.0.txt MODEL-LICENSE.txt YOLO11-MODEL.md'.split():
    shutil.copyfile(f,out/f)
with zipfile.ZipFile(out/'samples.zip','w',zipfile.ZIP_DEFLATED) as z:
    for file in Path('samples').glob('India_*'):
        if file.suffix in ('.jpg','.txt'): z.write(file)
    assert len(z.namelist())==160
app=Path('app.py').read_text(encoding='utf8')
app=app.replace('LOCAL CPU','HOSTED CPU').replace("db=sqlite3.connect('survey.db')","""st.caption('Uploads are processed on this server. Avoid sensitive images and coordinates. Session history resets on refresh. Export the CSV to keep it.')
db=sqlite3.connect(':memory:')
if 'survey_bytes' in st.session_state:
    db.deserialize(st.session_state.survey_bytes)""").replace('db.close()',"""db.commit()
st.session_state.survey_bytes=db.serialize()
db.close()""").replace('Inference runs locally.', 'Inference runs on the hosted CPU.').replace('Custom YOLO11n refers to the completed 50-epoch Colab run. It is distinct from the local CPU pilot.', 'Verified YOLO11n used 3,000 official India training photos. Custom YOLO11n is the earlier 1,200-photo experiment.')
assert 'survey.db' not in app
(out/'app.py').write_text(app,encoding='utf8')
(out/'README.md').write_text("""---
title: RoadGuard AI
emoji: 🛣️
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
---
# RoadGuard AI
Inspect a road photo or short video for possible cracks and potholes. Select RoadGuard Verified YOLO11n to try the 50-epoch student model trained on 3,000 RDD2022 India photos. The default detector has higher overall F1 on our 80-photo comparison. Experimental results need manual verification.

Uploads are processed on the server. History is session-only. Map tiles may be requested from external services. Avoid private data.

## Credits
SawantTej road-damage-yolo and Ultralytics YOLO11 models use AGPL-3.0. See AGPL-3.0.txt and YOLO11-MODEL.md. SafeVixAI pothole-detector-yolov8n uses MIT, see MODEL-LICENSE.txt.
Unmodified examples and annotations by Arya et al., [RDD2022](https://doi.org/10.6084/m9.figshare.21431547) via [ashmeera](https://huggingface.co/datasets/ashmeera/rdd2022-yolo), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
""",encoding='utf8')
(out/'requirements.txt').write_text("""streamlit>=1.50,<2
numpy>=2,<3
pandas>=2.2,<4
onnxruntime>=1.20,<2
opencv-python-headless>=4.10,<6
pillow>=11,<14
reportlab>=4,<6
pydeck>=0.9,<1
""")
(out/'Dockerfile').write_text("""FROM python:3.13-slim
ENV HOME=/home/user PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN useradd -m -u 1000 user && mkdir /home/user/app && chown user:user /home/user/app
WORKDIR /home/user/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=user:user . .
USER user
RUN python -m zipfile -e samples.zip . && python -c "import engine, survey_tools, crop_panel, train_crops"
EXPOSE 7860
CMD ["streamlit","run","app.py","--server.address=0.0.0.0","--server.port=7860","--server.headless=true","--server.maxUploadSize=80","--browser.gatherUsageStats=false","--server.fileWatcherType=none"]
""")

