# Implementation plan

## Prerequisites

No delivery dependency. Re-read the parent baseline and observation contract. Preserve the existing
training README, report and .archify edits. Obtain implementation approval before changing product code.

## Ordered work

- [x] Inspect the checkpoint's actor/normalizer and existing export path; choose a minimal packaging CLI.
- [x] Validate the saved contract and checkpoint digest before export; produce ONNX and companion metadata.
- [x] Generate the training-matched, named-joint URDF and record cross-format provenance.
- [x] Generate a few independent MuJoCo/Torch reference examples, including nonzero waist pitch and dq.
- [x] Add manifest/checksum validation and document export/copy/use commands.
- [x] Hand the immutable bundle and small error report to MC child 03.

## Validation to run during implementation

Use the new CLI's help/export/verify commands (their exact name is an implementation deliverable),
ONNX shape/metadata inspection, same-input Torch/ORT comparison, and representative MuJoCo/URDF checks.
Record actual commands, tool versions, values and limitations. No 1000-sample or benchmark quota.

## Rollback / stop points

Keep export output separate from source weights. Do not replace the checkpoint or alter a saved contract
to bypass validation. A real mismatch blocks the MC handoff and is reported with its source evidence.
