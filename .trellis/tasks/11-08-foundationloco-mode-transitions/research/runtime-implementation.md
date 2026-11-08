# Foundation default mode integration — concrete task05 plan

Research only, task `11-08-foundationloco-mode-transitions`; no product edits made.
Read the child PRD/design/implementation plan and context references, current
SDK/ENV/MC sources, the verified bundle/lock, and existing UI control/config paths.
Native core gate has passed independently (4 references, 8 negative cases, legacy
checks). Task04's schema/transport/runtime edits are in progress and must be kept.

## Ownership and integration order

1. SDK owner adds self-contained Foundation profile data and a model-aware shared
   gain profile. Coordinate with task04 before changing contract.hpp, which it owns
   for v4; do not overwrite its torso_imu.hpp/messages/schema additions.
2. ENV owner extends mode registration/config/input profiles/standing/default return,
   reusing task04 torso guards. Its live-edited runtime/config files require a handoff
   snapshot, not copying an older file over task04 work.
3. MC owner adds Frame->FoundationPolicy delegation and three-policy node registry,
   plus source-specific gate/trace integration. Reuse the passed numerical core.
4. Dependency/CMake owner (/root/mc_contract) adds the ONE link from anakin_policy to
   anakin_foundation_policy and coordinates installed launcher parameter/preflight.
   Do not modify managed source resolution, dependency target definitions or RPATH.
5. UI owner needs no App.tsx change for selecting/displaying the new mode. Preserve
   existing dirty App.tsx/core/format.ts/zh locale/format test edits.

## SDK metadata: independent of the MC runtime/repository

Add `include/anakin_sdk/foundation_profile.hpp`, generated from the approved sidecar
using a small standard-library Python generator and either an SDK-local contract
copy (`profiles/foundationloco.observations.json`) or a committed generated header
with an explicit regeneration/check command. Prefer the SDK-local contract copy so
an independent SDK checkout can regenerate/check its own header. Its immutable
source file digest is
`914ac399bcb7cfb1d12898289e323bbd291eeae89821616a154c3ef9c3192433`;
canonical JSON digest is
`66242f529529b4fee4d999be0dc166d4d384d2331f0e931bf149d16b85fdd6d6`.
Checkpoint digest is 5044886b07eef35d1e2061dd2f9c17e48afea98581987ae14f56e6b70e542c8c.
These identities are also in MC scripts/foundationloco.lock.json. SDK build/install
must never read a sibling MC directory or link ORT/Pinocchio.

Header exposes canonical29 names, default position, action scale, Kp/Kd, control_dt
and the source identity. The generator validates exact names/dimensions, finite data
and the saved digest; do not transcribe the 29 arrays manually. Add a cross-repo
verification at development/test time against the actual MC bundle, not a runtime
SDK->MC path dependency. Install the SDK-local source/generator if regeneration is
documented for installed consumers; otherwise commit/check the generated header.

Register public model constants/helpers and a new unified
`deployment_gain_profile = "g1_deployment_v1"` (final spelling can follow SDK style):

- foundationloco -> exported Foundation Kp/Kd and Foundation default pose.
- asap_loco -> EXACT existing merged loco Kp/Kd.
- asap_cr7 -> EXACT existing merged mimic Kp/Kd.
- legacy_gain_profile and merged_gain_profile keep their existing IDs/numerics and
  continue to reject unsupported model/profile combinations.

Smallest change is extending simulation_profile.hpp's existing gains lookup to the
new profile/model while retaining its public signature, with an updated comment
explaining deployment use. Avoid moving the large existing numerical arrays during
this behavior change. Add known_policy_model/is_locomotion_model and model/profile
compatibility helpers where appropriate, rather than repeating binary ternaries.
Keep g1_sdk_pd_v1 + PD_REFERENCE unchanged. Generic execution-contract recognition
can accept the new profile, but request validation must also reject a target model
whose selected profile cannot supply gains.

## Unified profile selection must follow the actual producer

