# Minimal FoundationLoco UI support

## Goal

Give the user an existing-page entry for the three modes and accurate feedback for manual deployment acceptance.

## Requirements

- R06.1: Include FoundationLoco in existing mode selection, display labels and requested/active/preparing/fault status.
  Keep ASAP Loco explicitly selectable and CR7 available.
- R06.2: Use the same backend action/model IDs and default destination as SDK/ENV/MC.
  Disable unsupported height controls while Foundation is selected/active as appropriate.
- R06.3: Preserve the current page structure and pre-existing modified/untracked UI work.
  Do not add a new dashboard or expose build/implementation details in normal robot controls.

## Acceptance criteria

- [x] All three modes can be selected through the existing control path with accurate labels/status.
- [x] Foundation's height controls communicate their unavailable state and do not issue a misleading action.
- [x] Existing relevant type/build checks pass, and a small UI walkthrough supports the user handoff.
- [x] Recorded pre-existing UI edits are preserved and excluded from unrelated staging/rewrites.

## Scope boundaries

No layout redesign, telemetry rewrite, new physical hotkey, or automated locomotion-quality certification.

## Requirement owner and dependencies

Parent: [FoundationLoco deployment](../11-08-foundationloco-anakin-deployment/prd.md).
Delivery prerequisites: [modes](../11-08-foundationloco-mode-transitions/prd.md).

Confirmed product decisions and representative input/action details are owned by the parent research documents.

## Verification state — 2026-11-08

Typecheck,37 DOM tests,production build and live capability packets passed; user-owned edits remain intact. See research/minimal-ui-validation.json and task07 evidence. Browser tooling was unavailable, so actual visual/WebGL interaction remains pending_user.
