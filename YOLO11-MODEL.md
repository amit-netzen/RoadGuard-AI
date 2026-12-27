---
license: agpl-3.0
library_name: ultralytics
pipeline_tag: object-detection
tags:
  - yolo
  - yolo11
  - yolo26
  - road-damage
  - rdd2022
  - object-detection
datasets:
  - RDD2022
metrics:
  - map
---

# Road damage detection: nano YOLO weights (RDD2022)

Ultralytics YOLO checkpoints that detect four road-damage classes on dashcam-style road images:

| Id | Code | Damage |
|---:|---|---|
| 0 | D00 | Longitudinal crack |
| 1 | D10 | Transverse crack |
| 2 | D20 | Alligator crack |
| 3 | D40 | Pothole |

**Live demo (runs in your browser):** https://huggingface.co/spaces/SawantTej/road-damage-detection
**Code, protocol and full results:** https://github.com/SawantTej2912/road_damage_detection

## Files

| File | Model | Input | Val mAP@0.5 | Test mAP@0.5 | Notes |
|---|---|---:|---:|---:|---|
| `yolo11n_800.pt` | YOLO11n | 800 | 0.534 | **0.530** | Selected on validation, then evaluated once on test (conf 0.05) |
| `yolo26n_800.pt` | YOLO26n | 800 | **0.562** | – | Post-selection follow-up, validation only |
| `yolo26n_640.pt` | YOLO26n | 640 | 0.536 | – | Post-selection follow-up, validation only |
| `yolo11n_attention_640.pt` | YOLO11n + C2PSA neck attention | 640 | 0.501 | – | Ablation |
| `yolo11n_p2_attention_800.pt` | YOLO11n + P2 head + attention | 800 | 0.479 | – | Ablation, validation only |

All runs: COCO-pretrained, 50 epochs, seed 0, Kaggle Tesla T4, same augmentation. Each checkpoint is the epoch
with the best validation mAP@0.5. About 2.6M parameters; the selected model runs in 9.9 ms per image on a T4.

ONNX versions for browsers and CPUs (`*.onnx`, opset 17, exported with Ultralytics 8.4.244, NMS built in):
input `images` float32 `[1, 3, S, S]` (RGB, 0–1, letterboxed with gray 114), output `[1, 1000, 6]` =
`x1, y1, x2, y2, score, class` in letterboxed pixels, scores ≥ 0.05. Detections match the PyTorch checkpoints.

| ONNX file | Input S | Browser latency* |
|---|---:|---:|
| `yolo11n_800.onnx` | 800 | ~230 ms |
| `yolo26n_800.onnx` | 800 | ~200 ms |
| `yolo26n_640.onnx` | 640 | ~125 ms |

\* ONNX Runtime Web 1.31.1, WebAssembly, 1 thread, Chrome on an Apple-silicon Mac; median of warm runs on 6 images.

## Data and protocol

- Official RDD2022 (CRDDC2022) release, China_Drone excluded: 35,984 images, 51,938 boxes, six countries.
- Grouped 70/15/15 split with MD5 and perceptual-hash leakage checks (25,355 / 5,163 / 5,018 images).
- Model selection and the confidence threshold use validation only; the test split was used once.

## Usage

```python
from huggingface_hub import hf_hub_download
from ultralytics import YOLO

model = YOLO(hf_hub_download("SawantTej/road-damage-yolo", "yolo11n_800.pt"))
results = model.predict("road.jpg", imgsz=800, conf=0.25)
results[0].show()
```

## Limitations

Single seed. No country-held-out evaluation. Potholes (D40) are the weakest class (test AP@0.5 0.415).
Not validated for deployment; expect lower accuracy on images unlike dashcam road views.

## License and attribution

Weights trained with [Ultralytics](https://github.com/ultralytics/ultralytics) (AGPL-3.0).
Training data: RDD2022, Arya et al., CC BY 4.0 ([Figshare](https://doi.org/10.6084/m9.figshare.21431547)).
Author: Tejas Sawant.
