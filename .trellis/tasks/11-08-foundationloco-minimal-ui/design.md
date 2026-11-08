# UI design

Extend the existing action/type/label/status mapping and controls. Derive accepted mode IDs from the backend
contract rather than inventing a UI-only alias. Show requested versus active mode through the existing
Preparing/confirmation state, and make failures visible rather than assuming a click means active inference.
Old Loco remains reachable here despite losing its default R1+Down binding.

Foundation has no height term in its111-frame contract: disable the existing height controls in that mode,
without removing the legacy model controls. Keep existing motion enable and velocity semantics consistent
with the mode-scoped input configuration. Follow current localization and component patterns.

Baseline already has user edits in App.tsx, core/format.ts, locales/zh-CN.json and untracked tests/format.test.ts.
Re-read those diffs, add focused changes, and preserve their content. Do not reset/reformat/stage unrelated work.
Existing UI-scoped AGENTS/.trellis instructions apply when editing UI; the deployment parent remains the
cross-repository source requirement. An overlapping unsolved conflict must be reported specifically.
