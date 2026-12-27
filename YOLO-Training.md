# YOLO11n CPU fine-tuning

This experiment starts from the official COCO checkpoint https://huggingface.co/Ultralytics/YOLO11/resolve/main/yolo11n.pt and updates the detector for crack and pothole recognition. It does not overwrite the app's ONNX models.

## Reproduction in PowerShell
Use a new directory for fresh data preparation. Keep samples/ from the RoadGuard distribution for the overlap checks.

    python -m venv .trainenv
    .\.trainenv\Scripts\python.exe -m pip install ultralytics==8.4.260
    curl.exe -fsSL https://huggingface.co/Ultralytics/YOLO11/resolve/main/yolo11n.pt -o yolo11n.pt
    .\prepare_training.ps1
    .\.trainenv\Scripts\python.exe -u train_yolo.py

The downloader uses PowerShell 7. It selects the first 96 nonempty train and 32 nonempty validation label files from the India directory at https://huggingface.co/datasets/ashmeera/rdd2022-yolo. It keeps images containing D00, D10, D20 (combined as class 0) or D40 (class 1). Photos are unchanged. Label IDs were remapped and other classes removed. Original data by Arya et al., https://doi.org/10.6084/m9.figshare.21431547, via ashmeera, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Ultralytics weights and framework are AGPL-3.0.

Training uses 80 photos with 101 cracks and 72 potholes. Validation uses 29 photos with 38 cracks and 28 potholes. The split excludes exact file and image ID duplicates against the benchmark and between sets. Adjacent views may still correlate. This positive-only pilot does not measure false alarms on clean roads. The training script freezes the first 10 layers and runs 10 epochs at 416 pixels with batches of two. Use the validation metrics for model selection. Evaluate separately before integrating the model into the app.

Check runs/india_cpu/results.csv for completed epochs and weights/best.pt and weights/last.pt for checkpoints. Repeated runs use numbered folders.

## Larger experiment

The separate train_large.py script starts from yolo11n.pt. Source archive from https://huggingface.co/datasets/aiswarya9302/RDD_2022India, original RDD2022 by Arya et al. Local archive training_data/India.zip. The archive uses 0, 1, 2 for cracks and 3 for potholes. The script maps them to 0 and 1 respectively. The two projects use different source label mappings.

Run .\.trainenv\Scripts\python.exe train_large.py prepare once to generate deterministic manifests. Training selects 500 crack-only, 500 pothole-containing and 200 background images. The 200 validation photos are sampled without balancing. Source IDs and file hashes are disjoint between splits and exclude samples/ and the pilot validation images. The comparison to the pilot is not controlled because validation sets differ.

Start with .\.trainenv\Scripts\python.exe -u train_large.py. The current background run writes large-train.log and large-error.log. Check runs/india_50/results.csv after each epoch. If interrupted after an epoch, resume with .\.trainenv\Scripts\python.exe -u train_large.py resume only after the existing process stops. Keep the laptop awake. New weights do not automatically replace the app models.
