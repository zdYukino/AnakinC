# MC Foundation core implementation proposal

Task: `/home/zdyukino/workspace/AnakinC/.trellis/tasks/11-08-foundationloco-mc-inference`.
This proposal follows the owning PRD/design/implementation plan, both context manifests,
and their referenced parent/spec/manual-acceptance documents. No product code was edited.

## Small independent interface

Add `anakin_mc/include/anakin_mc/foundation_policy.hpp` and
`anakin_mc/src/foundation_policy.cpp`. The public header includes only standard C++
containers and strings; it does not require the forthcoming SDK torso fields. Use a
pimpl so ROS/offline clients do not include the substantial Pinocchio implementation.

`FoundationSample` contains canonical named-order arrays `q[29]`, `dq[29]`, explicit
`torso_quaternion_wxyz[4]`, `torso_angular_velocity_local[3]`, `velocity_command[3]`, and
positive `state_sequence`. An adapter supplies authorized, fresh, session/epoch-matched
samples; the numerical core does not invent transaction authority or source timestamps.
The sequence is monotonic since reset. Invalid or duplicate sequences fail before any
history/action mutation. Reset clears its history, own last action and sequence only.

`FoundationResult` returns the 111-value current frame, 666-value network input,
29 raw actions and 29 absolute q references. `observe(sample)` supports inactive
prewarm/startup, advancing only this core's history while retaining its own last action.
`infer(sample)` validates/builds candidate history, runs ORT, checks finite output,
then commits history and raw action atomically. No output clipping or post-step timeline
is needed in the numerical core. ROS transition interpolation remains outside it.

## Profile and bundle parsing without another dependency

Exporter confirmed `obs` -> `actions`, float32 [1,666] -> [1,29]. ONNX metadata key
is `g1_observation_contract`; its value is `contract_json`, Python json.dumps with
sort_keys=True, ensure_ascii=False and allow_nan=False. The sidecar contains the exact
same string plus one LF. Manifest schema 1 has artifacts policy/contract/kinematics/
reference, each with file and sha256, plus signature, checkpoint and kinematics identities.

Add `scripts/generate_foundation_profile.py`, using only Python standard library JSON
and hashlib at configure time. Validate artifact names/paths/hashes, exact expected
contract profile/fields/history/IMU conventions/action_clip and dimensionality; require
all 29 unique canonical joint/action names, all 5 ordered frames, finite default/scale/
Kp/Kd values, 0.02s period, and a manifest training-FK fingerprint consistent with the
contract. Do not equate the URDF file SHA with the compiled-training FK fingerprint.
Generate `foundation_profile.hpp` with those immutable arrays, canonical contract string,
tensor names, identities, offsets, and the exact small URDF source string. This avoids a runtime JSON library and makes the
saved checkpoint's contract authoritative instead of duplicating its constants by hand.

At startup, ORT checks exactly one float input/output, names and fixed shapes, and exact
contract metadata equality to the generated string. Before passing any runtime-selected
URDF path to Pinocchio, read its bytes and require exact equality to the generated
approved URDF string. This protects geometry identity even when the bundle directory is
overridden, without introducing a JSON or hashing library. Reuse the Python validator in the
offline wrapper and later installed-launch preflight to validate manifest/URDF/policy
bytes. Do not parse JSON or hash files in the 50Hz path. Standalone native core validates
the graph signature/contract and URDF bytes; full artifact SHA validation is the build/launch preflight.

## FK and observation implementation

Load bundled `kinematics.urdf` once using fixed-base Pinocchio. Require pelvis root,
29 scalar revolute joints and explicit named mapping to idx_q; do not assume Pinocchio
orders joints like SDK. Resolve the 5 BODY frames once. Compute forwardKinematics and
updateFramePlacements on absolute q, then concatenate body-origin translations in pelvis
axes. No downstream plant geometry, floating-base translation or simulator link truth is
an input. Validate separately against the exporter's training-MuJoCo oracle.

Gravity quaternion is normalize(q_world_torso * q_euler_xyz(0,-0.01,0)); inverse-rotate
[0,0,-1]. Gyro receives no compensation. Assemble command, gyro*.25, gravity,
q-default, dq*.25, 5 FK origins and own previous raw action. Clip the entire 111 frame
to [-100,100], stack six complete frames oldest-to-newest, and repeat the first frame
six times after reset. Supply this pre-normalized input to the graph, whose checkpoint
normalization is already embedded once. Convert action by each saved scale/default;
match upstream float32 evaluation where needed rather than reusing ASAP's .25 constant.

## Offline target, tests and future runtime integration

Add independent `anakin_foundation_policy` static target linking managed
onnxruntime::onnxruntime and pinocchio::pinocchio. Dependency agent owns source-resolution,
dependency targets and RPATH sections; coordinate before editing CMake target/test blocks.
Do not link this target into the ROS node until the core gate is recorded passed.

Add `tests/foundation_trace.cpp` and `tests/foundation_reference.py`. Standard-library
Python reads reference_samples.json and emits numeric fixture rows for the driver, so
the C++ driver needs no JSON parser. Trace frame/FK/history/raw/q_ref in reusable output.
Compare the actual few upstream references, including rotated/moving waist and reset,
and add duplicate/invalid-sample admission evidence proving rejected samples did not
change the next accepted history. Existing MC waiting/startup/handover tests are relevant
legacy regressions. Do not introduce superseded large sample counts, long walking runs
or new performance gates. Record actual numerical error arrays in the child gate report.

After core gate and torso SDK rollout, make `Policy` delegate foundation calls to this
class through a Frame -> FoundationSample adapter while preserving legacy code paths.
Foundation controls all 29 joints; uncontrolled-reference application is a no-op. In
node.cpp, the old startup `upper_override_indices()` mux at lines 276-278 must remain
ASAP-only: applying it to Foundation would erase its trained upper-body actions. Keep
the agreed warmup and canonical-position interpolation, but interpolate Foundation's
full q_ref after its own action conversion. Prewarm failures remain isolated per policy,
and torso/model-specific admission stays above the numerical core.
