# Deliver an integrated inference chain for human acceptance

## Goal

Make the approved FoundationLoco deployment launchable through Anakin's normal entry and hand it to the user.

## Requirements

- R07.1: SDK, ENV, MC, simulator sensor asset, consumer revision locks, installed products and parent gitlinks
  describe one coherent deployment version. Source dependencies and model assets are reproducible.
- R07.2: A local MuJoCo run proves torso acquisition -> ENV/SDK state -> Pinocchio/666-input MC inference ->
  finite 29-action/PD reference -> ENV native command -> simulator receipt/feedback.
- R07.3: Provide exact build/launch commands, source/model provenance, representative logs and basic alignment
  evidence, control/switch instructions and a human acceptance checklist.
- R07.4: Record user manual acceptance as pending. Software delivery must not claim proven walking stability,
  full-speed capability, validated hardware behavior, or completed human approval.

## Acceptance criteria

- [x] Normal root build/launch works with the updated locked SDK and the existing downstream G1 scene plus corrected IMU.
- [x] A captured chain shows valid direct torso data, five FK points, 666 input, 29 finite actions/references,
  native SDK publication and simulator-side command receipt/feedback.
- [x] Representative mode/return and missing-torso failure checks support manual use; quality checks relevant
  to changed components pass and remaining limitations are recorded.
- [x] The user receives runnable instructions and manual check steps; acceptance status stays pending_user.

## Scope boundaries

No ten-minute stable run, full-envelope pass, 1000 samples, ten repeated switches or p99<20ms gate.
No robot power-on or remote publishing/pushing is authorized by this planning task.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
Delivery prerequisites: [modes](../11-08-foundationloco-mode-transitions/prd.md), [ui](../11-08-foundationloco-minimal-ui/prd.md).

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

Normal root build and real Foundation chain passed; see research/root-build-validation.json and runtime-chain-validation.json. Final SDK commit/consumer locks/parent gitlinks and their identity rebuild passed; see research/release-validation.json. Human standing/walking/CR7-return/visual quality stays pending_user.
