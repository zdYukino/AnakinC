# Task04 implementation handoff

SDK v4, direct torso reception/pairing, state assembly and the retained simulator
site correction are implemented and compiled. No commits or source revision lock
changes were made. The current SDK base remains
`0f405a08f9a97f74ba0744d2cae0ce0688f47193`; schema changes are explicitly dirty
source. [Transport/schema evidence](runtime-transport-validation.json) records
commands, source hashes, results and remaining integration checks.

## Public interface

`RobotStateFrame` appends `sensor_msgs/Imu torso_imu` plus reception sequence,
age, joint receive skew and both configured timing budgets. `VALID_TORSO_IMU` is
bit32. `RobotStateFrame`/`ControlTarget` and public `contract.hpp` agree on schema4
and `anakin.g1.canonical29.v4`; generated messages also expose `SCHEMA_ID`.
The original `imu` remains pelvis data.

Shared `anakin_sdk/torso_imu.hpp` provides `torso_imu_status(frame, held)` and
`torso_imu_detail(status)`. `held` is a consumer-local monotonic elapsed duration
since receiving the assembled frame. Positive configured wire budgets, direct
sensor frame `imu_in_torso`, reception sequence, finite/unit measurements and
subtraction-form age/skew checks are required. The helper does not replace outer
schema/session/epoch/state authorization.

## Production transport and assembly

`decode_torso_imu` consumes official HG `IMUState_`, converts quaternion wxyz once,
preserves local rad/s gyro and rejects malformed data. `NativeTransport` subscribes
to `rt/secondary_imu` and records original steady acquisition plus system receive
stamp. `TorsoTracker` caches valid or invalid receptions under the transport mutex;
its bad count is independent of generic lowstate corruption. The invalidation path
explicitly avoids ROS Quaternion's default identity becoming a synthetic valid
measurement after decoder failure.

`FeedbackTracker::observe_paired` freezes latest secondary data with each accepted
lowstate. Duplicate/old callbacks cannot refresh the snapshot. A genuine tick
rollback clears secondary cache before post-rollback pairing, retaining the
independent ENV generation/reception sequences and policy transaction semantics.
`append_torso_snapshot` recomputes age from original steady acquisition without
restamping. Both YAML guard fields default to20/10ms and remain optional for older
custom mode configs; provided values must be positive bounded integers.

`runtime.cpp` wires generic model-string seams for Foundation-specific manual
admission, finite Preparing timeout, producing-model loss, inference permission
and final selected policy writer checks. At task04 validation, Foundation enums
and routes are not registered, so these FSM guards are not claimed tested through
an active mode. Task05 owns the now-released `runtime.cpp` and must additionally
identify a Foundation Preparing destination from requested state/model even before
MC discovery allocates `request_`; `requested_` is already set on RequestPolicy.
Torso diagnostics expose source/frame/sequence/age/skew/budgets/invalid receptions;
task05 should add explicit constant mount metadata to the diagnostic values.

## Simulation and checks

Only `secondary_imu` placement changed in G1 XML: torso child of waist_pitch,
position `[-.03959,-.00224,.14792]`, identity local rotation. All robot physical
configuration, actuator limits, sensor order, first87 motor scalars and primary
IMU behavior were preserved. `unitree_mujoco/tests/torso_imu.py` compares baseline
XML semantics/compiled arrays and three nonzero waist angle/rate cases with
independent rigid-body rotation/gyro expectations. [Site evidence](torso-site-validation.json)
uses training environment MuJoCo3.16.0; it is an offline sensor check, not a claim
that the installed simulator's3.3.6 transport/closed loop has run.

SDK `./build.sh --jobs 2` and ENV `./build.sh --jobs 2 --test` succeeded, with25/25
offline checks. Existing launcher stub installation was updated to delegate to a
stub checker from the chosen MC install and reject missing/failing source-runtime
verification; real dependency closure remains MC-owned. `torso_imu_contracts`
tests decoder, immutable pairing, exact boundaries, consumer held age, rollback
and legacy isolation. Explicit `torso_imu_loopback_fixture` uses production
NativeTransport and official DDS messages on lo/domain227, with no LowCmd writes;
it is deliberately outside the offline label. It passed direct-data, freeze,
malformed isolation, recovery and original-time expiry checks (one measured
age2.263151ms/skew0.393017ms, secondary bad1/generic bad0).

Pending task05/chain validation: actual MC source-specific admission and direct
Frame-to-Foundation mapping, reachable missing/stale/Preparing/Active/final-writer
guards, policy switching and controlled simulator chain inference. Final SDK
commit, lock updates and whole-consumer rebuild remain a coordinated parent step.
