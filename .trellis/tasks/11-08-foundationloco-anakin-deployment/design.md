# FoundationLoco deployment design

## Boundaries and data flow

```mermaid
flowchart LR
  A[model_29999.pt and training contract] --> B[ONNX + contract + training URDF + manifest]
  B --> C[MC offline FK / 111x6 / 29-action core]
  D[Pinned MC source dependencies] --> C
  E[Existing downstream G1 plant] --> F[Pelvis lowstate + corrected torso secondary IMU]
  F --> G[ENV validated receive-time pairing]
  G --> H[Versioned SDK state]
  H --> I[Foundation MC runtime adapter]
  C --> I
  I --> J[29 canonical PD references]
  J --> K[ENV authority / transition / SDK writer]
  K --> E
  L[Existing control UI / shared controller] --> K
```

Training owns model export, observation/action meaning and training-derived kinematic geometry. MC owns pinned
native dependencies, Pinocchio FK, policy-specific histories/ONNX inference and targets. ENV owns input/mode/authority,
sample assembly and native output. SDK owns the versioned shared state/model/gain execution contract. Root Anakin
owns launch order and deployed submodule/version selection. The simulator supplies true torso sensing on its
retained physical plant; it does not supply MC with ground-truth link positions.

## Observation and action ownership

The authoritative sourced definition is [research/observation-contract.md](research/observation-contract.md).
Keep the six complete frames and raw prior action separate from ASAP grouped history and partial action spaces.
Pinocchio consumes absolute q and computes link origins in pelvis axes. Torso gyro/attitude are direct measurements,
not pelvis rotations or runtime kinematic substitutes. Embed normalization in ONNX once and enforce the saved
action semantics, including per-joint scaling and no added policy-action clip.

## Transport and failure contract

Keep the pelvis field and add torso data/validity/timing in a coordinated SDK schema upgrade. Official secondary
DDS messages have no source time/tick: pair by bounded reception times, preserving original stamps/ages and
distinguishing receive sequence from acquisition sequence. Default limits20ms/10ms are configurable.
New lowstate generation drives history; receiving/reusing a torso sample does not independently advance it.
Missing torso rejects/fails Foundation preparation finitely and faults Active Foundation even in loose sim settings.
Old policies retain pelvis semantics and can operate without torso. Do not silently change measurement source.

## Modes and gains

Foundation becomes the default locomotion destination, not an auto-armed launch state. Align/Hold use its 29-joint
stance and gains. Retain both old models, their per-model parameters, and existing startup/Direct transaction
scheduling. Use model-aware gain/profile selection throughout target production, especially source continuation
while another model is preparing. Preserve true SDK PD reference semantics and physical plant limits.

Foundation controller defaults are independently +/-2m/s on both translation axes and +/-1rad/s yaw.
Keep mode-specific configuration and legacy values. Foundation has no height term, so its UI controls are disabled.

## Build/version migration

Pinned native source dependencies are prepared at MC build time with validated caches and source provenance.
Use local dependency/link/runtime paths. Build SDK before consumers, align all message/schema constants and installed
revision checks, and update final ENV/MC SDK locks plus parent gitlinks. Keep old installed binaries from mixing
with new ROS layouts. No runtime dependency on the training source tree or ad-hoc dependency setup is permitted.

## Preserved plant and compatibility

Keep the existing downstream G1 physical parameters; correct the secondary sensor site without migrating masses,
joint centers, armature, torque caps or contacts. Training-derived URDF is the policy's explicit kinematic input
model. Compare it to training truth for exact offline alignment and report its known difference from the plant.
Existing UI/training dirty work is recorded and preserved. Roll back a coherent deployment set, not individual
incompatible binaries. No remote push or hardware run is part of the planning delivery.

## Acceptance tradeoff

The user prioritized a usable complete inference chain and manual acceptance over broad automatic qualification.
Representative independent alignment checks and one short runtime chain capture provide the software evidence.
Long-run walking, expanded speed limits and transition quality remain user-owned observations, with status pending.
Timing and numerical errors may be reported diagnostically; the superseded large quotas/p99 threshold are not gates.
