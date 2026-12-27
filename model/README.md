# Frozen endoscope model and one complete synchronized replay

This directory is a portable, CPU-only example of a single-camera model estimating a 3D displacement vector for each of 3,649 fixed material vertices. The reference mesh is shared across frames. The test sequence is one segmented machine-indentation action. No camera service, internet connection, checkpoint deserialization or external observation files are needed.

## Run

Use an environment with NumPy and CPU-capable PyTorch. The export was checked with NumPy 2.2.6 and PyTorch 2.11.0, on CPU. From this directory run

```sh
python -B replay.py
```

The script validates the numeric arrays, reconstructs all 42 paired time steps, then loads the saved reference for comparison. It prints a numerical report and writes no files. See [the original CPU replay log](replay_check.txt). To access the unrounded 3D result from Python, use

```python
from replay import HERE, load_arrays, load_model, reconstruct
import json
idx = json.loads((HERE / "index.json").read_text(encoding="utf8"))
mesh = load_arrays(idx, "mesh.npz")
x = load_arrays(idx, "j156_input.npz")["x"]
model = load_model(load_arrays(idx, "gs162_tilt2.npz"))
displacement = reconstruct(model, mesh, x)
positions = mesh["P"][None] + displacement
triangles = mesh["T"]
```

## Input and output

- `j156_input.npz` contains only x, a float32 array of shape (42, 448). Its rows contain features from internal optical flow and grayscale change relative to a pre-press internal reference. Reference slot 2 is zero-based. The first two samples are earlier unloaded frames. The action has 87 original internal frames, of which these 42 paired time steps constitute the entire published example. This replay starts at the feature level. It does not perform video decoding, synchronization or automatic detection of the reference frame.
- The network does not receive the contact region, camera pose, nominal stroke, fixture angles, external measurements, action ID or teacher mask. The evaluation schedule uses an existing segmented action and its synchronized time steps. The supplied network resets onset memory at the start of the sequence. Process the rows in order as a single sequence.
- `mesh.npz` is a byte-identical copy of the original numeric template. P is the rest position array (3,649 × 3), T is the zero-based triangular connectivity (7,232 × 3) and F is a Boolean mask selecting the 768 fixed vertices. All positions and displacements are expressed in the template material frame and in model millimetres.
- `j156_reference.npz` contains the archived student prediction from the first series in the original two-model web replay `play170_156.json`. That series is GS162. The second series is excluded. The signed int16 components have a step of 0.001 model mm. Multiply displacement_milli_mm by 0.001 to recover the rounded vectors. peak_vertex stores the index maximizing inward displacement along the rest normals, with −1 reserved for a nonpositive maximum. The stored peak_inward_mm values were rounded separately from the vectors. No external imagery or auxiliary geometry is packaged.
- The local reference and the replay agree on all 42 peak indices. At slot 25 the maximum inward displacement is 7.436162 at vertex 3255. The maximum absolute vector-component difference is 0.000506056 model mm. Quantization, batching and floating-point arithmetic affect this comparison. The script accepts component and peak differences below 0.0006 on the tested CPU path. This check tests numerical reproduction of a model output. It provides no measurement of absolute sensor accuracy.

## Model identity

The continuation uses a shared 179,532-parameter network with a geometry decoder. Four independent fold pairs are supplied. Each pair starts with its own GS145 parent after 32 epochs, followed by 16 epochs of training on the same training fold. Each GS162 archive includes the full trained state. No parent weights need to be added at replay time. The smaller parent arrays are supplied for provenance only. Loading them as the continuation network would omit the onset and fusion parameters.

| Fold | Evaluation unit | Held-out cylinder videos | Held-out cap actions before primary filtering |
|---|---|---:|---:|
| record0 | Whole video | 176 | 119 |
| record1 | Whole video | 176 | 135 |
| record2 | Whole video | 176 | 133 |
| tilt2 | Fixture tilt B75° | 0 | 67 |

The three recording folds cover the recording-holdout study. Action 156 was illustrated under the **tilt2** protocol, so this script uses only gs162_tilt2.npz for its reconstruction. It does not pool folds, rank weights or feed the record-fold prediction into the tilt model. The different splits reuse observations. The supplied example cannot establish performance on the full evaluation set.

## Provenance and checks

[The model index](index.json) records split membership, the original checkpoint SHA-256, parent linkage, template and example source identifiers, and hashes of the exported arrays. Original relative checkpoint names are traceability labels. The original serialized checkpoints remain in the project archive. No pickle or executable model objects are included.

During export, the local checkpoint bytes were matched to frozen training manifests and scoring records before restricted tensor loading. The tensors were transferred as float32 arrays without quantization. Each array was reopened with pickle disabled and checked against the original tensor for byte identity in C order, shape and dtype. File checksums and per-array checksums differ by design. Compare the former with the exported NPZ files, the latter with contiguous numerical data. The checks detect accidental modifications when the index is trusted.

[field.py](field.py) contains the archived onset, feature normalization, shared encoder and decoder functions with local file loading removed. [replay.py](replay.py) applies the same fixed mask and signed face-area safeguard as the batch evaluator. The safeguard controls local face reversal. It cannot guarantee that all surfaces are free of self-intersection.
