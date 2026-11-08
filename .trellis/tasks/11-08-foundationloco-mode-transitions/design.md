# Mode and execution integration design

Add foundationloco throughout ENV State/PolicyModel/InputAction registration, config field/model validation,
manual/automatic transitions, MC policy registry and SDK public model/profile recognition. Retain all legacy IDs.
Real configuration permits Hold->either locomotion with startup, both locomotions<->each other/CR7 through
Preparing, and CR7 completion->Foundation. Simulation retains its broader explicit request behavior.
Keep initial Disarmed and existing manual damping/clear-fault semantics.

Use a shared, model-aware deployment gain/profile registration capable of serving all three producing model IDs,
while retaining the old profile IDs for legacy callers. Foundation values derive from the exported contract;
ASAP numerical values stay identical. This is especially important for SOURCE_CONTINUATION: select gains for the
model actually producing the target, not merely the pending destination. Do not create incompatible single-target
gain assumptions during a Foundation/ASAP handover. Preserve g1_sdk_pd_v1 / PD_REFERENCE execution.

Remove old-loco-only assumptions in startup profile checks, source continuation, timeout/status handling,
CR7 completion, input rearming, standing defaults and execution trace helpers. Preserve the accepted startup
schedule and Direct policy handover rather than introducing a new all-switch interpolation algorithm.

Add mode-scoped input defaults so the Foundation ranges do not change ASAP behavior. Limits are independent
per axis; do not add a planar vector-norm clamp. Foundation passes physical m/s and rad/s commands into its
unscaled command observation. Disable its height controls while motion enable/stop still governs velocity commands.
The requested lateral/yaw ranges exceed the checkpoint training envelope; record behavior for manual acceptance.
