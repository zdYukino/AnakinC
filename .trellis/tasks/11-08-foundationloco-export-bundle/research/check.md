# FoundationLoco export bundle — independent full-scope check

Reviewer role: trellis-check, task `11-08-foundationloco-export-bundle`.
Reviewed the task PRD/design/implementation plan, every check.jsonl reference, the
deployment guide/spec, the four new training files, existing G1 contract/observation/
runner code, RSL-RL MLP/export/normalization code, and the actual six-file MC bundle.

## Findings and fixes

No remaining design or functional findings in this child's approved scope.
Two mechanical Ruff findings were fixed in `src/deployment/foundationloco.py`:
E731 assigned `to_tensor` lambda became a local function; F401 unused `mujoco`
import in `export_bundle` was removed. No checkpoint, model, observation behavior,
training defaults, or pre-existing README/report/.archify changes were edited.

The project venv does not contain Ruff, but an existing cached Ruff executable was
found and used without installing dependencies. No project type-check command or
type-checker configuration exists in pyproject.toml; Python syntax checks were run.

## Actual commands and results

From `/home/zdyukino/workspace/AUSIM_mjlab_amp`:

- `/home/zdyukino/.cache/uv/archive-v0/kAiEnScVQ6NnXKOR/bin/ruff check --no-cache --output-format concise scripts/export_foundationloco.py src/deployment/foundationloco.py tests/test_foundationloco_deployment.py` — passed after the two local fixes.
- `.venv/bin/python -m py_compile scripts/export_foundationloco.py src/deployment/foundationloco.py tests/test_foundationloco_deployment.py` — passed.
- `.venv/bin/python scripts/export_foundationloco.py --help`, `export --help`, and `verify --help` — passed without initializing an environment.
- `.venv/bin/python -m unittest discover -s tests -p test_foundationloco_deployment.py -v` — all 5 tests passed after the fixes in 5.406s (the independent pre-fix run also passed).
- `git diff --check` — passed.
- `.venv/bin/python /tmp/foundation-export-review.py` — independent initializer/normalizer/torso-gyro/isolation checks passed; details `/tmp/foundation-export-review/report.json`.
- `.venv/bin/python scripts/export_foundationloco.py export --checkpoint model_29999.pt --output build/foundationloco` — passed; log `/tmp/foundation-export-review/reexport.log`.

The five existing tests cover outside-directory consumption, wrong checkpoint digest,
artifact tampering, wrong URDF geometry even after updating its file checksum, and
ONNX-versus-sidecar contract mismatch even after updating the ONNX checksum.

## Independent evidence

The actual checkpoint SHA256 matches the approved baseline:
`5044886b07eef35d1e2061dd2f9c17e48afea98581987ae14f56e6b70e542c8c`.
Nine graph initializers (eight MLP weights/biases plus observation mean) are bitwise
equal to the checkpoint. The graph's Div denominator is bitwise equal to checkpoint
observation std + 0.01. There is exactly one Sub and one Div before the MLP, with no
Clip operation, custom domain, or external weights. Actual signature is float32
`obs[1,666] -> actions[1,29]`, standard ONNX opset 18.

The original exporter deep-copies the normalizer and MLP, and export's actual
post-reference check compares all actor/normalizer state tensors to the saved actor.
Original actor sampling remains deterministic during inference. The play environment's
actor corruption is checked false; gravity compensation and gyro use the same torso
site as training, and the URDF preserves its installation axes.

Independently reconstructing the four cases and using
`mujoco.mj_objectVelocity(model,data,mjOBJ_SITE,imu_id,...,local=1)` agrees with saved
torso local gyro: neutral 0, nonzero-waist 0, moving-waist 1.11e-16, tilted-root 7.63e-17.
This is separate from the exporter's cvel slicing and rotation code.

The verifier module was copied to a temporary standalone package, Torch and MuJoCo
imports were explicitly disabled, ROOT was set to a nonexistent training checkout,
and verification of the MC bundle still passed. Verification needs NumPy/ONNX, but
does not read training geometry, motion data or source checkpoint unless requested.
The native MC preflight separately uses standard-library-only artifact validation.

Four-reference bundle results: Torch/ONNX max action error 5.96e-7; raw frame
reconstruction max error 2.36e-7; independent URDF/MuJoCo FK 2.36e-16m; torso rotation
2.22e-16. These are artifact/representative numerical checks, not closed-loop evidence.

## Handoff

Re-export after the mechanical fixes produced byte-identical policy, contract, URDF,
references and validation JSON. Only manifest source-file provenance changed:
new manifest SHA256 `0f8c1f624c7a249faa28a1a24a6aa28467f4cb750309782c00627cd5ecdd8bd6`.
Parent should copy `build/foundationloco/manifest.json` into the MC bundle (all other
artifact hashes are unchanged). Final commits require another provenance refresh,
as already documented; current source commit IDs intentionally describe pre-commit HEAD.

Source-built ORT/Pinocchio execution is the next child's separate gate. No simulator
runtime, hardware execution or manual locomotion acceptance was claimed. Manual
acceptance remains pending_user, and the requested lateral/yaw range caveat remains
visible in documentation and manifest.
