# FoundationLoco MC core review

Active task: `/home/zdyukino/workspace/AnakinC/.trellis/tasks/11-08-foundationloco-mc-inference`

Reviewed the owning PRD/design/implementation/check context, confirmed decisions and manual-acceptance
boundary, and all six newly introduced MC core/profile/fixture/CMake files. No product files changed.

## Finding requiring owner action

**Approved model identity is not enforced throughout preflight/native construction.**

- `scripts/generate_foundation_profile.py:63-128` checks artifact SHA256 against its local manifest,
  but does not check `manifest.checkpoint.sha256` against the approved checkpoint. It validates FK
  fingerprint formatting/internal agreement rather than the pinned training identity.
- `src/foundation_policy.cpp:50-82` checks exact compiled sidecar/URDF plus graph shape/types/metadata,
  but never uses generated `foundation_profile::kPolicySha256`. A graph with changed weights and
  the same shape and contract metadata is not rejected by this constructor.
- Reproduced in a temporary bundle copy: a checkpoint SHA of 64 zeroes still passes the stdlib
  validator. Changing the valid ONNX `obs_normalizer._mean` first value by +0.125, retaining shape
  and metadata and updating its manifest checksum, also passes. Changed graph passes ONNX checker;
  changed policy SHA is `15709d21ccc79ef1fd5dc38ae7dfaf1485a9af1be6c8317e8c98fbde93417643`.
- Recommendation: pin approved checkpoint/full contract identity in the generator and compare the
  actual model digest with the compiled expected policy digest during the native load preflight.
  Merely comparing it with the colocated manifest does not enforce the compiled model identity.
  This changes the artifact validation boundary, so it is reported to the owning implementer rather
  than introducing a new hashing dependency or launcher API during review.

## Numerical semantics reviewed

- `foundation_policy.cpp:121-139`: all 29 measured absolute q values mapped by joint name into fixed
  pelvis Pinocchio model; required BODY frames, pelvis inverse transform, original five-link order.
- `:115-120,126-139`: direct torso wxyz attitude/local gyro; gravity right-composes pitch -0.01;
  gyro scaled only by 0.25; q-minus-default, dq*0.25, command and raw previous action correctly placed.
- `:141-149`: finite check and clipping over all 111 fields; six whole frames, oldest first;
  first valid frame repeats six times. No zero warmup observations are returned.
- `:164-176,179-199`: private per-policy history/raw action; reset clears both; no extra action clip;
  original ONNX owns normalization; 29 per-joint default/scale target conversion.
- `:107-118,152-156,179-199`: duplicates/invalid values reject before temporal-state commit;
  ONNX errors/nonfinite action also leave history, previous action and accepted sequence unchanged.
  Pinocchio scratch q/data may be recomputed, but all named q are rewritten on the next sample.
- Freshness/authorization/waiting is explicitly owned by the future runtime adapter in the public
  header/design. This numeric core does not change SDK/ENV/default mode.

## Representative fixture adequacy

The four independent upstream examples cover nonzero waist angle, moving waist, torso-versus-pelvis
attitude/gyro, first-frame fill, subsequent history and private previous-action propagation. The native
trace additionally checks rejected zero sequence, zero quaternion, NaN gyro and replayed sequence.
The following oracle trace detects accidental history/action mutation in rejected calls. Wrong URDF,
sidecar contract and legacy graph signature are explicit negative cases. This is a proportionate
small gate; no large rollout or full-speed stability test was added. Saturated clipping is implemented
correctly by inspection but is not exercised by these physically representative upstream samples.

## Verification performed

- Stdlib profile validator `--check`: PASS against the copied MC bundle.
- Header generation into `/tmp/foundation-review/foundation_profile.hpp`: PASS.
- Python `py_compile` with cache redirected into `/tmp`: PASS for generator and reference comparator.
- Ruff check of both Python files: PASS; no lint edits required.
- `g++ -std=c++17 -fsyntax-only` on public and generated headers: PASS (only expected pragma-once
  warnings from compiling headers as translation units).
- Original ONNX inspected: IR8/opset18, float32 batch-one 666→29; only Div/Elu/Gemm/Sub operators.
- Full C++ source build and real source-built ORT/Pinocchio execution: pending the owner's build/driver.
- Manual locomotion and hardware acceptance: pending user, outside this numeric gate.

Review remains pending the identity correction and actual native/legacy checks. Do not mark R03 complete
on syntax/preflight evidence alone.
