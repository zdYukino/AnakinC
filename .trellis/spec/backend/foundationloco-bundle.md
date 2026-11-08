# FoundationLoco deployment bundle contract

## 1. Scope / Trigger

The upstream exporter adds a public command and a portable model/geometry boundary consumed by native MC.
The approved input is `model_29999.pt`, SHA256
`5044886b07eef35d1e2061dd2f9c17e48afea98581987ae14f56e6b70e542c8c`.
Implementation lives in `AUSIM_mjlab_amp/src/deployment/foundationloco.py` and its CLI wrapper.

## 2. Signatures

From the training repository:

```bash
.venv/bin/python scripts/export_foundationloco.py export --checkpoint model_29999.pt --output build/foundationloco
.venv/bin/python scripts/export_foundationloco.py verify --bundle build/foundationloco [--checkpoint model_29999.pt]
```

The native MC bundle is `anakin_mc/assets/models/g1/foundationloco`.
Its ONNX signature is `obs: float32[1,666] -> actions: float32[1,29]`, standard opset 18.
The companion contract is the exact canonical JSON stored under ONNX metadata key `g1_observation_contract`, plus LF.

Native numerical API (`anakin_mc/foundation_policy.hpp`): `FoundationPolicy(bundle_directory)`,
`reset()`, `observe(const FoundationSample&)`, `infer(const FoundationSample&)`, `last_state_sequence()`.
Sample fields are canonical absolute `joint_position/joint_velocity[29]`, torso quaternion wxyz[4],
local physical gyro[3], physical velocity command[3] and a positive increasing `state_sequence`.
Observation returns frame111/history666; inference additionally returns raw29 and double q_ref29.

## 3. Contracts

- `policy.onnx`: self-contained original actor with saved normalization embedded exactly once.
- `policy.observations.json`: full original checkpoint observation/action contract.
- `kinematics.urdf`: fixed-pelvis training-derived named-joint geometry, without meshes or dynamics.
- `reference_samples.json`: four representative MuJoCo/Torch measurements, frames, histories, actions and targets.
- `validation.json`: representative numerical results and explicit pending manual acceptance.
- `manifest.json`: schema 1, model_id `foundationloco`, checkpoint identity, signature, per-artifact SHA256,
  source commits/file digests, training kinematic fingerprint and export/options/command provenance.

Manifest `artifacts` entries use `{file, sha256}` for policy, contract, kinematics, reference and validation.
The compiled-training kinematic fingerprint and URDF-file SHA256 describe different objects; do not equate them.
The five ordered origins are wrists roll left/right, ankles pitch left/right, and waist roll, relative to pelvis.
Use absolute measured q for FK. Six frames are whole-frame, oldest-to-newest; first valid frame repeats six times.
The action scale/default/Kp/Kd are per joint, and `action_clip` is null.

The exporter does not train, update normalization statistics, or change the retained downstream simulator plant.
Verification needs NumPy/ONNX but no training checkpoint or geometry unless `--checkpoint` is explicitly supplied.
MC's own build/launch preflight is separately standard-library-only.

`scripts/foundationloco.lock.json` independently pins the approved checkpoint, canonical contract and stable artifact
bytes. Generated C++ constants do not trust a rewritten local manifest. Native construction hashes the very ONNX
buffer passed to ORT, and exact URDF/sidecar bytes; metadata/shape agreement alone cannot establish weight identity.
Native rejected samples must leave history, previous action and sequence unchanged. The SDK adapter separately owns
freshness, joint-name mapping and transaction authorization; the numerical core has no ROS/SDK dependency.

## 4. Validation & Error Matrix

| Condition | Required result |
| --- | --- |
| Wrong approved checkpoint digest | Reject before environment creation/export |
| Wrong artifact checksum or filename | Reject bundle consumption |
| Sidecar versus graph metadata mismatch | Reject contract |
| Wrong tensor type/count/static shape | Reject native signature |
| Altered URDF geometry with rewritten artifact checksum | Independent reference comparison rejects geometry |
| Actor/normalizer tensor changed by export/reference evaluation | Reject export |
| Nonfinite or inconsistent representative output/history | Reject comparison |
| Replaced policy/contract/URDF plus rewritten local manifest | Independent lock/native byte identity rejects |
| Invalid or non-increasing sample sequence, invalid quaternion or nonfinite input | Reject without state mutation |

New numerical checks compare independent training truth and copied URDF/ONNX behavior, not a second implementation
of the same C++ code. CLI failures are nonzero and identify the failed asset/contract condition.

## 5. Good / Base / Bad Cases

- Good: verify a copied bundle from an unrelated directory with the training assets absent.
- Base: neutral first frame, zero previous action and repeated initial history.
- Good: nonzero waist pitch and waist velocity distinguish torso data and rotated wrist FK from pelvis-only data.
- Bad: use the downstream plant's 9mm-different waist origin as the training-FK oracle.
- Bad: double-normalize observations or treat scaled joint targets as previous raw actions.

## 6. Tests Required

Existing `tests/test_foundationloco_deployment.py` has five focused tests for external-directory consumption,
checkpoint identity, artifact corruption, changed geometry after checksum rewrite, and graph/sidecar mismatch.
Representative export validation records Torch/ONNX, raw-frame and FK errors. Review also independently checks
graph initializers and torso local angular velocity using MuJoCo's site-velocity API.
Source-built ORT/Pinocchio execution is the separate MC core gate; these export results do not prove closed-loop walking.
MC's `foundation_sha256_identity`, `foundation_bundle_contract`, `foundation_reference_alignment` and
`foundation_sdk_adapter_contracts` cover native hashing, constructor/artifact rejection, independent numerical
references and the real SDK wrapper. SHA256 vectors include empty/abc and padding/block boundaries.

## 7. Wrong vs Correct

Wrong:

```text
FK(q - default_pose); history = zeros; normalize before already-normalized ONNX
```

Correct:

```text
FK(measured_absolute_q); repeat_first_valid_frame(6); feed raw scaled/clipped frame history to ONNX
```

After export-source commits, regenerate the manifest's source identity and re-verify the copied bundle.
Preserve stable policy/contract/URDF/reference bytes when only source bookkeeping changes.
