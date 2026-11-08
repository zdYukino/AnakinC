# Export the FoundationLoco deployment bundle

## Goal

Give MC a repeatable, self-contained deployment artifact derived from the approved model_29999.pt.

## Requirements

- R01.1: Preserve the checkpoint actor, embedded observation normalization, 666-input/29-output
  float32 batch-one signature, profile, 50Hz period, and full observation/action contract.
- R01.2: Deliver ONNX, the companion contract JSON, training-matched kinematic URDF,
  an artifact/source manifest with checksums, and a few representative reference samples.
- R01.3: Preserve the ordered five pelvis-relative link origins and torso installation axes.
  The runtime package must not need the training checkout or simulator link poses.
- R01.4: Default pose, action scale, Kp/Kd, joint names, history/reset, and action_clip=null
  come from the saved contract. Deployment observation corruption is disabled.

## Acceptance criteria

- [x] A documented command regenerates the bundle from the approved checkpoint and verifies its identity.
- [x] Torch and exported ONNX produce compatible finite actions for representative identical inputs;
  record observed error and verify input/output names, types, and shapes.
- [x] A few neutral/nonzero-waist/moving-waist examples connect URDF FK to training MuJoCo truth;
  contract and source identity checks fail clearly for a mismatched artifact.
- [x] The bundle can be consumed outside the training repository, with no retraining or model substitution.

## Scope boundaries

No retraining, speed-capability certification, simulator dynamics migration, or large sample-count gate.
The saved checkpoint and representative outputs are evidence; human locomotion acceptance remains pending.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
No delivery prerequisite.

Confirmed product decisions and representative input/action details are owned by the parent research documents.
