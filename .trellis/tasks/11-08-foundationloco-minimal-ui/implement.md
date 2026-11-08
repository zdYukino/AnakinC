# Implementation plan

## Dependency

Wait for child 05's registered action/model/state contract. Read the UI-scoped instructions and dirty diff first.

## Ordered work

- [x] Locate current mode action/type/localization/status mappings and preserve existing user edits.
- [x] Add Foundation selection/name/status; retain the explicit legacy Loco and CR7 choices.
- [x] Disable Foundation-specific unsupported height controls using the existing control affordances.
- [x] Check requested/preparing/active/fault feedback against the live backend.
- [x] Document the manual UI entry points in the final handoff.

## Validation during implementation

In anakin_env/ui run the existing `npm run typecheck` and `npm run build`; run only relevant existing UI
checks where the changed logic needs them. Walk through three-mode selection and disabled height controls.
No new test that simply mirrors label literals or an unrelated full benchmark suite is required.

## Rollback

Keep the original user edits intact. Review the exact UI delta and stage only the Foundation-specific changes
when creating deployment commits later; do not fold the whole dirty UI worktree into this task.

## Final software delivery state

Implemented and verified; final source/SDK lock/install identities are in child07 research/release-validation.json. The original capture and independent reviews retain their timestamps. Human standing/walking, real CR7 natural-return quality and browser visual acceptance remain pending_user; completed software checklists do not certify those physical/visual outcomes.
