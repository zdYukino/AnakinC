# Align MC FoundationLoco inference before whole-system integration

## Goal

Demonstrate correct native MC inference using the approved deployment bundle and representative recorded inputs.
This is the required gate before changes to the overall SDK/ENV/simulator runtime chain.

## Requirements

- R03.1: A separate FoundationLoco adapter consumes a 111-value frame and six-frame history, yielding 29 actions.
  Tensor signature, metadata, joint names and geometry identity are checked against the bundle.
- R03.2: Pinocchio computes the five ordered pelvis-relative link origins from absolute measured q.
  Observation fields, torso attitude/gyro, clipping, repeat-first reset and normalization match the contract.
- R03.3: Action conversion uses the checkpoint's per-joint defaults/scales and preserves raw last_action
  and action_clip=null. Legacy policy state and behavior remain independent.
- R03.4: Invalid/duplicate/waiting samples cannot advance policy history or emit stale targets.

## Acceptance criteria

- [x] The MC offline path loads the approved ONNX and produces finite 666-input/29-action/q_ref traces.
- [x] A few independent upstream examples verify fields, five FK origins, first-frame/history behavior,
  normalization and named action conversion; record numeric differences and diagnose mismatches.
- [x] A nonzero waist-angle and nonzero waist-speed case exposes pelvis-versus-torso mistakes.
- [x] Relevant existing ASAP offline checks still pass; record the MC gate result for downstream tasks.

## Scope boundaries

No SDK schema rollout, default-mode change, long walking run, full-envelope stability claim, 1000-case count
or p99 performance gate here. Downstream integration starts only after this core gate passes.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
Delivery prerequisites: [bundle](../11-08-foundationloco-export-bundle/prd.md), [deps](../11-08-foundationloco-mc-source-deps/prd.md).

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

The actual source-linked native numerical gate and independent artifact/constructor checks passed. See research/native-source-validation.json and final-independent-review.md. This is not a walking-quality result.
