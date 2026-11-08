# Minimal UI implementation and handoff

The existing `WebControlPanel` renders the authoritative `control.actions` map. Its decoder already
accepts `foundationloco`, `asap_loco`, and `asap_cr7`; no separate UI mode registry or gateway allowlist
was necessary. Backend availability controls the existing button disabled state and `TelemetryStore.command`
also rejects a disabled action before transmission.

Changes are limited to four files in `anakin_env`:

- `ui/src/components/WebControl.tsx`: show the decoded requested state next to the existing current
  state/source, so a request, Preparing, active state and fault remain distinguishable.
- `ui/src/core/i18n.ts`: a display-only English alias renders `foundationloco` as `FoundationLoco`.
  Command and state IDs remain unchanged.
- `ui/src/locales/zh-CN.json`: add `foundationloco` and `Requested state` labels. The user's earlier
  numeric-notation hunk is preserved.
- `ui/tests/web-control.test.tsx`: one capability-flow test sends real protocol-shaped control packets
  through the existing telemetry decoder. It verifies all three action IDs; a click alone does not change
  the displayed state; Preparing/active/fault feedback; unavailable height buttons emit no packet;
  and backend-approved height controls work again for legacy Loco. It also checks Chinese rendering.

Validation passed: `npm run typecheck`, `npm test` (8 files, 37 tests), `npm run build`, and the four-path
`git diff --check`. Production build retains the pre-existing Three.js chunk-size warning. The executable
checks and source hashes are recorded in `minimal-ui-validation.json`.

Byte/hash comparison against `/tmp/anakin-preexisting-ui/sha256.json` proves the original `App.tsx`,
`core/format.ts` and untracked `tests/format.test.ts` unchanged. Removing only the two new locale entries
restores the exact original locale file hash. An exact own-changes-only patch was saved to
`/tmp/anakin-foundation-ui-own.patch` for the root's later selective staging; it excludes the user's edits.
No files were staged or committed.

## Full-stack browser walkthrough still owned by parent

The normal UI launcher serves HTTP and WebSocket together, default `http://127.0.0.1:8765/` (or the
selected `--port`). With the isolated full simulator chain running, open that URL and connect to its
live ROS2 gateway. In Overview, explicitly activate **Web control**; the existing command panel replaces
the joint-angle panel. Follow the backend's allowed Align/Hold route, then select **FoundationLoco**.
Observe the separate **Current state** and **Requested state** rows while it prepares and becomes active.
Both height buttons must remain disabled for FoundationLoco. The explicit ASAP Loco/CR7 buttons remain
present and follow the backend's route availability. Check the same names and requested-state row after
switching the interface to Chinese. Inspect an intentional backend failure for the fault state rather
than interpreting a click or pressed key as successful execution.

The DOM tests mock RobotViewer/Chart; they do not prove actual Canvas/WebGL, 1366×768 layout, GPU frame
rate, simulator actuation, or walking quality. Real browser walkthrough belongs to the parent's complete
chain validation. Final standing/walking/speed/switch-quality acceptance remains with the user.
