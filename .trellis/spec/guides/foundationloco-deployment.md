# Anakin deployment planning and implementation boundaries

## Repository layout

AnakinC is a Git parent with independent `anakin_sdk`, `anakin_mc`, `anakin_env`, and `unitree_mujoco`
submodule commits. Run builds/tests in the owning repository. Root build/launch scripts compose them.
Training code at `/home/zdyukino/workspace/AUSIM_mjlab_amp` is an upstream source, not an MC runtime dependency.

## Current conventions to preserve

- Native C++17/CMake and ROS 2 Humble; build/install/log products stay in each owning repository.
- SDK canonical29 names map by name; schema/revision locks are checked during consumer builds.
- Env owns mode/authority/actuation; MC owns per-policy observation/history/inference and target generation.
- A switch is confirmed through transaction/session/epoch/source state and actual SDK publication evidence.
  A discovery/ready message alone is not execution confirmation.
- `g1_sdk_pd_v1` already carries true SDK PD references. Preserve command semantics and legacy profiles.
- Use CodeGraph first only if an indexed repo has `.codegraph/`; otherwise normal source inspection is appropriate.
- Preserve the recorded dirty UI/training work. Do not stage or reset unrelated changes.

## Foundation-specific agreed boundaries

The deployment parent task's `research/decisions.md` owns product decisions and its
`research/observation-contract.md` owns the sourced observation/action description.
All MC third-party libraries are pinned source builds. Foundation uses direct torso IMU and Pinocchio FK.
Pelvis IMU and legacy policy behavior stay available. The downstream physical plant is retained.
Build/shape/representative alignment/chain evidence precede a user-owned manual acceptance handoff.
Large automatic benchmarks and stable full-speed walking are not this phase's completion gates.

## Before development / quality check

Read the active child PRD/design/implementation plan and the parent decision/evidence documents.
Honor the explicit dependency ordering, especially offline MC inference before whole-system integration.
Run checks appropriate to the owning subsystem and changed contracts; retain evidence and limitations.
Never claim that pending manual acceptance, source-only builds not yet performed, or hardware testing passed.
Do not change a task from Planning until a subsequent user message explicitly starts implementation.