Production ENV currently hardcodes merged_gain_profile in runtime.cpp start_policy,
Gate::begin, make_frame, and encode_policy_pd. Switch those production paths together
to the unified deployment profile, so source, transition and target frames share one
profile family during a handover. Old explicit callers/profiles remain supported.

For actual SDK writes, keep selecting model from the chosen target's model_id
(runtime.cpp send currently does this). The unified lookup must use THAT producer,
not request_->target_model or requested_state. This covers handover_target_ and any
SOURCE_CONTINUATION phase; e.g. a pending Foundation destination must not cause an
old ASAP source reference to be written with Foundation gains. Align/Hold choose
Foundation model/gains explicitly because they have no policy target object.

Gate currently admits only asap_loco as a continuation source (gate.cpp:80). Prefer
an optional exact expected source-model parameter captured from the transition's
before.producing_model in production, retaining the old default for legacy callers.
Allow a different model only when it matches that source and phase is not TARGET_ACTIVE.
At minimum, broaden recognized locomotion models and enforce the actual source in
Runtime; do not accept any arbitrary known model just because continuation is true.
TARGET_ACTIVE still must equal the requested destination. Gains then resolve by
the validated producing model. No new cross-model action interpolation is introduced.

simulation_effort_caps (actuation_limits.hpp:71) also needs a Foundation registration
where referenced. Derive it from the retained downstream physical plant (existing
arms 25/25/25/25 and wrists10/5/5 etc), not larger training actuator limits. Preserve
ASAP's old per-model caps and all actual plant limits. This is metadata registration,
not changing the MuJoCo actuators or imposing mechanical-position clipping on PD q_v.

## ENV registration, stance and routes

Files: config.hpp (State/PolicyModel/InputAction), config.cpp (string tables, policy
validation, policy-destination checks, business_states array, states whitelist),
input/input.cpp (input_event), runtime.cpp (wire_mode, startup/defaults/return),
control.hpp (stand_pose), config/sim.yaml, real.yaml and inputs.yaml.

Add FoundationLoco to all three enums and maps; business state count becomes seven.
Replace binary `AsapLoco ? AsapLoco : AsapCr7` validation with a model mapping valid
for all registered policy states. Current transition parser has old two-model checks
at config.cpp:253/257; include Foundation there so Preparing cannot be bypassed.
Use policy helpers to prevent the same assumption from recurring.

Initial state remains Disarmed. Real routes become:

- Hold -> Foundation or old ASAP Loco, via Preparing/startup.
- Foundation <-> old ASAP Loco, via Preparing/Direct.
- Either locomotion -> CR7 and CR7 -> either locomotion, via Preparing/Direct.
- CR7 motion_done -> Foundation via Preparing.
- Existing disarm/damping/fault/clear-fault rules include Foundation and otherwise
  keep their semantics. Sim retains its broader explicit-request rules with the
  added mode. Do not introduce auto-arm or an automatic old-policy fallback.

stand_pose() becomes the exported Foundation default array, consumed by both native
Runtime Align/Hold and LocalControl helper. Change Align/Hold gain model selection
to Foundation too; a new pose with old stiffness would not satisfy the requirement.
Do not change policy.cpp defaults()/loco_pose()/mimic_init() or legacy action mapping.

Hold->either locomotion selects g1_startup_v1; other policy switches use g1_direct_v1.
R1+Down maps to Foundation, R1+Up remains CR7. Keep old asap_loco web/API action so it
remains explicitly selectable. No new physical button assignment is required by the
confirmed user decision. CR7 automatic return inhibition and neutral-stick rearming
currently name AsapLoco in runtime.cpp; point them to Foundation. Its initial returned
command is zero and stick must be neutral before fresh nonzero motion is accepted.

## Mode-scoped input ranges and height controls

Current InputHub::view (input/input.cpp:131) already converts normalized source axes
to physical velocity using one global InputConfig::velocity_axes. Runtime receives
that physical InputSnapshot. Do NOT change global .5/.5/1 scales to 2/2/1, or multiply
Frame velocities by a guessed ratio; both would change legacy behavior and make
input/config views disagree.

Small extension:

