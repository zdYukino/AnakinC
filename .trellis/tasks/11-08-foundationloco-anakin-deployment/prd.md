# FoundationLoco deployment into Anakin

## Goal

Deploy the current mjlab AMP policy into anakin_mc, align the observation/action path, then integrate
FoundationLoco as Anakin's default locomotion choice and hand the complete inference chain to the user for acceptance.

## Background

Approved checkpoint: model_29999.pt, Unitree-G1-AMP-Flat / g1_sim2real_v2, 666 actor inputs and 29 actions at 50Hz.
Current MC has different hard-coded ASAP contracts; the existing Anakin state carries a pelvis IMU, while training
reads the torso IMU. The training and downstream G1 assets differ geometrically and physically.
See [confirmed decisions](research/decisions.md), [observation evidence](research/observation-contract.md),
[repository anchors](research/repository-evidence.md), [source build research](research/source-build.md),
and [recorded identities](research/baseline.json). These notes distinguish baseline facts from planned behavior.

## Confirmed requirements

- R01: Produce a repeatable ONNX/contract/training-URDF/provenance deployment bundle from the approved checkpoint.
  Preserve normalization, 111x6 history, 29-joint defaults/scales/PD parameters and action_clip=null.
- R02: Build ORT, Pinocchio and MC third-party/transitive libraries from pinned sources automatically inside MC.
  Cache and validate them; ROS/build tools remain prerequisites.
- R03: Use Pinocchio for the ordered five link-origin positions relative to pelvis from measured absolute q.
  Implement model-specific fields, history and action conversion, and pass a representative offline MC gate
  before changing the overall Anakin runtime chain.
- R04: Correct torso IMU output on the retained downstream G1, preserve pelvis output, add direct torso data
  through ENV/SDK and use it in Foundation. Bound receive-time pairing (initial 20ms age/10ms skew, configurable).
  Missing/stale torso data fails finitely; no silent fallback. Coordinate the SDK schema/revision migration.
- R05: Add foundationloco as default locomotion alongside both ASAP modes; Align/Hold use its pose/gains.
  R1+Down selects Foundation, R1+Up CR7, CR7 completion returns to Foundation with zero velocity/neutral rearming.
  Old Loco remains explicitly selectable. Retain existing 10+10 startup and Preparing/Direct transactions.
  Foundation velocity defaults are vx/vy independently +/-2m/s and yaw +/-1rad/s, configurable.
- R06: Add minimal selection/name/status UI support for the three modes and disable Foundation height controls.
  Preserve existing UI work and page structure.
- R07: Update whole-Anakin launch/version selection coherently, demonstrate the inference-to-simulator chain,
  and give the user commands, logs and manual acceptance steps.

## Acceptance criteria

- [x] A normal documented build prepares MC's source dependencies and uses the approved deployment artifacts. (R01, R02)
- [x] A few independent representative samples verify the key FK/torso/frame/history/normalization/action mappings;
  the native MC core produces finite 666-input/29-output traces before whole-system integration. (R01, R03)
- [x] The existing local MuJoCo chain carries valid direct torso data through ENV/SDK to MC and carries finite
  references through actual SDK publication to simulator reception/feedback. (R04, R05, R07)
- [x] Configuration and representative requests support the agreed default/legacy/CR7 routes, command scales,
  height availability and explicit torso failure behavior. Relevant changed-contract checks pass. (R04, R05, R06)
- [x] Exact build/launch/configuration commands, source/model identity and representative logs are delivered;
  walking and transition-quality acceptance is explicitly pending with the user. (R07)

## Scope boundaries

Implementation was authorized by the subsequent user instruction 开始实施. Implementation targets
software-chain availability plus human handoff. The user explicitly removed the proposed 1000-sample,
ten-minute stable-run, repeated-switch, full-envelope-performance and p99<20ms hard gates.
Runtime safety/authorization/freshness semantics remain functional requirements.
Robot power-on, retraining, automatic FK/pelvis fallback, strict-source-time DDS messages, UI redesign,
and replacing the downstream physical plant are outside scope.

## Acceptance ownership and known limits

The user owns final standing/walking/speed-envelope/switch-quality acceptance.
Requested lateral/yaw commands exceed the saved model's training envelope; report observed behavior without
lowering configuration or claiming certified stability. The policy's training-derived FK and retained downstream
plant are intentionally distinct; record the mismatch rather than changing the plant to pass.

## Delivery tasks

| Order | Child | Depends on | Repositories |
| --- | --- | --- | --- |
| 01 | [11-08-foundationloco-export-bundle](../11-08-foundationloco-export-bundle/prd.md) | None | AUSIM_mjlab_amp |
| 02 | [11-08-foundationloco-mc-source-deps](../11-08-foundationloco-mc-source-deps/prd.md) | None | anakin_mc |
| 03 | [11-08-foundationloco-mc-inference](../11-08-foundationloco-mc-inference/prd.md) | 01, 02 | anakin_mc |
| 04 | [11-08-foundationloco-torso-imu](../11-08-foundationloco-torso-imu/prd.md) | 03 | unitree_mujoco, anakin_sdk, anakin_env, anakin_mc |
| 05 | [11-08-foundationloco-mode-transitions](../11-08-foundationloco-mode-transitions/prd.md) | 04 | anakin_sdk, anakin_env, anakin_mc |
| 06 | [11-08-foundationloco-minimal-ui](../11-08-foundationloco-minimal-ui/prd.md) | 05 | anakin_env |
| 07 | [11-08-foundationloco-anakin-handoff](../11-08-foundationloco-anakin-handoff/prd.md) | 05, 06 | AnakinC, anakin_sdk, anakin_mc, anakin_env, unitree_mujoco |

Parent/child position is not a dependency engine. Each child's prerequisites are explicit in its PRD/implementation
plan and task metadata; the integration sequence is also described in [implement.md](implement.md).

## Planning convergence

User-owned scope, interface, control and acceptance decisions were confirmed in Q14 on 2026-11-08.
No blocking product question remains. Exact compatible source-dependency pins, CLI names and final schema field
layout are implementation details owned by the corresponding children; they must satisfy these fixed requirements.
Implementation is now authorized; individual task.json files track execution progress.
Manual acceptance remains pending_user until the user reports it.
