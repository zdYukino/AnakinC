# Implementation plan

## Dependency

Start after the MC offline inference gate in child 03 passes. This is the first whole-Anakin runtime update.

## Ordered work

- [x] Correct and document the secondary site/mount in the retained G1 asset; preserve bridge layout and primary data.
- [x] Define the additive torso fields/validity/timing contract and coordinated SDK version migration.
- [x] Implement secondary subscription, finite/quaternion validation, original receive timestamps and bounded pairing.
- [x] Connect state assembly to the Foundation adapter and enforce torso-specific freshness/failure handling.
- [x] Rebuild the updated SDK and its consumers with temporary matching revision locks as needed.
- [x] Capture a representative waist-pitch/waist-speed path plus missing/stale torso failure evidence.

## Validation during implementation

Use a small MuJoCo sensor/site check, an ENV/MC transport fixture and a controlled sim chain smoke run.
Verify angular units, local-to-world quaternion conversion, sample age/skew and existing pelvis semantics.
Use offline checks in the owning repositories. Do not power on a physical robot or claim exact hardware timing.

## Rollback

Keep schema, both consumer builds, installed artifacts and revision locks coordinated; never mix old ROS message
binaries with the new layout. Restore the prior deployment as a complete version set if this gate fails.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
