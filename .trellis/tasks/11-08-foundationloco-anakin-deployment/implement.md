# Ordered implementation and handoff plan

## Current state

Implementation authorized by the subsequent user instruction **开始实施**.
All children have reviewed PRD/design/implementation plans, curated context and explicit dependencies.
Export and source-dependency children are In Progress; the remaining gates follow their recorded dependencies.
The initial planning-validation.json is a historical planning-only audit, not current runtime evidence.

## Delivery ordering

```mermaid
flowchart LR
  T1[01 Export bundle] --> T3[03 MC offline inference gate]
  T2[02 MC source dependencies] --> T3
  T3 --> T4[04 Simulator / SDK / ENV torso IMU]
  T4 --> T5[05 Modes / parameters / transitions]
  T5 --> T6[06 Minimal UI]
  T5 --> T7[07 Anakin version / launch / handoff]
  T6 --> T7
```

01 and 02 have no product dependency on each other; this does not authorize concurrent implementation or automatically
start either task. 03 must produce basic correct native inference evidence before whole-system runtime updates04-07.
Parent owns requirement reconciliation and final integration review; implement the owning child rather than the umbrella.

## Gate checklist

- [x] After a subsequent implementation instruction, choose the first owning child and read its context/specs.
- [x] Verify the recorded source/checkpoint/dirty-work baseline, preserve unrelated changes, and select isolated branches
  or checkouts as appropriate for each actual repository. Do not reset or fold user work into deployment commits.
- [x] Complete01/02: immutable export bundle and truly source-built MC dependencies with provenance.
- [x] Complete03: small independent FK/observation/history/ONNX/action comparison; record the MC offline gate as passed.
- [x] Complete04: corrected torso sensor, upgraded shared state and bounded acquisition/failure path.
- [x] Complete05/06: agreed model/gain/input/transition/UI behavior with representative checks.
- [x] Complete07: consistent committed SDK identity, locks, installed products, child commits and parent gitlinks;
  capture torso-to-inference-to-native-command-to-simulator evidence.
- [x] Deliver commands, manifests, logs and a manual acceptance worksheet. Keep user acceptance pending until reported.

## Appropriate validation

Use the owning repositories' existing build/offline check commands and a few independent reference examples.
Validate only the changed contracts/behavior plus relevant existing regression checks; repeat broader checks only
when a failure/change warrants them. This plan does not reinstate 1000 samples, ten-minute walking, repeated-switch
quotas, full-envelope pass or p99<20ms as task completion gates.
Preserve required explicit torso failure, schema mismatch and authority behavior; low automated burden does not
authorize emitting stale or mismatched targets. Final standing/walking/transition-quality verification is manual.

## Handoff and rollback

The implementation report must distinguish proposed commands from actually executed commands and SDK publication
from simulator receipt. Describe current limits and any failed check honestly. Use the manual-acceptance document
as the user checklist and record runtime evidence beside the owning task when it exists.
Preserve the pre-change version set. If integration fails, return a coherent schema/SDK-lock/binary/config/gitlink
set without overwriting dirty source files, replacing the checkpoint or changing the common physical plant.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
