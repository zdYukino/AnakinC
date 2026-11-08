# Task 05 implementation and validation — 2026-11-08

Implementation is present directly in the owning repositories on the deployment feature branches.
No commits or task-status changes were made by this implementation agent. Final manual walking and
transition-quality acceptance remains with the user; no real robot was started.

## SDK

- Added `profiles/foundationloco.observations.json`, a byte-identical copy of the approved MC sidecar,
  and SDK-local `scripts/generate_foundation_profile.py` / generated
  `include/anakin_sdk/foundation_profile.hpp`. The stdlib generator locks the entire contract SHA256,
  exposes named defaults/action scales/Kp/Kd/timing and policy/checkpoint identities, and is checked
  by SDK configure. SDK build/install does not read MC source or require ORT/Pinocchio.
- Added public known-model/locomotion-model/gain-model compatibility helpers and
  `g1_deployment_v1`, mapping Foundation to its exported gains and ASAP models to their exact existing
  merged arrays. Both historical profile IDs and numeric arrays are retained.
- Added the torso mount quaternion constant beside the T4 parent/position constants, and documented
  the profile boundary in `anakin_sdk/docs/foundationloco.md`.
- SDK standalone build/install passed. Latest log:
  `anakin_sdk/log/build-20261108T133400-160482.log`.

## ENV

- Registered Foundation in State/PolicyModel/InputAction, string tables, validation and the seven
  business-state matrix. Normal sim/real config stays Disarmed on startup. Real permits Hold to either
  locomotion and Direct switches among the three policies through Preparing.
- R1+Down and CR7 completion now select Foundation; explicit ASAP Loco remains in web/API actions.
  CR7 return keeps velocity suppression and neutral-then-new-movement rearming.
- Align/Hold and their Preparing fallback use Foundation's locked 29-joint pose/gains. Policy writes
  select gains from the actual chosen target producer, including cached handovers. Foundation effort
  metadata uses the retained downstream XML actuator caps rather than training hip-roll limits.
- Gate binds SOURCE_CONTINUATION to `plan.before.producing_model`. Admission is phase-first:
  SOURCE_CONTINUATION requires that exact optional source; all other phases require the destination.
  An arbitrary known model, destination impersonating source, and absent source are rejected.
- Added configurable per-policy input profiles. Foundation defaults to independent vx/vy ±2m/s and
  yaw ±1rad/s with no planar clamp. Legacy scales remain unchanged. Foundation height actions are
  ignored by InputHub and unavailable in active/Preparing capability output. NativeNode selects the
  profile before poll and resynchronizes after tick before publishing the first changed-mode frame.
- Completed T4 runtime integration: direct torso is required for Foundation entry, Preparing times out
  even before MC discovery, active producing Foundation faults on loss, and final SDK admission
  rechecks direct torso age even when simulation `strict_deadlines=false`. Diagnostics include the
  SDK mount/source plus receive seq/age/skew/limits. No pelvis/FK/policy fallback.
- Added `docs/foundationloco.md`; adapted the existing config/input/standing/launcher fixtures while
  retaining explicit legacy policy/profile coverage. Did not edit the pre-existing UI work.
- Latest normal standalone build/install + offline tests: **26/26 passed**.
  Log: `anakin_env/log/build-20261108T133809-164680.log`.
- New `runtime_foundation_contracts` covers missing-torso rejection, undiscovered Preparing timeout,
  Hold startup profile, exact continuation producer admission, all29 gains, capability disabling,
  torso expiry during final write admission, and active loss with relaxed sim deadlines. Input mapper
  checks exact `{2,-2,-1}` full-stick axes, legacy ranges, disabled height and configurable limits.

## MC

- `Policy` delegates Foundation to the previously validated `FoundationPolicy` core, preserving that
  core's immutable asset lock, history, last-action, normalization and action mapping. The SDK adapter
  maps q/dq by name, converts direct torso xyzw to wxyz, passes unscaled physical commands and charges
  consumer-held time against the SDK torso age budget. It does not observe twice before inference.
- Node registers all three models, accepts startup for both locomotion policies, keeps existing 10
  observe + 10 interpolation callbacks and Direct transactions, and applies the ASAP upper-body
  override only to ASAP Loco. Foundation controls all29 joints and never reports motion_done.
- Existing legacy trace fields remain; new fields report direct torso source/frame/parent/status,
  seq/timing/q/gyro and the five latest pelvis-relative FK positions.
- Coordinated dependency-owner CMake link and `em_run.sh` installed bundle preflight/parameter seam;
  source dependency/CMake/RPATH/provenance ownership remained with task02. Added
  `docs/foundationloco-runtime.md` and `tests/foundation_adapter.cpp`.
- Latest normal source-only offline build/install: **8/8 passed**.
  Command: `ANAKIN_DEPS_OFFLINE=1 ./build.sh --jobs 2 --test`.
  Log: `anakin_mc/log/build-20261108T133736-163682.log`.
- New adapter fixture compares the actual SDK Policy wrapper against the existing numerical core,
  tests asymmetric joint permutation, direct torso versus deliberately different pelvis gyro,
  consumer age expiry, missing/mislabeled torso, duplicate/invalid sample non-mutation, and all29
  target ownership. Existing Foundation reference-alignment and legacy tests remain green.

## Review and handoff boundary

- `git diff --check` passed in SDK, ENV and MC. SDK generated-header `--check` passed.
- Independent runtime reviewer confirmed the SDK sidecar byte identity and unchanged legacy numeric
  gain arrays. Its exact-source Gate finding was fixed and covered by focused rejection cases before
  the final ENV pass. Full independent review is owned by the parent/check agent.
- No long-lived processes were started by task05; all build processes above completed. No live process
  handles remain. Initial MC link failure and stale fixture expectations were corrected before the
  final successful builds.
- Task07 owns real simulator chain capture and simulator lowcmd receipt trace. The reduced acceptance
  does not claim stable walking, ten-minute operation, full-speed envelope quality or hardware success.
  Requested lateral/yaw ranges exceed the checkpoint training envelope and remain user manual
  acceptance items, as already agreed.
