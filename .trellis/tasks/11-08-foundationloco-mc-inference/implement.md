# Implementation plan

## Dependencies and gate

Child 01 has produced a verified bundle. Core source work may use that fixed bundle and the agreed managed
dependency targets while child 02 compiles. Actual native validation requires the completed source dependencies.
Successful representative offline inference remains a hard sequencing gate for children 04-07.

## Ordered work

- [x] Add the Foundation sample/core boundary and bundle validation without changing legacy policy defaults.
- [x] Add Pinocchio named-joint/five-frame FK from absolute q.
- [x] Implement exact 111-frame fields, first-frame fill, independent six-frame history and last_action.
- [x] Load ONNX with embedded normalization and apply the 29 per-joint output conversion.
- [x] Extend an offline trace/fixture path and compare a few upstream representative cases.
- [x] Run relevant legacy MC checks and publish a concise offline-gate report before whole-system work.

## Validation during implementation

Use the source-built MC `./build.sh --test` and the new Foundation offline trace/reference command.
Record actual invoked commands and sample error arrays. Include invalid signature/contract and a repeated
sample admission case as appropriate to changed logic. Do not adopt the superseded large benchmark gates.

## Stop / rollback

If observation geometry/history/normalization differs, stop this gate and fix the specific contract path.
Do not alter the checkpoint, zero-fill history, add action clipping, or substitute downstream link poses.
Keep whole-system consumers on their existing deployment until this gate is recorded as passed.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
