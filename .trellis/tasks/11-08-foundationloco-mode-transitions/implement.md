# Implementation plan

## Dependency

Wait for child 04's validated dual-IMU state contract. Child 03's offline gate must remain green.

## Ordered work

- [x] Register the model and shared model-aware gain/default-pose metadata with source provenance.
- [x] Extend ENV enum/string/config/action validation and sim/real transition tables.
- [x] Wire the MC runtime adapter, startup eligibility, independent histories and source continuation for new/old modes.
- [x] Change Align/Hold defaults, default Loco destination, CR7 return and neutral-stick/speed-reset handling.
- [x] Add Foundation-specific configurable command scales and reject/ignore unsupported height actions consistently.
- [x] Check representative startup/Direct/return routes and legacy numerical parameters; update SDK locks together.

## Validation during implementation

Run relevant SDK/ENV/MC offline checks via their existing build/test entry points and small transition fixtures.
Capture a representative live sim request/Preparing/Active/SDK publication sequence and a CR7 return where feasible.
Extended physical transition quality is a manual acceptance item, not a ten-repetition gate.

## Rollback

Keep all legacy model/profile registrations and source assets. Roll back version/config/profile sets together;
never paper over a failed Foundation admission by silently activating old Loco.

## Implementation evidence

See [implementation and validation](research/implementation-validation.md) for the concrete source
changes, SDK/ENV/MC build logs, representative regression checks and remaining acceptance boundary.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
