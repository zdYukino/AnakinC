# Direct torso IMU runtime implementation plan (research only)

Active task: `11-08-foundationloco-torso-imu`. No whole-system product files were
changed. This plan follows the child PRD/design/implementation plan, its context
manifest, the parent decisions/observation contract/evidence, and current source.
Implementation starts only after the source-built native MC core gate passes.

## 1. Small additive SDK v4 contract

Preserve `RobotStateFrame.imu` as primary pelvis feedback, including existing legacy
field/header behavior. Set shared SDK schema to `anakin.g1.canonical29.v4`, version 4.
Append these fields to RobotStateFrame (no second ROS topic or nested new message):

```text
uint32 VALID_TORSO_IMU=32
sensor_msgs/Imu torso_imu
uint64 torso_imu_receive_seq
uint64 torso_imu_age_ns
uint64 torso_joint_receive_skew_ns
uint64 torso_imu_max_age_ns
uint64 torso_joint_max_skew_ns
```

Unsigned nanoseconds make units and nonnegative intervals explicit and avoid float
NaN/duration normalization ambiguity. Age means elapsed steady time from original
ENV DDS callback reception until THIS ROS state is constructed. Skew is the absolute
difference between the paired lowstate and torso steady receive times. Budget fields
carry the actual loaded ENV configuration so MC does not silently hard-code 20/10ms.
Use `VALID_TORSO_IMU`, receive_seq>0, positive budgets, finite/unit sensor values and
age/skew bounds together; defaults/zeros without validity never represent a sensor.

`torso_imu.header.stamp` remains the original ENV system-clock reception stamp; it
does not change when a cached sample is paired or republished. It is NOT a sensor
hardware acquisition time. `torso_imu_receive_seq` is monotonic within env_instance
and increments for DDS receptions, not SDK hardware ticks or policy frames. Outer
session/env_instance/epoch/state_seq already identify the transaction and snapshot;
do not create a second transaction identity or compare torso seq to state_seq.

Add `SCHEMA_ID` message string constants if needed so Python fixtures can use
`Frame.SCHEMA_VERSION`/`Frame.SCHEMA_ID` rather than another v4 literal. Keep C++
contract.hpp constants and message constants consistent with a contract test.
ControlTarget.SCHEMA_VERSION also becomes 4. InferenceStatus fields already carry
the shared runtime version/id, although it has no SCHEMA_VERSION constant today.

## 2. Frame and mount provenance

Use canonical new sensor frame `imu_in_torso`; parent body `torso_link`. The training
mount is `pos=(-0.03959,-0.00224,0.14792)`, identity quaternion, evidenced by
training `third_party/mjlab/.../unitree_g1/xmls/g1.xml:187` and bundled kinematics URDF.
Move downstream `secondary_imu` into torso_link and adopt that mount. Keep its
existing sensor names/order, official DDS topic/type and all primary sensors intact.
Current downstream site is `g1_29dof.xml:208`, attached above the waist_pitch joint;
torso starts at :209. Preserve the first 87 q/dq/torque scalars consumed by bridge.
Do not change masses, joints, contacts, actuator properties or plant geometry.

`torso_imu.header.frame_id="imu_in_torso"`; orientation is local-to-world in ROS
xyzw storage, angular_velocity is rad/s in the site-local axes. Identity installation
rotation makes those axes torso-local, as required by the numerical core. The
gravity -0.01 pitch compensation remains a policy observation transform, not a
transport/mount correction or gyro correction. Document mount in SDK constants/docs
and simulator evidence; no per-packet mounting-pose field is needed for a fixed mount.
Do not rewrite outer/base/pelvis headers to this torso name or replace odometry origin.
Include `source=rt/secondary_imu`, mount, seq, age/skew/budgets and validity in torso
diagnostics/trace so a capture is reviewable. This is not real hardware calibration.

## 3. Reception, pairing and immutable lowstate generations

Current anchors: transport.hpp:31-59 owns channels/caches; transport.cpp:86-108 handles
lowstate; feedback.hpp:5-26 tracks NativeSample/generation; native_node.cpp:238-262
assembles feedback; runtime.cpp:68 ignores reused generations; :379 publishes only
new lowstate generations.

Add a small `TorsoReception` value object near feedback.hpp: Imu payload (including
original Header), steady acquired, uint64 receive_seq, valid flag. NativeSample gets
an optional paired TorsoReception at its END so existing aggregate initializers/tests
remain source-compatible. FeedbackTracker::observe can accept an optional fourth
torso parameter with default empty. Its ordinary tick/generation semantics stay intact.

NativeTransport adds a `ChannelSubscriber<IMUState_>` for `rt/secondary_imu`, its
latest TorsoReception, independent sequence/counter and `bad_torso_`. Decode finite
quat/gyro/acc and quaternion norm within .001 as primary decode does. Stamp once at
callback reception; update latest valid/invalid state while holding transport mutex.
An invalid latest packet invalidates torso availability until a later valid packet;
it must not quietly retain an old valid cache as if that bad packet were usable.
Close the channel in the destructor. Treat missing first packet as unavailable.

