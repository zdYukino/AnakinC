# Repository evidence and deployment boundaries

Read-only investigation preceded all planning. No `.codegraph/` existed at the investigated roots.
All file:line anchors below describe the recorded baseline; re-check them before implementation.
Revision hashes and pre-existing changes are recorded in `baseline.json`.

## MC

- `anakin_mc/src/policy.cpp:41`: only asap_loco (500->12) and asap_cr7 (380->23);
  the model input/output signature and shape checks are hard-coded.
- `anakin_mc/src/policy.cpp:71`: ASAP history layout/reset differs from FoundationLoco.
  `:151` uses ASAP uniform action scaling/clipping and controlled-joint subsets.
- `anakin_mc/src/node.cpp:28`: two-policy startup; `:46` schedules 20ms inference;
  `:118` restricts transition profiles; `:220` owns inactive-policy observation;
  `:245` handles the existing startup warmup/interpolation.
- `anakin_mc/include/anakin_mc/inference_gate.hpp:13`: admitted state is fresh, new,
  authorized, same session/epoch, and Preparing/Active; waiting performs no policy work.
- `anakin_mc/build.sh:55`: ORT currently must be prepared manually.
  `scripts/setup_ort.py:16` installs a pinned binary archive, contrary to the new source-only requirement.
  `CMakeLists.txt:14` expects ORT 1.20.1 and currently installs absolute dependency RPATHs.
- No MC URDF, Pinocchio, or FK implementation existed at baseline.
- Existing check entry points: `./build.sh --test`, `tests/offline_reference.py`,
  `tests/trace.cpp`, `tests/policy_handover.cpp`, `tests/startup.cpp`.

## ENV and mode paths

- `anakin_env/include/anakin_env/config.hpp:16`, `src/config.cpp:16`, `:176`, `:356`, `:431`:
  State/PolicyModel/InputAction and their string, whitelist, and cross-field validation.
- `anakin_env/config/inputs.yaml:30`: current R1+Down old locomotion; R1+Up CR7.
  `src/input/input.cpp:131` applies configured velocity axes; new per-policy defaults must preserve legacy values.
- `anakin_env/config/real.yaml:64`: Hold->old Loco->CR7; `:75` CR7 returns to old Loco.
  `config/sim.yaml:61` admits policy requests more broadly.
- `anakin_env/src/runtime.cpp:154`: switch transaction; `:167` old-loco-only startup;
  `:268` execution confirmation; `:272` CR7-return speed reset; `:431` old standing/gain defaults.
  `anakin_env/src/gate.cpp:81` and `include/anakin_env/execution.hpp:75` have loco-specific assumptions.
- Fault and emergency stop remain distinct existing state-machine paths; torso failure must use explicit
  failure signaling even when sim has strict_deadlines=false, rather than waiting forever.

## Existing execution is already SDK PD

`anakin_sdk/include/anakin_sdk/contract.hpp:22` registers `g1_sdk_pd_v1` + PD_REFERENCE.
`anakin_env/src/runtime.cpp:164` selects it; `:441` uses encode_policy_pd.
Historical strict-position failure notes are not the current runtime behavior.
Add a Foundation-specific gain/profile registration using the checkpoint parameters, and preserve
legacy registrations. Do not reintroduce mechanical-position clipping to make virtual PD targets fit.

## Direct torso IMU transport

- `unitree_mujoco/unitree_robots/g1/g1_29dof.xml:63`: primary imu on pelvis.
  `:208`: current secondary_imu is on waist_roll_link, above the waist_pitch joint.
  `:209` starts torso_link; `:521` references secondary sensors.
- `unitree_mujoco/simulate/src/unitree_sdk2_bridge.h:131`: sensor-name lookup;
  `:170`: 1000us bridge loop; `:275`: publishes `rt/secondary_imu`.
  Preserve the first q29/dq29/tau29 sensor scalars and existing sensor names/order.
- `anakin_env/src/transport.cpp:86` subscribes only to lowstate; `:92` records reception time.
  `include/anakin_env/transport.hpp` owns transport caches. `src/native_node.cpp:238` assembles state.
- `anakin_sdk/msg/RobotStateFrame.msg:22` currently has one `sensor_msgs/Imu imu`.
  Schema version is 3, schema_id `anakin.g1.canonical29.v3`.
  `SwitchInferenceMode.srv:14` carries a string target_model; no SDK locomotion enum exists.
- `/usr/local/include/unitree/idl/hg/IMUState_.hpp:24`: secondary payload has no source timestamp,
  tick, or sequence. Its receive timestamp/sequence must not be mislabeled as hardware acquisition time.
- `/home/zdyukino/workspace/unitree_sdk2/example/g1/low_level/g1_ankle_swing_example.cpp:19`,
  `:197`, `:206`, `:250`: official example labels secondary as torso and lowstate IMU as pelvis.
  This is interface evidence, not proof of hardware calibration or actual timing on a robot.

## Training geometry versus the retained deployment plant

Training XML is at `third_party/mjlab/src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml` in the training repo.
Training waist_roll local z is .044; downstream is .035. Torso local z is 0 versus .019.
Shoulder local z is .24778 versus .23778. The waist link differs by 9mm; wrist differences can cancel
at zero waist angle and appear under waist rotation. Training torso mass is 7.818kg versus 9.598kg;
actuator limits, armature, passive dynamics, and contact geometry also differ.
The user explicitly kept the downstream plant (Q9). Training-matched URDF is a kinematic policy input model,
not a statement that the actual downstream plant has the same link origins or physical parameters.
Do not use downstream link truth as the exact training-FK oracle, or replace the plant to make that check pass.

## Parent integration and existing work

Root `build.sh:16` builds SDK before ENV/MC. Root `scripts/run.py:67` is the existing launch entry;
`:126` chooses the existing G1 scene. Retain that entry path and initial Disarmed state.
ENV/MC CMake compare their `anakin_sdk.revision` locks to the installed SDK revision.
Final parent gitlinks select child commits; locks, installed products, and gitlinks must agree.

Existing UI work at baseline: modified `ui/src/App.tsx`, `ui/src/core/format.ts`,
`ui/src/locales/zh-CN.json`; untracked `ui/tests/format.test.ts` in ENV.
Preserve all of it. Existing training README/report/.archify changes are also outside the deployment edits.
The old UI-only `.trellis` stays independent. The new deployment task tree lives only at AnakinC root.
