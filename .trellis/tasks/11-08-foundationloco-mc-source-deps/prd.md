# Build every MC third-party library from source

## Goal

Make a normal MC build fetch and build its own reproducible dependencies without a manual package setup step.

## Requirements

- R02.1: ORT, Pinocchio, and used direct/transitive third-party libraries are sourced from fixed revisions
  or source archives with verified checksums and built/integrated inside anakin_mc.
- R02.2: One build entry prepares dependencies, then builds/installs MC. Repeated builds reuse verified
  cached source/build products; a fully populated cache supports a rebuild without network access.
- R02.3: Use local managed include/link/runtime paths and preserve source/build/license provenance.
  A prior binary ORT installation cannot satisfy the source-only requirement.
- R02.4: ROS and compiler/build tools are system prerequisites. Native inference does not require Python
  wheels, globally installed Pinocchio, or a training checkout.

## Acceptance criteria

- [x] MC build automatically prepares pinned source dependencies and compiles/installs its native targets.
- [x] Build records prove the selected ORT/Pinocchio and transitive library origins; native linkage uses them.
- [x] A repeated build reuses a validated cache; missing/corrupt sources fail with an actionable error.
- [x] The installed runtime can find its required libraries/assets through the documented launch path.

## Scope boundaries

No ROS source rebuild, GPU execution provider, cross-architecture certification, or exhaustive upstream test suite.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
No delivery prerequisite.

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

Representative source builds, normal offline root build, runtime closure/relocation and independent cache/runtime checks passed. See research/final-independent-review.json and root-entry-validation.json. Final release commits are owned by task07.
