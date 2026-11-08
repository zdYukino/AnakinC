# Deliver a direct chest IMU while preserving pelvis feedback

## Goal

Let FoundationLoco consume true torso_link attitude and local gyro from the existing Unitree simulation chain.

## Requirements

- R04.1: Keep the existing downstream G1 plant and pelvis primary IMU. The secondary sensor follows
  torso_link, including waist pitch; publish the official rt/secondary_imu payload.
- R04.2: ENV receives, validates and timestamps that stream and carries it as explicit torso data in an
  upgraded SDK RobotStateFrame. Existing imu remains pelvis data for ASAP.
- R04.3: Bound torso receive age (initially 20ms) and joint/torso receive skew (initially 10ms), both configurable.
  Preserve each sample's receive time and distinguish receive sequence from a hardware tick.
- R04.4: Missing/stale/invalid torso data prevents Foundation entry, fails preparation within a finite timeout,
  and faults an active Foundation mode. No automatic source reconstruction, pelvis substitution or policy fallback.

## Acceptance criteria

- [x] Nonzero waist pitch/velocity produces the correct torso quaternion/gyro on the DDS-to-SDK path;
  pelvis feedback remains valid and distinct.
- [x] Captured state shows torso frame/source, original receive time, validity and age/skew behavior.
- [x] Representative missing/stale samples cause the required finite failure; legacy modes need no torso field.
- [x] SDK and both consumers rebuild with matching schema/revision expectations; Foundation can consume the field.

## Scope boundaries

No strict same-physics-step DDS protocol, no robot dynamics replacement, no hardware calibration acceptance,
and no runtime FK fallback for the torso IMU.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
Delivery prerequisites: [core](../11-08-foundationloco-mc-inference/prd.md).

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

SDK4 working-tree consumers, real loopback DDS pairing/secondary-only expiry, sensor geometry and runtime admission checks passed. See research/runtime-transport-validation.json, torso-site-validation.json and task05/task07 evidence. Final committed revision identities are task07 work.