CRITICAL: do not increment generic `bad_` for malformed secondary data. NativeNode
:263-266 turns generic bad_ changes into malformed_transport_packet(), which faults
REAL/real-checks at runtime.cpp:74. That would make legacy ASAP depend on the optional
torso stream. Torso bad counters are local diagnostics; only Foundation guards fail.

On each accepted lowstate callback, take the latest torso reception under the SAME
transport mutex and freeze it into that NativeSample. The two receive times produce
a bounded approximate pair, not a same-hardware-tick claim. A ring/interpolator is
unnecessary for the approved latest-reception policy. On sdk_tick rollback, clear
old torso cache before freezing the pair, then use the next received torso for later
lowstate generations. Do not reset session/epoch or pretend the secondary payload
has a source tick; official IMUState contains only quat/gyro/acc/rpy/temperature.

The secondary callback never calls FeedbackTracker::observe. It cannot create a new
lowstate generation, Env state_seq, policy history or fresh joint sample. A torso
sample may validly appear in several new lowstate generations while age/skew pass.
Duplicated lowstate SDK ticks still do not create a generation. Re-reading the same
NativeSample cannot update a previously paired torso or its original receive stamp.

## 4. Configuration, publication and local actuation freshness

Add GuardConfig defaults `torso_imu_max_age{20ms}` and `torso_joint_max_skew{10ms}`.
Add YAML guard fields `torso_imu_max_age_ms` and `torso_joint_max_skew_ms` to both
sim.yaml/real.yaml, parser whitelist at config.cpp:399, bounded integer validation
like existing state_timeout (1..5000ms), and config tests. Optional parser defaults
preserve existing hand-authored ASAP configs; deployed YAML specifies both values.
The real-checks configuration already replaces guard config wholesale, so ensure the
two new values follow real checks while transport stays the selected loopback one.

RuntimeController::torso_valid(now) checks the immutable paired sample and evaluates
age from `now - paired.acquired`, skew from `feedback.acquired - paired.acquired`.
Reject future steady timestamps rather than unsigned-wrapping them. Generic
measured_valid()/actual_valid() continue to describe primary feedback for legacy.

In make_frame (runtime.cpp:331), clear torso validity first; copy paired payload and
receive_seq unchanged, set actual config budgets, recompute torso_imu_age_ns at this
call using current steady time, and set VALID_TORSO_IMU only when bounds and values
pass. No cached age or newly manufactured header stamp. make_frame only runs through
the existing new-generation take_frame gate. A later clock read is allowed to make a
previously acceptable pair expire; source state acquisition/target TTL remain unchanged.

## 5. Explicit Foundation entry / Preparing / Active rules

The current mode enum has only AsapLoco/AsapCr7. Foundation vocabulary/registration
is therefore a seam with child05: add the minimum Foundation state/model/input enum
and string registration needed to exercise guards without changing old/default
routes prematurely, or keep child04's FSM acceptance pending until child05 registers
it. Do not claim the source-specific FSM behavior was exercised while it is unreachable.

- Manual Foundation entry requires fresh primary data AND valid paired torso data
  even when sim.strict_deadlines=false. Reject/disable the action with a useful
  diagnostic while retaining Hold/current mode. Other requested models retain the
  old entry predicates. Use manual_entry_allowed/action_available (runtime.cpp:226).
- Preparing whose target is Foundation can await valid data, but cannot complete
  policy_ready while torso is missing/stale/invalid. It expires at configured
  policy_timeout (currently 5s), with an explicit torso/preparation diagnostic,
  independently of strict_deadlines. This covers automatic CR7 return when entry
  data is absent. No source/policy/FK fallback is introduced.
- Active Foundation with missing/stale/invalid paired torso sets feedback_fault and
  enters existing Fault behavior irrespective of strict_deadlines. Do NOT put this
  branch inside runtime.cpp:253's strict-deadlines condition. Keep emergency stop,
  release and damping available. Legacy modes do not inspect torso availability.
- At final SDK send admission (runtime.cpp:388-448), recheck torso freshness when the
  actual selected/handed-over reference model is foundationloco, so a target created
  earlier does not authorize a write after the 20ms sensor budget expires. Explicitly
  mark the failure; mere false from guarded_send would not necessarily fault sim.
- In make_frame, required-source failure removes Foundation inference permission;
  the state diagnostics/ENV Fault report remain explicit even if MC subsequently
  waits on a revoked/nonpolicy frame. Do not globally revoke ASAP on torso loss.

Existing status FAILED already becomes feedback_fault (runtime.cpp:108), and Fault
dispatch precedes completions/manual entry. Preserve those transaction checks and
the final SDK publication acknowledgment requirement for policy_ready.

## 6. MC source-specific admission

