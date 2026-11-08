# FoundationLoco observation and action evidence

Upstream owner: `/home/zdyukino/workspace/AUSIM_mjlab_amp`.
`src/tasks/g1_observations/contract.py:17` defines the fields;
`observations.py:65` validates that the IMU is attached to `torso_link`;
`observations.py:91` assembles measurements; `kinematics.py:10` defines the five links.
The checkpoint contract is the deployment source of truth; `baseline.json` records the model and code identity.

| Single-frame half-open offset | Field | Size | Multiplier |
| --- | --- | --- | --- |
| 0:3 | vx, vy, yaw velocity command | 3 | 1 |
| 3:6 | Torso IMU local angular velocity | 3 | 0.25 |
| 6:9 | Projected gravity using the compensated torso attitude | 3 | 1 |
| 9:38 | Measured joint q minus checkpoint default q | 29 | 1 |
| 38:67 | Measured joint dq | 29 | 0.25 |
| 67:82 | Five link origins relative to pelvis, expressed in pelvis axes | 15 | 1 |
| 82:111 | Previous raw policy action | 29 | 1 |

## Coordinates and FK

Ordered bodies: `left_wrist_roll_link`, `right_wrist_roll_link`,
`left_ankle_pitch_link`, `right_ankle_pitch_link`, `waist_roll_link`.
Position is in meters: R_WP^T (p_WB - p_WP), measured from the pelvis link origin.
It is not a COM or a frame attached to an inertial principal axis.
Pinocchio consumes absolute measured joint positions, mapped by name, without subtracting default pose.
Use deterministic training-matched URDF geometry with pelvis as the fixed kinematic root.
No runtime simulator link-pose truth or training checkout may be needed by the MC implementation.

Current training FK fingerprint:
`c732f68d2c1245f23f79dbef68437afba06a642cfd9382c0d003ccc9a2b92502`.
This is a compiled MuJoCo kinematic identity, not a URDF file hash. Record the derivation and validate
cross-format geometry numerically; do not compare unrelated hash algorithms for equality.

## Torso attitude

Training site: `imu_in_torso`, parent `torso_link`, identity installation rotation.
Quaternion is local-to-world, wxyz in the training contract; convert ROS quaternion storage correctly.
Gravity uses normalize(q_world_imu * q_euler_xyz(0,-0.01,0)), then inverse-rotates [0,0,-1].
This attitude compensation applies only to projected gravity, never to the gyro.
Runtime FoundationLoco uses the direct torso field approved in Q8; pelvis-only rotation or FK reconstruction
is not a runtime replacement. Nonzero waist pitch and nonzero waist dq are essential representative cases.

## History and normalization

Scale and concatenate all 111 values, clip the frame to [-100,100], then maintain six complete frames.
Layout is frame-major, oldest to newest: 111x6 = 666. At policy reset, repeat the first valid measured
frame six times. No zero warmup frames. First previous-action vector is zero; subsequent last_action is
the policy's previous raw output, not a PD target or another policy's cache.
Waiting, duplicate/stale state, and invalid torso data do not advance history or policy time.
Keep separate histories and previous actions for the three policies.
Export embeds checkpoint observation normalization exactly once; MC supplies the pre-normalized frame/history.
Disable training observation noise for deployment and representative reference comparisons.

## Actions and execution

29 actions follow the checkpoint's named joint order (left leg 6, right leg 6, waist yaw/roll/pitch,
left arm 7, right arm 7), matching SDK canonical29 after strict named mapping.
q_ref[j] = q_default[j] + action_scale[j] * raw_action[j].
Read all 29 default, scale, Kp, and Kd values from the exported contract; do not reuse ASAP's uniform 0.25.
The checkpoint has action_clip=null. Do not add policy-action clipping or change last_action semantics.
Existing SDK PD execution/authority/physical output constraints remain explicit, separate contracts.
Retain the downstream plant's physical limits rather than raising them to training values.
Policy period is 0.02s / 50Hz.

## Existing exporter support

`src/tasks/g1_observations/runners.py:34` checks the checkpoint contract before load;
`runners.py:51` embeds ONNX contract metadata and writes `.observations.json`.
`third_party/mjlab/src/mjlab/rl/runner.py:34` uses opset18 and dynamo=False.
`scripts/play.py` does not currently produce the complete deployment bundle.
A self-contained exporter/packager entry point is a new deliverable in child 01.
