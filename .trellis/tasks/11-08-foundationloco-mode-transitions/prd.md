# Register FoundationLoco as the default locomotion choice

## Goal

Make the new policy selectable and correctly executed across SDK, ENV, MC and shared controller inputs.

## Requirements

- R05.1: Register foundationloco alongside both legacy models in all relevant enums, maps, validation,
  services, execution profiles and inference selection. Default locomotion selection must not auto-arm on launch.
- R05.2: Align/Hold use the approved Foundation default pose and Kp/Kd. Foundation controls all 29 joints;
  each legacy policy retains its existing numerical gains, pose/action mapping and unsupported-joint behavior.
- R05.3: R1+Down selects Foundation; R1+Up selects CR7; CR7 completion returns to Foundation with speed zeroing
  and neutral-stick rearming. Old Loco remains explicitly selectable through the mode API/UI.
- R05.4: Retain Preparing transactions, Hold-to-loco 10+10 startup schedule and running policy Direct switches.
  Preserve session/epoch/authority/publication confirmation and independent policy histories.
- R05.5: Foundation vx and vy each default to +/-2m/s, yaw +/-1rad/s, configurable per mode.
  The mode has no height observation/control; legacy input scales and supported controls remain available.

## Acceptance criteria

- [x] A normal configuration loads all three modes and selects Foundation as the default locomotion destination.
- [x] Representative startup, explicit legacy selection, policy switch and CR7 return reach the intended
  acknowledged states using the correct model parameters and command reset behavior.
- [x] Foundation's requested velocity ranges are observable in its input frame without unrequested reductions.
- [x] Matching model/gain/command semantics are applied through actual SDK PD targets; missing torso still fails explicitly.

## Scope boundaries

Full-speed walking quality and repeated transition stability are reserved for user acceptance. Preserve the
current plant's physical limits and existing emergency/fault behavior; no model substitution or automatic fallback.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
Delivery prerequisites: [imu](../11-08-foundationloco-torso-imu/prd.md).

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

Configuration, startup/Direct/completion-return/rearming fixtures and actual Foundation/legacy-entry acknowledgments passed. See research/implementation-validation.md and final-independent-review.md. Real CR7 natural return on the fallen plant did not pass; the observed nonfinite-output Fault and pending user motion acceptance are retained in task07.
