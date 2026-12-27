---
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