- Add MotionProfile {velocity_axes[3], height_control} and an optional per-model map
  in InputConfig, keeping old velocity_axes and height settings as legacy defaults.
- Add `motion.policy_overrides.foundationloco` YAML with velocity_axes
  forward={left_y,+2}, lateral={left_x,-2}, yaw={right_x,-1}, height_control=false.
  Other model overrides may be allowed for a genuinely per-mode configuration;
  unspecified ASAP profiles inherit the original global settings. Foundation's
  built-in fallback is the approved 2/2/1 profile, so an old config doesn't silently
  lower the new mode to .5/.5/1. Validate nonzero finite signed scales as today.
- Add InputHub::select_policy_model(optional<PolicyModel>) under its own mutex.
  Its view/snapshot use the selected profile; apply() ignores height actions when
  that profile forbids them. It must not mutate stored height on a disabled physical
  D-pad event. MotionToggle/stop/source arbitration continue unchanged.
- NativeNode chooses the selected requested policy before input poll, calls tick,
  then synchronizes profile again from the resulting state and takes a fresh
  input snapshot for take_frame. This ensures the first new transaction frame has
  its actual target's physical ranges, rather than one cycle of the old scales.
  InputHub selection stays after/before serial runtime calls, not inside callbacks
  holding its own mutex. Preserve existing lock order and input thread ownership.
- Runtime::action_available returns false for HeightUp/HeightDown in Foundation or
  Preparing-to-Foundation, so ENV action diagnostics disable the web buttons. This
  complements physical InputHub enforcement; disabling the GUI alone is insufficient.
- Extend input_config_yaml serialization to include loaded profile overrides; raw
  primary-axis signs/deadzone/source arming remain unchanged.

Inputs can reach (+/-2,+/-2) simultaneously on distinct normalized axes. Add no
planar-vector norm clamp. Existing VirtualJoy has a circular stick UI, but web/API
axis packets [1,1] remain independently valid; do not add another algorithmic clamp.
Foundation adapter consumes only vx/vy/yaw, not command_base_height or stand flag.
Legacy profiles keep height support and old command scales. Changes in profile alone
must not auto-enable motion or erase the existing CR7 return-neutral latch.

## MC delegation and startup correctness

Files: policy.hpp/policy.cpp, node.cpp, inference_gate.hpp and trace/test helpers.
Add a FoundationPolicy member in Policy and branch before the existing legacy model
constructor logic. Bundle parameter is a DIRECTORY, not an ONNX filename; node can
declare `foundation_bundle` alongside existing loco_model/mimic_model. Construct all
three registered policies explicitly. The two legacy ORT/signature/history branches
remain byte-for-byte where practical.

Frame adapter validates schema, named q/dq mapping and the shared SDK torso status,
then supplies canonical absolute q/dq, explicit torso wxyz/local gyro, physical
vx/vy/yaw and outer state_seq to FoundationSample. It never uses primary pelvis IMU,
torso receive_seq as policy frame ID, or q-default as FK input. Reuse task04 admission
and local receive-hold accounting. The public torso fields are already agreed:
torso_imu, torso_imu_receive_seq, torso_imu_age_ns, torso_joint_receive_skew_ns,
torso_imu_max_age_ns, torso_joint_max_skew_ns, validity flag32.

Policy::reset/observe/infer delegate directly to Foundation's independent core.
Do not call common observe() before Foundation infer(), which already constructs and
commits one observation; that would double-advance history. Convert its returned
666 history/29 raw action/29 q_ref into existing Result. controlled_ is true for all
29 joints; apply_uncontrolled_reference is a no-op. post_step does not invent a motion
completion or replace last_action with q_ref. Foundation's own first-frame repeat,
normalization-once and no-action-clip behavior remains in the passed core.

Node request validation accepts g1_startup_v1 for either locomotion, Direct for all
registered policies, and keeps historical named/quick-return aliases explicit if
still supported. For Hold startup: ten accepted observe callbacks, then existing
ten-callback StartupTimeline interpolation of full canonical q_ref. CRITICAL:
node.cpp:276's upper_override_indices() mux is ASAP-only. Applying it to Foundation
would erase 15 trained upper-body references. Direct changes do not gain a new
interpolation algorithm; inactive prewarm/history failure remains model-local.

