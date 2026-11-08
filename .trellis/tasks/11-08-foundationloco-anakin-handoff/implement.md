# Implementation plan

## Dependencies

Wait for children 05 and 06 and, transitively, the core inference and dual-IMU gates.

## Ordered work

- [x] Inspect child changes/commits and preserve unrelated ENV UI/training modifications.
- [x] Align final SDK revision locks, rebuild SDK/ENV/MC and verify installed identity/version consistency.
- [x] Update root launch defaults/documentation and reviewed submodule pointers for the final deployment.
- [x] Run a short local simulation chain capture and representative mode/torso-failure smoke checks.
- [x] Collect source-build provenance, bundle identity, representative numerical traces and runtime logs.
- [x] Deliver exact commands plus a user acceptance checklist; record manual_acceptance=pending_user.

## Validation during implementation

Use root `./build.sh --help`, `./build.sh`, `python3 scripts/run.py --help` and the documented sim launch
flags after verifying their actual interface. Run relevant owning-repo checks already required by the children;
do not repeat/broaden successful checks without a changed concern. Never invoke real/hardware control here.

## Rollback

Record a coherent pre-change parent/submodule/SDK-lock baseline. Restore deployment references and installed
products together if the chain fails; do not reset dirty source files or swap the robot/checkpoint to claim success.
Do not mark the user's manual acceptance complete on their behalf.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