Keep generic session/epoch/state_seq/schema/execution checks. In inference_gate.hpp
after outer eligibility/contract checks but BEFORE last_state_sequence is advanced
or work executes, add a model-specific data-availability result/predicate. Existing
callers can default to available. This avoids treating a foreign/stale/disarmed frame
as a source failure and preserves waiting-with-no-policy-mutation guarantees.

For Foundation, require validity bit, receive_seq>0, expected canonical sensor frame,
finite/unit quaternion/local gyro, positive budgets, skew<=skew budget and:

```text
age_at_state <= max_age &&
max(0, now_mc_steady - state_received_mc_steady) <= max_age - age_at_state
```

Use subtraction-form comparison to avoid uint64 overflow. A newly received outer
state cannot refresh an old torso. No host wall-clock synchronization is assumed.
Original timestamps remain diagnostic reception evidence; the official DDS payload
does not support strict sensor-acquisition/transport-latency claims. ENV performs
the authoritative local sensor/target checks before physical publication.

RequiredDataUnavailable in Preparing performs no reset/observe/infer/post_step or
timeline advance and remains subject to ENV's finite preparation timeout. For an
otherwise eligible active Foundation frame, report fail explicitly before model
work. Also re-evaluate a retained latest frame's held age so it cannot be used merely
because the generic outer 40ms budget is longer than torso's 20ms. Inactive Foundation
prewarm failure remains isolated; ASAP continues to use pelvis imu and ignores these
fields. Frame->FoundationSample uses outer state_seq, not torso receive_seq.

## 7. Small meaningful validation, migration and rebuild

Extend existing pure runtime/config tests rather than invoking physical authority:

1. Decoder/pair tests: true local quat/gyro, nonfinite/unit rejection, original stamp,
   duplicate values as valid repeated receptions, lowstate-only generation advances,
   repeated torso seq across new lowstates, age/skew exact boundaries, rollback clear.
   Invalid secondary affects its own counter/validity and never generic bad_.
2. Runtime fixtures (runtime.cpp:58, :672 onward): leave old sample helpers without
   torso by default so legacy regressions prove independence. Add explicit Foundation
   fixtures for missing entry, valid Preparing->Active, bounded preparation failure,
   active stale/invalid Fault with sim.strict_deadlines=false, and no SDK policy write
   after expiry. Assert make_frame age increases from original steady acquisition and
   immutable nested stamp, not merely that a boolean matches implementation.
3. Config tests mode_config.cpp:261 and real-checks :439: 20/10 defaults, changed values,
   zero/noninteger/NaN rejection, and guard transfer under --real-checks.
4. MC gate tests: valid primary-only legacy frames still process; Foundation missing/
   aged/skewed data waits/fails without history or sequence advance; age19ms + hold2ms
   fails a 20ms budget; repeated torso seq with a new state_seq remains admissible.
5. A small simulator check uses nonzero waist_pitch and waist_pitch velocity, confirms
   secondary site parent/mount and transformed local gyro, preserves primary pelvis
   and motor sensor ordering. Record actual noise/cutoff; do not use downstream five
   link positions as the training-FK oracle or require a large benchmark.

Mechanical schema migration discovered by exact search:

- anakin_sdk/include/anakin_sdk/contract.hpp:11-12 and msg/RobotStateFrame.msg:2,
  msg/ControlTarget.msg:1 are actual v3 owners to upgrade.
- anakin_mc/tests/fast_switch_ros.py:72-73 and :121 hard-code version/id; use new SDK
  constants rather than replacing them with another duplicated literal.
- anakin_env/ui/src/core/demo.ts:62 has demo schema_version 3; update in the UI task.
- C++ tests largely already use anakin::schema_version/schema_id and need no literal
  rewrite. validity masks 3/7 are bitmasks, NOT schema versions. ENV mode YAML schema1,
  input schema2, gateway protocol v1, bundle manifest schema1 stay unchanged.
- Historical pd-reference-checkpoint.md v3 evidence stays historical. Update active
  SDK docs/contract.md and current standalone docs to state the Foundation exception
  to old 'simulation waits on gaps' / 'request timeout only strict guards' wording.

No new compiler or third-party library is required for torso transport: sensor_msgs
and builtin/geometry types are already SDK dependencies; Unitree IMUState is already
available in SDK2. Use existing C++17/ROS2 Humble native build path.

Rebuild SDK generated messages/type support/install FIRST, then both ENV and MC
against that exact selected SDK prefix, then simulator site asset/build as needed,
then offline consumer checks and a controlled sim capture. Do not run mixed v3/v4
message binaries. Existing source-built ORT/Pinocchio installations need no rebuild
just because the ROS message changed. Before final commits, same dirty SDK source
tree must be used to rebuild all consumers and explicitly recorded as dirty; HEAD
alone is not a source-content identity. After authorized final SDK commit, put its
actual hash in both anakin_sdk.revision locks, rebuild SDK/consumers, then publish
matching child commits and parent gitlinks. Do not create provisional commits to
make a development build pass while the batched commit review remains pending.
