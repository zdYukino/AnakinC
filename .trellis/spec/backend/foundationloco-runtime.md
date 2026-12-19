# FoundationLoco runtime and handover

## 1. Scope / Trigger

SDK schema4, ENV input/authority/FSM, MC adapters and the downstream sensor asset form one release.
Use this contract when adding fields/models, changing transition logic or altering final SDK admission.
The exported numerical contract remains in [the bundle spec](foundationloco-bundle.md).

## 2. Signatures

```sh
./em_run.sh --sim --full --web-control --input web
./em_run.sh --sim --dry-run
ANAKIN_SIM_COMMAND_TRACE=/absolute/path/sim.jsonl ./em_run.sh --sim --full --web-control \
  --mc-ros-arg=-p --mc-ros-arg=trace_jsonl:=/absolute/path/mc.jsonl
```

SDK exposes `torso_imu_status(RobotStateFrame, std::chrono::nanoseconds held)` and generated
`foundation_profile::{default_positions,action_scales,kp,kd}`. Model/action/state ID is `foundationloco`.
ENV config owns `guards.torso_imu_max_age_ms`/`torso_joint_max_skew_ms`; input config owns
`motion.policy_overrides.foundationloco.velocity_axes` and `height_control: false`.

## 3. Contracts

- `anakin.g1.canonical29.v4` appends direct `torso_imu`, receive sequence, age/skew and configured budgets.
  Existing `imu` remains pelvis. Official `rt/secondary_imu` has no source tick/timestamp; nested Header is reception time.
- Freeze the torso pair when a new lowstate sample arrives. Secondary-only reception cannot refresh a frozen frame.
  Validate finite unit quaternion/gyro/acceleration, frame `imu_in_torso`, positive sequence and bounded age/skew.
  MC adds local frame-hold time to age. Rollback clears secondary cache; no fabricated hardware synchronization.
- Simulator secondary site is under `torso_link`, position `[-.03959,-.00224,.14792]`, identity mount quaternion.
  Preserve primary sensor, sensor order, mass/geometry/contact/actuator limits of the retained downstream robot.
- Foundation requires real direct torso data; reject entry, finite preparation failure and active/final-writer faults
  apply even with `sim.strict_deadlines=false`. Do not synthesize it from pelvis/FK or silently select another policy.
- SDK builds its own locked contract/header without reading MC. `g1_deployment_v1` chooses gains by the actual target
  producer: Foundation exported gains or exactly the old ASAP merged arrays. Old gain profile IDs remain.
- Align/Hold use Foundation pose/gains. Startup remains Disarmed. R1+Down selects Foundation; R1+Up selects CR7.
  CR7 completion requests Foundation, clears velocity and requires neutral/new movement before rearming.
- Hold to either locomotion uses 10 accepted observe callbacks plus 10 interpolation callbacks. Running switches use
  Preparing/Direct. Each policy owns history/previous raw actions; Foundation repeats its first frame six times.
- Gate admission is phase-first: SOURCE_CONTINUATION requires the exact optional previous producer bound from
  `plan.before.producing_model`; other phases require the requested destination. Use chosen target's model for gains.
- Foundation controls all29 joints; skip the legacy Loco upper-body override. Do not normalize twice or clip its raw
  actions. Its independent default velocity axes are forward±2, lateral±2m/s and yaw±1rad/s; no planar norm clamp.
  Select input profile before polling and resnapshot after mode changes; keep legacy scales and disable height in both
  backend capability output and direct InputHub application.
- UI uses backend action IDs/capabilities, displays current and requested state separately and waits for actual ACK.
  Preserve user-owned UI modifications. A click cannot assert Active.
- Successful SDK publication and simulator receipt are separate evidence. Optional simulator JSONL records the actual
  subscriber cache mapped into `mj_data.ctrl`; this does not prove physical actuator or hardware execution.

## 4. Validation & Error Matrix

| Condition | Result |
| --- | --- |
| Missing/invalid/stale/skewed torso on Foundation entry | Entry unavailable; no pelvis/FK/policy fallback |
| Foundation preparation has no discovered MC | Independent policy timeout still faults |
| Torso expires during final admission callback | Reject active write, release/fault, even in permissive sim |
| Malformed secondary with valid lowstate | Count separately; preserve legacy pelvis operation |
| Destination labels target SOURCE_CONTINUATION | Reject unless it is the exact bound prior producer |
| No bound producer but SOURCE_CONTINUATION arrives | Reject |
| MC emits nonfinite output | Fail transaction; ENV faults/revokes authority |
| Unsupported Foundation height action | Capability false and direct application ignored |
| Trace path invalid | Explicit trace startup failure; disabled tracing performs no sampling |

## 5. Good / Base / Bad Cases

- Base: Disarmed startup publishes feedback with no active motor writer.
- Good: Hold → Preparing → Foundation Active, raw666/29 finite output, model-correct SDK gains and matching native
  simulator receipt; source interruption faults and source recovery cannot auto-clear it.
- Good: nonzero waist motion distinguishes torso sensor from retained pelvis data and exercises all five FK origins.
- Bad: infer a stable walking/CR7-return pass from an unsupported robot that fell during Disarmed. Record the physical
  limitation and leave walking/switch-quality acceptance to the user.

## 6. Tests Required

Keep independent training/MC numerical references and artifact rejection checks. SDK profile consistency, ENV torso
pairing/real DDS fixture, finite undiscovered preparation timeout, source-continuation provenance, actual chosen gains,
per-axis input ranges/no-height and final-writer torso expiry require assertions. Verify MC named-joint adapter,
consumer-held age, per-policy history, startup/Direct handover and unchanged legacy numeric arrays.
UI typecheck/test/build plus live capability packets establish control wiring; DOM tests do not establish visual/WebGL
quality. A short actual downstream run must distinguish MC output, ENV SDK publication and simulator receipt.
No long stable walk/full-speed/repetition benchmark is implied by this task's reduced acceptance.

## 7. Wrong vs Correct

Wrong: `if (target.model != destination) check_source_model()` — destination can impersonate source continuation.

Correct: first inspect `target.phase`; source continuation requires a present exact bound producer, then destination
checks cover remaining phases. Use `chosen.model_id` for its gains and recheck direct torso before the actual SDK write.

Final release order is SDK commit → consumer revision locks/builds → consumer/simulator commits → parent gitlinks.
Record training export source commit/artifact identity. Human acceptance stays `pending_user` until the user reports it.
