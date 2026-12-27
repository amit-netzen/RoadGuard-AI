# RoadGuard AI

[Try RoadGuard AI in your browser](https://amitmehta-ai26-roadguard-ai.static.hf.space/index.html)

RoadGuard AI marks possible potholes and cracks in road photos. The browser demo runs the custom YOLO11n model on your device. The Streamlit app adds detector comparison, video sampling, local survey history and reports.

## Getting started

For a fresh clone, follow the Windows setup below. To serve the browser version locally with Python, run `python -m http.server 8080 --bind 127.0.0.1 --directory public-demo` and open http://127.0.0.1:8080/. The browser build includes the ONNX model and WebAssembly runtime.

## Training and evaluation

Use [RoadGuard-Verified.ipynb](RoadGuard-Verified.ipynb) in Colab for the final training procedure. It downloads official RDD2022 annotations, excludes the 80 comparison images, trains on 3,000 images and validates on 500. The 50-epoch run produced [these metrics](verified-results.csv). The exported model is `verified.onnx`. The other notebooks document earlier experiments with different annotations.

| Detector | Matches | False positives | Missed | F1 |
| --- | ---: | ---: | ---: | ---: |
| Custom verified YOLO11n | 20 | 13 | 45 | 40.82% |
| Sawant YOLO11n (desktop default) | 22 | 5 | 43 | 47.83% |

[Full comparison](Model-comparison-80.csv) on 80 India photos at 25% confidence and 0.50 matching IoU. These are diagnostic results. Some photos informed model selection, and external training overlap is unknown. Treat all detections as suggestions for human review.

## Repository layout

- `public-demo/` contains the deployed static app. `hf-space/` contains an alternative Docker build.
- `app.py`, `engine.py`, `survey_tools.py` and `crop_panel.py` implement the desktop app.
- `samples/` contains the 80 credited benchmark photos and labels.
- Training and document-generation scripts are included for reference. Some generators require local datasets or an institutional Word template that are outside the repository.

## Run after setup

Double-click Start.cmd. Keep any server window open. Use http://localhost:8517/ if the browser does not appear. The old port 8501 is obsolete.

1. Choose Try a sample and keep the default YOLO11n model at 0.25.
2. Inspect the pothole in image 278 and the crack in 222. Expand the original photo for comparison.
3. Try 043 to see missed damage. Switch detectors to compare the same scene.
4. Upload a JPG or PNG. Coordinates are optional and entered manually. A map needs network access. Do not infer coordinates from a sample filename.
5. Download a PDF or save an inspection. Saving the same file overwrites its summary, including the detector and location. The dashboard exports a CSV. Records are in survey.db, which is excluded from the submission package.
6. Open Model comparison for image-level evaluation results aggregated by defect class.

## Setup on another Windows computer

Extract the whole project first. Use Python 3.13 and run these commands from PowerShell in the extracted folder.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe smoke.py
    .\Start.cmd

Run .\.venv\Scripts\python.exe evaluate.py to regenerate the benchmark and confidence sweep CSVs. This processes 80 images per model and takes longer than a single scan.

## Sources and limitations

- road.onnx is Tejas Sawant's yolo11n_800.onnx, AGPL-3.0. See YOLO11-MODEL.md and AGPL-3.0.txt. https://huggingface.co/SawantTej/road-damage-yolo
- pothole.onnx is SafeVixAI's YOLOv8n. See MODEL-LICENSE.txt and the upstream training/validation caveat at https://huggingface.co/SafeVixAI/pothole-detector-yolov8n
- The two external detectors above are pretrained. The custom Verified YOLO11n model was fine-tuned for this project using Ultralytics (AGPL-3.0). A separate crop classifier was trained locally. Model training and sample overlap cannot be excluded. Development included AI assistance.
- Photos and YOLO labels under samples are from Arya et al., RDD2022 https://doi.org/10.6084/m9.figshare.21431547 via https://huggingface.co/datasets/ashmeera/rdd2022-yolo (first 80 India/images/test entries plus corresponding India/labels/test files, copied unchanged). Samples are CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ . Retain these credits and license for annotated sample derivatives.
- No physical severity or repair recommendation is measured. This is an educational prototype. Verify detections manually.


## Training lab

Run .\.venv\Scripts\python.exe train_crops.py from the project directory to reproduce the five-fold experiment and refit crop_ridge.npz. The file crop_predictions.csv records out-of-fold predictions, with 0 for crack and 1 for pothole. The Training lab tab shows individual errors and accepts a tightly cropped defect. The classifier has no background class. It does not change the YOLO pipeline.

## Version 3 demonstration

- Inspect a photo opens a sample preview. Click Inspect this example, then choose Side by side for the original and annotated views. Before / after accepts a separate comparison photo. Reports and counts still refer to the first image.
- Video review accepts MP4, MOV or AVI up to 80 MB. It processes up to 60 frames at 1, 2 or 5 second intervals. Download the annotated JPEGs and timestamped CSV as a ZIP. A continuous pothole can be counted in successive frames. Timing uses the reported frame rate.
- Survey dashboard plots detections by day. Save photos with coordinates and switch Location layer to Damage heatmap. Counts weight the heatmap. The map needs online tiles and WebGL.
- Model comparison includes overall and per-class metrics from the completed Colab experiment on all 80 photos. The smaller subsets have results for the two pretrained detectors only.
- The optional RoadGuard CPU pilot (pilot.onnx) is the 10-epoch two-class model trained on 80 images, exported at 416 pixels. It is experimental and can miss visible damage. It uses Ultralytics YOLO11n (AGPL-3.0) and RDD2022 India by Arya et al. via ashmeera. The separate 50-epoch Colab checkpoint is not bundled. The default remains Sawant YOLO11n.
- Run video_test.py and feature_test.py with the app Python environment to test video inference and UI controls. The tests use temporary files.
