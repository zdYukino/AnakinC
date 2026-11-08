# Confirmed requirements — 2026-11-08

These decisions were confirmed through the user's requested grill-me / grilling interview.
The user approved the final consolidated summary (Q14) and requested task creation only.
The initial delivery kept all eight tasks `planning`. A subsequent user instruction **开始实施**
authorized implementation of the reviewed tree; task.json now records execution progress. Hardware power-on remains out of scope.

| Decision | Confirmed outcome |
| --- | --- |
| Q1 — mode identity | Add `foundationloco`; make it the default locomotion choice; retain `asap_loco` and `asap_cr7`. |
| Q2 — model | Use the sole current `model_29999.pt`, task `Unitree-G1-AMP-Flat`, profile `g1_sim2real_v2`; include a repeatable deployment exporter and bundle. |
| Q3 — deployment boundary | Integrate the existing local Unitree MuJoCo chain; hardware power-on acceptance is a separate task. Q13 later reduces automated acceptance to chain availability and human handoff. |
| Q4 — dependencies | ORT and all MC third-party libraries, including transitive libraries, must be built from pinned source inside MC. ROS and compiler/build tools are prerequisites. No official ORT binary exception. |
| Q5 — controls | `R1+Down` selects FoundationLoco; `R1+Up` selects CR7; CR7 completion returns to FoundationLoco; old ASAP Loco stays explicitly selectable through command/API/UI. Policy changes go through Preparing. |
| Q6 — standing | Align/Hold use FoundationLoco's default 29-joint pose and PD gains; running legacy policies retain their own profiles. |
| Q7 — UI | Add minimal mode selection, names, and status in the existing UI; preserve its uncommitted work. |
| Q8 — torso IMU | Correct simulation's torso sensor and publish official `rt/secondary_imu`; ENV receives it; SDK adds torso data; FoundationLoco uses direct torso measurements. Preserve pelvis data for ASAP. Missing/stale torso data fails explicitly; no automatic pelvis/FK/legacy-policy fallback. |
| Q9 — plant | Keep the current downstream G1 plant for the common three-policy deployment. Correct the IMU site only. Training-matched geometry is used for policy FK and its offline oracle. Do not silently replace dynamics/plant to claim deployment success. |
| Q10 — transitions | Retain 10 accepted control-step warmup + 10 callback interpolation steps for Hold-to-locomotion (~0.4s at 50Hz), existing Direct/Preparing transactions for policy switches, and CR7-return zero-speed / neutral-stick rearming. Foundation history repeats its first frame six times. |
| Q11 — timing | Use bounded ENV receive-time pairing; initial torso age <=20ms and joint/torso receive skew <=10ms, configurable and measured. No new DDS message for strict same-physics-step timing. |
| Q12 — commands, user override | Foundation default `vx,vy` each in [-2,+2] m/s and yaw in [-1,+1] rad/s; retain configuration. These are per-axis ranges. Disable unsupported height controls in this mode. Legacy input profiles retain their behavior. |
| Q13 — acceptance, user override | First make the complete chain infer successfully, then hand it to the user for manual acceptance. Retain a few necessary alignment/smoke checks and evidence. Do not require 1000 samples, ten-minute stable walking, ten repetitions per switch, full-envelope walking, or p99<20ms as completion gates. |
| Q14 — final approval | Shared understanding confirmed; initialize root Trellis and create one parent plus seven delivery children, all in Planning. This turn does not start implementation. |

## Acceptance ownership

Software delivery means reproducible source builds, valid contracts, representative observation/action checks,
and a captured torso-to-inference-to-command-to-simulator chain. The user owns final standing, walking,
speed-envelope, and transition-quality acceptance. Keep manual acceptance visibly pending until they report it.
Explicit torso freshness/failure behavior remains a functional requirement despite the reduced test burden.

## Known capability boundary

The checkpoint's final training ranges are vx [-2,3], vy [-1,1] m/s, yaw [-0.7,0.7] rad/s.
The requested lateral and yaw defaults exceed those ranges. Implement the requested limits and report
behavior honestly; no implicit lower limits, replacement checkpoint, retraining, or automatic success claim.
