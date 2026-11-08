# Native inference core design

Introduce a model-specific core/sample interface that can receive explicit torso measurements from a fixture
without first changing the ROS schema. Adapt it to the runtime Frame after child 04. This keeps the approved
MC-before-overall-integration order. Do not enable a partially wired new default in node.cpp prematurely.

Pinocchio loads the bundled training-derived kinematic model once, maps canonical names strictly and updates
required frames per accepted input. Base is fixed to pelvis: world translation and simulator link truth are not
input dependencies. The new adapter owns its own raw action and six-frame buffer. Preserve the old policy
signature/history/action mux paths rather than forcing 666/29 semantics into their 500/12 and 380/23 contracts.

Assemble fields exactly as parent research/observation-contract.md. Supply pre-normalized history to an ONNX
graph that already contains checkpoint normalization. Gravity alone gets the -0.01 pitch compensation.
Keep raw policy action separate from absolute q_ref and actual SDK command constraints.

Use independent MuJoCo/Torch references for a small meaningful alignment check. Include zero/rotated waist,
moving waist and reset/history examples; no test should merely restate the new C++ implementation.
Default inference cadence remains 50Hz, with timings recorded for diagnosis rather than a new p99 acceptance gate.
