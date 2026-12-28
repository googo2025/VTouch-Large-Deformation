**English** / [简体中文](README.zh-CN.md)　·　[Paper draft](paper/README.md)　·　[English Word draft](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_EN.docx)　·　[Chinese Word draft](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_CN.docx)　·　[Supplementary methods (Chinese HTML)](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Supplement.html)

# VTouch · Large 3D deformations from one internal camera

**One endoscope tracks the motion of 3,649 material vertices on a soft tactile finger.** As the finger bends and indents, the model estimates the displacement of its outer sleeve from the inner texture. It uses an unloaded reference and the internal image sequence. No contact region, actuator command, angle or external view is supplied at inference.

![Endoscopic input, reconstructed 3D surface and external camera views on the same timeline](figures/hero.gif)

**GS162 · held-out 75° tilt** — All 42 synchronized samples of action 156. The dashed line marks the unloaded shape. Color and the trace show predicted inward displacement along the unloaded normals in model mm. Playback preserves the recorded timing, including a 0.6 s gap. [Reproduce this example](model/README.md)

[Data and demos](https://github.com/googo2025/VTouch-Large-Deformation/releases/tag/v1.0.0) · [Research history](archive/HISTORY.md) · [270 audit records](evidence/all_audits.csv) · [Holdout results](evidence/protocols.csv)

## How large were the deformations?

In **11 cylinder recordings** with local 3D labels, the external vision teacher estimated peak inward motion of **9.68–11.58 model mm**, or **55.3–66.2% of the unloaded radius**. When entire recordings were held out, predicted and teacher peaks differed by **0.466 model mm** on average in absolute value. Fixing the frame and vertex at the teacher peak gave a mean absolute inward difference of 0.704 model mm.

Nominal actuator travel ranged from 0 to 25 mm across 528 cylinder recordings. The 11 labeled runs all used 15 mm. Inward motion includes bending and local indentation. Motion of at least half the radius occurred in 384 of 1,625 dynamic frames and accounted for 2,438 of 816,083 valid vertex–frame pairs. [Peaks by recording](evidence/strata/peaks_by_video.csv) · [Errors by displacement band](evidence/strata/strata_summary.csv)

## Strong generalization test · Seven white-glove motions

[![Predicted mesh projected onto real footage of seven hand motions. Presses, oblique and axial dome loading, bending, sliding, pinching and grasping](figures/white-glove-actions.gif)](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/figures/white-glove-actions.mp4)

**[Download the full-resolution MP4 · 20.11 s](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/figures/white-glove-actions.mp4)** · [Source frames, timing and predicted peaks](evidence/white-glove-action-frames.csv) · [All 1,087 evaluation frames](evidence/white-glove-evaluation.csv)

**The cyan grid on the side video is a projection of the same 3,649-vertex prediction shown in the center.** Above left is the endoscope input. Below it is a second view of the predicted tip. Watch the indentation travel toward the base twice, then compare the upper and lower sides during the two pinches.

The side camera is for visual checks only. We compensate for mount motion and use a fixed, approximate projection. On bright areas, including the glove, orange dots trace the predicted outline so the hand stays visible. The outline can depart from the real surface. Each trace shows peak predicted inward motion in model mm. The seven excerpts preserve the original sampling intervals to 0.01 s within each cut.

| Start | Action | Endoscope frames (zero-based) |
|---:|---|---:|
| 0.00 s | Three presses along the finger | 514–542 |
| 3.30 s | Oblique loading on the dome | 556–575 |
| 5.70 s | Axial push on the rounded tip | 582–606 |
| 8.61 s | Deep bend from above | 622–640 |
| 11.01 s | Two long slides from tip toward base | 723–755 |
| 14.72 s | Two opposed pinches | 789–810 |
| 17.01 s | Multi-finger grasp, bending and release | 966–992 |

**GS162 · record0** — 175 frames selected from one manual recording excluded from training and model selection. The mesh responds to opposing pressure, but reproduces the two indentations unevenly. Occlusion prevents direct validation of hidden contact locations and indentation depths. Across the annotated portions of the entire recording, mean absolute side-view edge displacement errors were 3.29 px for single presses, 15.37 px for pinches and 13.26 px for grasps, weighted by valid edge samples. [Short single-finger replay](figures/white-glove.gif) · [Short clip timing](evidence/white-glove-frames.csv)

## Test rig and sensor

![CAD assembly of the two-axis fixture and E02 hemispherical indenter](figures_en/rig.png)

A rotates the specimen around its long axis. B tilts the finger relative to the vertical E02 indenter, which has a tip radius of 2.5 mm. The side projection on the right shows A = 0° and B = 60° with the fixture omitted. Clearance is illustrative.

A hollow, textured silicone core (Shore A 40) sits inside a black silicone sleeve (Shore A 0). The flared sleeve is stretched by hand and bonded to the housing. A 3.5 mm N735 endoscope module uses an OV9734 sensor and a lens marketed as the 140° “distortion-free” option. Installed field of view and residual distortion were not independently measured. The endoscope and side camera each record at 1280 × 720. The overhead OAK-D-S2-FF records stereo images. [Fabrication and imaging details in §2.1](paper/README.md#hardware)

## What the external views supervise

![T28 multiview teacher reconstruction](figures/teacher.gif)

**T28 · external reconstruction** — 15 recorded samples. The stereo pair constrains visible 3D marker motion. The side camera supplies the lower edge and 2D marker displacements. Each marker stays bound to one reference triangle. Visibility determines which contours enter the fit, leaving the occluded area unmeasured. The lower-left trace shows peak total displacement. This earlier replay illustrates how teachers were built.

## Following the same material surface

![Cylinder loading with endoscopic input and an independent side view](figures/cylinder.gif)

**B12 · cylinder loading** — 20 selected samples from the earlier GS141 model. The lower-right panel projects its prediction into the side view. The trace measures peak inward motion along the rest normals. The recordings show different actions, viewpoints and quantities, so their colors alone cannot be used to rank models.

## From training observations to inference

### 1. Fit the external teacher

Synchronize recordings and bind observations to the unloaded sleeve. For cylinder trials, initialize each active frame from the preceding frame and take four geometric updates. Then fit all active frames jointly with five iterations of reweighted sparse Gauss–Newton. Mesh-attached Gaussians provide stereo intensity residuals. A local correction refines the indentation shoulders in 10 of 11 recordings. [Observation coverage](evidence/coverage.json) · [Vector diagram](figures_en/teacher_flow.svg)

![External views, local supervision and held-out evidence](figures_en/teacher_flow.png)

### 2. Infer the mesh from the endoscope

Reference and current images supply texture motion. Two statistics interpolated at onset enter a shared encoder. The first measured frame at or above threshold also contributes to the axial and angular coordinates. The network predicts 32 parameters that decode to a fixed mesh. [Displacement equations in code](model/field.py) · [Vector diagram](figures_en/model_flow.svg)

![Internal images to the full mesh](figures_en/model_flow.png)

### 3. Evaluate grouped holdouts

Hold out entire recordings, stations, azimuths or tilts. Some actions in the station split share a long recording across folds but use disjoint frame intervals. All protocols reuse the same experimental platform. [Fold audit](evidence/fold_audit.csv) · [Vector diagram](figures_en/fold_flow.svg)

![Grouped training and evaluation](figures_en/fold_flow.png)

## Replay one complete action

With NumPy and CPU PyTorch installed, run this from the repository root.

```bash
python -B model/replay.py
```

The example starts with 42 × 448 precomputed internal features, decodes a 42 × 3,649 × 3 displacement array and compares it with the archived output. The repository includes weights for the example tilt fold and three recording folds, the template and provenance notes. Matching the archive verifies the calculation. Physical accuracy needs independent observations.

## Data and historical results

| Download | Contents | Details |
|---|---|---|
| [Selected interactive demos](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_selected.zip) | 27 synchronized model options, cap and cylinder loading, glove replays, earlier teachers and 200 historical tables | [Offline instructions](archive/demo_README.md) |
| [Cylinder records](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_body_raw_528.zip) | 14 plans, 528 recordings, 76,328 endoscope timestamps | [Scope](archive/BODY_README.md) · [Index](archive/BODY_INDEX.csv) |
| [Cap records](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_raw_cap.zip) | 425 planned actions, 387 included, 240 in the main loading evaluation | [Selection criteria](archive/CAP_README.md) |
| [Reanalysis](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_statistics.zip) | Per-marker and per-recording results, reference frames and ablations | [Matched comparisons](evidence/triplets.csv) · [Reference corrections](evidence/replay.csv) |
| [Methods and code](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/history.zip) and eight historical data volumes | 408 documents, 3,554 code entries, 3,116 CSVs and 568 JSON files | [Index](archive/HISTORY_INDEX.csv) · [Checks](archive/HISTORY_CHECKS.json) |

The numerical archives preserve frame IDs, timestamps, calibration and trial associations. Some records are column extracts or have device identifiers removed. Video is limited to selected replays. Raw device commands, credentials and sealed trials are excluded. Earlier experiments retain their original metrics. Reused baselines and random seeds are not independent samples.

## How to read the 3D errors

At the same time and material point, subtract the two 3D displacement vectors and average the Euclidean lengths of the differences. All entries below use whole-recording holdout and model mm.

| Matched observations | Pairs | Teacher vs. stereo | Endoscope vs. stereo | Endoscope vs. teacher |
|---|---:|---:|---:|---:|
| Two withheld cylinder markers | 2,565 | 0.726 | 0.754 | 0.147 |
| All shared markers in the cap loading group | 15,603 | 0.250 | 0.316 | 0.283 |
| Subset physically on the cap | 181 | 0.343 | 0.429 | 0.435 |

On-cap markers came from two recordings near the junction. The distal 5 model mm of the cap lack direct 3D markers. Stereo observations depend on triangulation, timing and registration. At B = 60° dynamic correction requires a reliable clamp pose. At 45° and 75° we retain the unloaded reference. Only observed regions can be assessed directly.

## Repeated loading and variation across recordings

![Three presses in one recording and peak differences in all eleven recordings](figures_en/peak_trace.png)

The left panel shows recording 1272, the median of 11 when ranked by absolute peak difference. Both traces take the maximum normal inward displacement on the common support at each frame. Gaps indicate missing data. The right panel compares independent maxima within each recording, in model mm.

[Frame data](evidence/strata/peaks_by_frame.csv) · [Recording data](evidence/strata/peaks_by_video.csv) · [Vector plot](figures_en/peak_trace.svg) · [Plotting script](figures_en/diagram_en.py)
