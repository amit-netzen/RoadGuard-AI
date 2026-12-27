# RoadGuard AI demonstration and viva

## Three-minute walkthrough

- 0:00–0:30. Explain the problem. A reviewer needs to find visible damage and record where it occurs. Show the CPU-only interface.
- 0:30–1:10. Choose Try a sample and Pothole 278. Compare the original with the box, then download the PDF. Select Crack 222 and identify the predicted subtype.
- 1:10–1:50. Open Mixed results 043. Explain that six D40 annotations are present. Compare both detectors and discuss misses. A higher score is not a depth measurement.
- 1:50–2:30. In Model comparison move from 35% to 25%, then 10%. Explain how recovering defects can increase false alarms.
- 2:30–3:00. Show the survey dashboard. Save a test record only if appropriate. Use a real known location or leave it blank. Finish with the need for independently labeled local images.

## Questions to practice

**Did you train the models?** Both YOLO detectors are pretrained ONNX exports. A separate linear ridge classifier was trained locally on marked defects. The project work covers preprocessing, decoding two output formats, measurement, evaluation, comparison, storage and reporting. Explain the AI assistance used in development.

**Why object detection?** One image can contain several defects in different locations. A single classification label cannot locate each instance.

**Why use ONNX?** It allows the exported models to run through a CPU runtime without loading a full training framework.

**Why are there two IoU thresholds?** At 0.45 the application suppresses overlapping predictions of the same group. At 0.50 the evaluator decides whether a prediction matches an annotation. They answer different questions.

**What does 71.4% mean?** Five of seven YOLO11n pothole predictions matched labels at 25% confidence. It does not mean 71.4% of potholes were found. Only 5 of 33 were found.

**Why not report accuracy?** Background does not have a fixed count of true negative boxes. Per-class precision and recall give interpretable counts of false alarms and misses.

**What might cause misses?** Small distant defects, shadows, uncommon viewpoints or mismatched label conventions are possibilities. The experiment did not isolate their effects.

**Can you estimate cost or depth?** No. A bounding rectangle contains background. Coverage depends on perspective and cropping. Field measurements would be needed.

**Why is the benchmark exploratory?** The sample is small, comes from one country, and influenced threshold selection. Prior model exposure is unknown.

**What is the next experiment?** Compare the same models on a separately labeled set of roads unseen during development, with the threshold fixed before evaluation.

## Training lab

Open Training lab, review one wrong prediction and switch to Correct predictions. Explain that the test fold excluded every crop from the same source photo. Horizontal flips only augmented training. The classifier scored 42/65 on annotated crops. The final saved model uses all 65 crops for new predictions. Never report this number as full-road detection accuracy.
