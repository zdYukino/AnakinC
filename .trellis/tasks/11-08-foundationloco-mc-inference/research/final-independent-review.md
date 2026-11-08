# Final independent review — native FoundationLoco core

**Result: PASS for the native numerical gate. No blocking finding remains in the reviewed core.**
This supersedes the open findings in `initial-independent-review.md` without erasing that review history.
No source algorithm, SDK/ENV/simulator file or commit was changed during this final evidence review.

## Findings fixed

The initial review reproduced an approved-model identity gap: a different checkpoint declaration or
a valid same-signature/same-metadata ONNX with changed normalization weights could pass self-consistent
manifest validation. The applied correction adds the independent, version-controlled
`scripts/foundationloco.lock.json`, exact checkpoint and complete canonical-contract identity, and the
approved policy/contract/URDF/reference digests. The runtime hashes the exact ONNX bytes used to construct
the session and compares them with the compiled policy digest. Native sidecar and URDF byte checks remain.

The correction is present byte-for-byte in the actual tree. Standard empty/abc, padding/block-boundary,
incremental, actual-policy and changed-file SHA256 checks passed. The authoritative native report now
also records the previously failing same-metadata changed-weight case as rejected by the actual C++
constructor. Source-commit bookkeeping remains mutable without relaxing immutable artifact identity.

## Requirements and evidence

| Requirement | Review conclusion |
| --- | --- |
| R03.1 — separate 666→29 adapter and identity | Native ORT constructor/signature/metadata/compiled digest checks pass; independent release lock and eight asset/constructor negatives pass. |
| R03.2 — FK and exact observations | Pinocchio consumes all 29 absolute named q values with fixed pelvis root and returns the five original link origins; direct torso attitude/gyro, gravity-only offset, whole-frame clipping and six complete oldest-first frames match the upstream oracle. |
| R03.3 — action and private policy state | Original graph owns normalization once; previous action remains the policy's raw output; 29 saved defaults/scales produce q_ref without added action clipping or legacy-profile reuse. |
| R03.4 — invalid/duplicate/waiting behavior | Each of four frames passes four rejection/admission checks, with subsequent independent history/action comparisons; candidate temporal state commits only after success. Unchanged legacy waiting/startup/handover fixtures also pass. Runtime torso freshness and authority adaptation remains owned by the subsequent integration task. |

The four independent upstream samples cover neutral reset, nonzero waist, moving waist and tilted root.
All recorded error arrays were inspected programmatically against their reported maxima and tolerances;
the task copies are identical to the owner-executed native report/linkage evidence.

| Comparison | Worst absolute error |
| --- | ---: |
| Current measured observation fields | 2.384185791015625e-7 |
| Five FK link origins, meters | 2.2576050140443726e-8 |
| Previous raw action / history action values | 1.3969838619232178e-6 |
| Oldest-first history measurements | 2.384185791015625e-7 |
| Raw policy action | 1.817941665649414e-6 |
| Canonical q_ref, radians | 3.5119148833473446e-7 |
| Repeat-first-frame warmup | 5.960464477539063e-8 |

All eight negative cases pass: artifact checksum, native geometry bytes, approved contract, native sidecar,
approved checkpoint, approved policy, native compiled policy digest, and legacy graph signature. No large
sample, rollout, speed-envelope or performance acceptance gate was introduced. Recorded timing is diagnostic.

## Verification reviewed

- Actual native driver: `anakin_mc/build/foundation-source-gate/build/anakin_mc_foundation_trace`.
- Actual four-case report/trace: `anakin_mc/log/foundation-source-gate/summary.json` and
  `native.trace.jsonl`; copied report is `native-source-validation.json` in this directory.
- Actual linkage: `native-source-linkage.txt` resolves ORT and Pinocchio/URDF/Boost/console/XML libraries
  under MC `.deps/install`; no system Pinocchio or ORT substitution appears in the linkage report.
- `native-gate-build.cmake` preserves the owning session's actual focused source-gate build configuration.
  Its driver compiled sources predate the executable, and the reviewed source SHA256 values are recorded
  in `final-independent-review.json`.
- Python Ruff/syntax, generated/public header syntax and SHA256 helper `-Werror` checks already passed.
  Final corrected sources match the reviewed staging, so those unchanged checks were not repeated for quota.
- `legacy-native-tests.log` preserves the actual three passing unchanged fixtures at Nov 08 21:01 CST:
  `inference_wait_contracts`, `startup_mux_contracts`, `direct_policy_handover_contracts`.

## Findings not fixed / remaining boundaries

No further core defect was found. Automated source dependency management and installed packaging are still
task02 work; the focused gate uses the current source-built ORT bootstrap and managed Pinocchio components.
This review does not claim that the full normal build/install/launch flow has passed. SDK/ENV/simulator torso
transport, mode switching and whole-chain behavior belong to subsequent tasks. Manual locomotion acceptance
remains pending the user; hardware execution is outside this core task. Final commits/provenance refresh and
task archival remain with the main session's finish workflow.
