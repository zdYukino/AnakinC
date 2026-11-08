# Implementation plan

## Prerequisites

No delivery dependency; this can be prepared independently of child 01. Do not implement before approval.

## Ordered work

- [x] Select and lock the minimal ORT/Pinocchio source dependency graph, checksums and build options.
- [x] Implement automatic source/cache preparation and a local native dependency prefix.
- [x] Wire build.sh/CMake to managed dependencies and remove the manual/prebuilt ORT requirement.
- [x] Install the runtime dependency set, loader paths, notices and machine-readable provenance.
- [x] Build once from sources, then reuse the verified cache; document CPU/RAM/job/tool requirements.
- [x] Run the existing relevant MC offline checks and pass the usable toolchain to child 03.

## Validation during implementation

Run `./build.sh --test` in anakin_mc after migration; inspect the actual dependency manifest/build log and
native loader/linkage output. Exercise warm-cache behavior and a small invalid-cache case without deleting
unrelated working dependencies. No source compilation was attempted during planning.

## Rollback

Preserve existing assets and old caches while migrating. The source-only build must not silently fall back to
old binaries to pass a check. Keep build products ignored and separate from committed source/lock metadata.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