The production node currently emits target model directly; old TransitionTimeline
trace helpers do not prove a source-continuation runtime path exists. Preserve their
legacy math and separately test model-aware producer/gain admission. Do not revive
an abandoned transition algorithm solely to exercise a phase label.

Extend enabled JSONL trace for Foundation with original torso quat/gyro/frame/receive
seq, age/skew/budgets plus five FK origins. The latter can be sliced from the final
111 values of result.observation at offsets67:82, avoiding a new Result API solely
for diagnostics. Keep observation/raw_action/policy_q_ref/mux_goal/published_q_ref
separate so startup interpolation never appears to be the model's raw action.

Launcher seam: MC em_run.sh currently validates source dependencies and passes only
loco/mimic paths (:56-63). Coordinate a small new foundation bundle default from
selected installed assets, full stdlib bundle preflight, and `foundation_bundle:=...`
parameter. Use installed checker/lock and ANAKIN_ASSETS / an explicit bundle override;
never a compiled developer absolute asset path or the training checkout at runtime.
Dependency owner adds anakin_policy -> anakin_foundation_policy target link after its
definition, with existing managed-runtime helpers for final executables. Do not
rebuild/change numerical dependency flags for this integration.

## Minimal UI evidence

No model allowlist exists in gateway/control.py: action is an allowed string <=32
characters. ros_adapter.py:145 builds availability from ENV diagnostic action.* keys;
:179 enforces those keys. native_node.cpp:187 exports every configured web action.
WebControl.tsx:12 iterates Object.keys(control.actions), calls t(action), and renders
availability-disabled buttons. It also translates control.state dynamically. Thus
adding foundationloco to ENV web.actions + locale immediately adds selection and
state display, with no App.tsx edit or gateway protocol change.

Task06 can add the zh locale key, an input/config-dynamic test, and update demo schema
v4 as appropriate. Keep source header/error codes machine-readable. Height buttons
will already disable from ENV availability; hiding/marking the retained numeric
height readout, if desired, belongs in WebControl.tsx, not dirty App.tsx. The inputs
configuration viewer currently decodes only base motion.velocity_axes; displaying
per-mode override details would need core/inputs.ts and its panel, but is not needed
for the dynamic new mode action itself. Do not present old base scales as effective
Foundation limits in any new copy.

## Focused acceptance and test updates

- SDK profile test compares all exported defaults/Kp/Kd with its pinned source and
  confirms both old gain profile IDs and old per-model merged numbers unchanged.
- ENV config/state tests cover 7 business states, registered model matching,
  Hold->both locos startup, explicit old-loco selection, Direct routes and CR7 return
  to Foundation. Existing expected state/action counts must change only where the
  new state/action actually adds one; do not mass-change numeric constants.
- Input tests use full independent axes to assert physical (2,-2,-1) vs legacy
  (.5,-.5,-1), a configurable changed Foundation limit, no planar clamp, no disabled
  height mutation, and motion enable/neutral latch behavior.
- Producer/gain test negotiates unified profile, then supplies a valid source
  continuation/handover from each relevant model and checks actual SDK command Kp/Kd
  using its producing model, not pending destination. Existing old profile callers
  remain valid and unchanged; wrong producer still rejects.
- Native MC tests compare the delegated Foundation Frame adapter to the passed
  direct core on the same four samples; preserve old signature/numerical tests.
  Startup test asserts Foundation all29 q_ref survives upper-body mux and only
  published_q_ref is interpolated; ten warmup callbacks never inject source action.
- Small sim capture confirms requested/acknowledged model, unified gain profile,
  actual SDK publication and CR7 speed-zero return where feasible. Do not replace
  pending user walking quality with a long-run/repetition gate.

Keep SDK/ENV/MC v4/revision rebuilds coordinated with task04 and final commit locks.
No commits or task-status transitions are performed by this research step.
