---
title: RoadGuard AI
emoji: 🛣️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
license: agpl-3.0
short_description: Detect cracks and potholes in road photos with YOLO11n
---
# RoadGuard AI
Browser photo inspection demo using ONNX Runtime Web 1.23.2 (MIT) and a fine-tuned Ultralytics YOLO11n detector (AGPL-3.0). Photos are processed on the device. The first run downloads model and runtime files.

Trained for 50 epochs on 3,000 India images with 500 validation images from [RDD2022](https://doi.org/10.6084/m9.figshare.21431547). D00, D10 and D20 are grouped as cracks, D40 denotes potholes. Validation mAP50 was 37.1%. This is an educational prototype. Inspect results manually.

Sample India_000043.jpg by Arya et al. via [ashmeera](https://huggingface.co/datasets/ashmeera/rdd2022-yolo), unchanged under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Retain credit and share alike for annotated sample derivatives.
