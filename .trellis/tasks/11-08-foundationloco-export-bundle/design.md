# Deployment bundle design

Reuse the existing checkpoint validation and ONNX export behavior in g1_observations/runners.py.
Add a packaging CLI around that behavior rather than copying normalization or rebuilding a different actor.
Export-time tensor names must be recorded and agreed with the new MC adapter; the old ASAP-only tensor-name
assumptions must not determine an incorrect signature. Keep the artifact native CPU inference compatible.

Derive a kinematics-only URDF from the approved training model's compiled geometry. Use pelvis as the fixed
root, retain the 29 named revolute joints and required link/fixed frames, preserve origins/axes/zero references,
and avoid a dependency on visualization meshes. Store the MJCF/revision/contract-fingerprint derivation alongside
a distinct URDF checksum. A URDF hash does not equal the training compiled-kinematics fingerprint.

Bundle layout should separate the ONNX, contract, kinematic asset, manifest, and small reference data.
The manifest records checkpoint SHA256, training/mjlab/rsl_rl commits, artifact checksums, export options,
tensor signature, command configuration provenance, and the future MC destination.
Keep the full checkpoint out of the MC runtime bundle. Representative samples should include measured absolute
q/dq, both relevant attitude contexts, command, previous action, per-field frame values, history and output.

The retained deployment plant is intentionally different from the training geometry. Reference FK truth for this
child comes from the training asset. Do not rewrite either plant or checkpoint to hide a discrepancy.
