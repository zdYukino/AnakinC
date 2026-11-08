# FoundationLoco 本地提交计划与执行记录

用户确认：“同意本地提交”。六项提交保持原分组；最终版本验证与独立报告随父仓交付树保存。人工验收为 pending_user。

## 提交顺序与完整文件清单

### 1. feat: export reproducible FoundationLoco deployment bundle

仓库：`/home/zdyukino/workspace/AUSIM_mjlab_amp`；5 个路径。

实际提交：`a230e9e8a7747fdf55aa9f9649ff3d2d1d4097a0`。

- `docs/FOUNDATIONLOCO_DEPLOYMENT_zh.md`
- `scripts/export_foundationloco.py`
- `src/deployment/__init__.py`
- `src/deployment/foundationloco.py`
- `tests/test_foundationloco_deployment.py`

### 2. 新增 FoundationLoco 与胸部 IMU v4 合同

仓库：`/home/zdyukino/workspace/AnakinC/anakin_sdk`；11 个路径。

实际提交：`d5b3554404353973bd604789866a953ca6258e25`。

- `CMakeLists.txt`
- `docs/contract.md`
- `docs/foundationloco.md`
- `include/anakin_sdk/contract.hpp`
- `include/anakin_sdk/foundation_profile.hpp`
- `include/anakin_sdk/simulation_profile.hpp`
- `include/anakin_sdk/torso_imu.hpp`
- `msg/ControlTarget.msg`
- `msg/RobotStateFrame.msg`
- `profiles/foundationloco.observations.json`
- `scripts/generate_foundation_profile.py`

### 3. 接入 FoundationLoco 默认行走与三模式切换

仓库：`/home/zdyukino/workspace/AnakinC/anakin_env`；42 个路径。

实际提交：`741d78dad0250648952d63fc7122b97b43ec3c31`。

- `CMakeLists.txt`
- `anakin_sdk.revision`
- `config/inputs.yaml`
- `config/real.yaml`
- `config/sim.yaml`
- `docs/foundationloco.md`
- `docs/standalone-operation.md`
- `docs/torso-imu.md`
- `include/anakin_env/actuation_limits.hpp`
- `include/anakin_env/config.hpp`
- `include/anakin_env/control.hpp`
- `include/anakin_env/discovery.hpp`
- `include/anakin_env/execution.hpp`
- `include/anakin_env/feedback.hpp`
- `include/anakin_env/gate.hpp`
- `include/anakin_env/input.hpp`
- `include/anakin_env/native_codec.hpp`
- `include/anakin_env/runtime.hpp`
- `include/anakin_env/torso_feedback.hpp`
- `include/anakin_env/transport.hpp`
- `src/config.cpp`
- `src/gate.cpp`
- `src/input/input.cpp`
- `src/native_codec.cpp`
- `src/native_node.cpp`
- `src/runtime.cpp`
- `src/state_machine.cpp`
- `src/transport.cpp`
- `tests/input.cpp`
- `tests/input_telemetry.cpp`
- `tests/launchers.py`
- `tests/migration.cpp`
- `tests/mode_config.cpp`
- `tests/native_core.cpp`
- `tests/runtime.cpp`
- `tests/sim_contract.hpp`
- `tests/torso.cpp`
- `tests/torso_transport_fixture.cpp`
- `ui/src/components/WebControl.tsx`
- `ui/src/core/i18n.ts`
- `ui/src/locales/zh-CN.json`（仅本次两条翻译，保留原数值格式 hunk）
- `ui/tests/web-control.test.tsx`

### 4. 部署 FoundationLoco 并管理源码推理依赖

仓库：`/home/zdyukino/workspace/AnakinC/anakin_mc`；34 个路径。

实际提交：`a3915099103a11ced87043da154b78ad7b914207`。

- `CMakeLists.txt`
- `README.md`
- `anakin_sdk.revision`
- `assets/models/g1/foundationloco/kinematics.urdf`
- `assets/models/g1/foundationloco/manifest.json`
- `assets/models/g1/foundationloco/policy.observations.json`
- `assets/models/g1/foundationloco/policy.onnx`
- `assets/models/g1/foundationloco/reference_samples.json`
- `assets/models/g1/foundationloco/validation.json`
- `build.sh`
- `cmake/FoundationPolicy.cmake`
- `cmake/ManagedDependencies.cmake`
- `cmake/dependencies.lock.json`
- `cmake/patches/ort-disable-contrib-unused-parameter.patch`
- `cmake/patches/ort-managed-source-only.patch`
- `docs/foundationloco-runtime.md`
- `docs/source-dependencies.md`
- `em_run.sh`
- `include/anakin_mc/foundation_policy.hpp`
- `include/anakin_mc/policy.hpp`
- `include/anakin_mc/sha256.hpp`
- `scripts/foundationloco.lock.json`
- `scripts/generate_foundation_profile.py`
- `scripts/setup_deps.py`
- `scripts/setup_ort.py`
- `scripts/verify_runtime_deps.py`
- `src/foundation_policy.cpp`
- `src/node.cpp`
- `src/policy.cpp`
- `tests/foundation_adapter.cpp`
- `tests/foundation_reference.py`
- `tests/foundation_sha256.cpp`
- `tests/foundation_trace.cpp`
- `tests/source_dependency_contract.py`

### 5. Publish torso IMU and trace received simulation commands

仓库：`/home/zdyukino/workspace/AnakinC/unitree_mujoco`；6 个路径。

实际提交：`396602669068cd15b5557a76287961f22984291b`。

- `simulate/src/command_trace.h`
- `simulate/src/unitree_sdk2_bridge.h`
- `tests/command_trace.cpp`
- `tests/command_trace.py`
- `tests/torso_imu.py`
- `unitree_robots/g1/g1_29dof.xml`

### 6. 整合 FoundationLoco 部署与 Trellis 任务

仓库：`/home/zdyukino/workspace/AnakinC`；221 个路径。

父仓提交即包含本记录的 AnakinC HEAD。

- `.agents/skills/trellis-before-dev/SKILL.md`
- `.agents/skills/trellis-brainstorm/SKILL.md`
- `.agents/skills/trellis-break-loop/SKILL.md`
- `.agents/skills/trellis-channel/SKILL.md`
- `.agents/skills/trellis-channel/references/command-reference.md`
- `.agents/skills/trellis-channel/references/forum.md`
- `.agents/skills/trellis-channel/references/progress-debugging.md`
- `.agents/skills/trellis-channel/references/workers.md`
- `.agents/skills/trellis-channel/references/workflows.md`
- `.agents/skills/trellis-check/SKILL.md`
- `.agents/skills/trellis-continue/SKILL.md`
- `.agents/skills/trellis-finish-work/SKILL.md`
- `.agents/skills/trellis-meta/SKILL.md`
- `.agents/skills/trellis-meta/references/customize-local/add-project-local-conventions.md`
- `.agents/skills/trellis-meta/references/customize-local/change-agents.md`
- `.agents/skills/trellis-meta/references/customize-local/change-context-loading.md`
- `.agents/skills/trellis-meta/references/customize-local/change-hooks.md`
- `.agents/skills/trellis-meta/references/customize-local/change-skills-or-commands.md`
- `.agents/skills/trellis-meta/references/customize-local/change-spec-structure.md`
- `.agents/skills/trellis-meta/references/customize-local/change-task-lifecycle.md`
- `.agents/skills/trellis-meta/references/customize-local/change-workflow.md`
- `.agents/skills/trellis-meta/references/customize-local/overview.md`
- `.agents/skills/trellis-meta/references/local-architecture/bundled-skills.md`
- `.agents/skills/trellis-meta/references/local-architecture/context-injection.md`
- `.agents/skills/trellis-meta/references/local-architecture/generated-files.md`
- `.agents/skills/trellis-meta/references/local-architecture/multi-agent-channel.md`
- `.agents/skills/trellis-meta/references/local-architecture/overview.md`
- `.agents/skills/trellis-meta/references/local-architecture/spec-system.md`
- `.agents/skills/trellis-meta/references/local-architecture/task-system.md`
- `.agents/skills/trellis-meta/references/local-architecture/workflow.md`
- `.agents/skills/trellis-meta/references/local-architecture/workspace-memory.md`
- `.agents/skills/trellis-meta/references/platform-files/agents.md`
- `.agents/skills/trellis-meta/references/platform-files/hooks-and-settings.md`
- `.agents/skills/trellis-meta/references/platform-files/overview.md`
- `.agents/skills/trellis-meta/references/platform-files/platform-map.md`
- `.agents/skills/trellis-meta/references/platform-files/skills-and-commands.md`
- `.agents/skills/trellis-session-insight/SKILL.md`
- `.agents/skills/trellis-session-insight/references/cli-quick-reference.md`
- `.agents/skills/trellis-session-insight/references/triggering-patterns.md`
- `.agents/skills/trellis-spec-bootstrap/SKILL.md`
- `.agents/skills/trellis-spec-bootstrap/references/mcp-setup.md`
- `.agents/skills/trellis-spec-bootstrap/references/repository-analysis.md`
- `.agents/skills/trellis-spec-bootstrap/references/spec-task-planning.md`
- `.agents/skills/trellis-spec-bootstrap/references/spec-writing.md`
- `.agents/skills/trellis-start/SKILL.md`
- `.agents/skills/trellis-update-spec/SKILL.md`
- `.codex/agents/trellis-check.toml`
- `.codex/agents/trellis-implement.toml`
- `.codex/agents/trellis-research.toml`
- `.codex/config.toml`
- `.codex/hooks.json`
- `.codex/hooks/inject-subagent-context.py`
- `.codex/hooks/inject-workflow-state.py`
- `.codex/hooks/session-start.py`
- `.gitattributes`
- `.trellis/.gitignore`
- `.trellis/.template-hashes.json`
- `.trellis/.version`
- `.trellis/agents/check.md`
- `.trellis/agents/implement.md`
- `.trellis/config.yaml`
- `.trellis/scripts/__init__.py`
- `.trellis/scripts/add_session.py`
- `.trellis/scripts/common/__init__.py`
- `.trellis/scripts/common/active_task.py`
- `.trellis/scripts/common/cli_adapter.py`
- `.trellis/scripts/common/config.py`
- `.trellis/scripts/common/developer.py`
- `.trellis/scripts/common/git.py`
- `.trellis/scripts/common/git_context.py`
- `.trellis/scripts/common/io.py`
- `.trellis/scripts/common/log.py`
- `.trellis/scripts/common/packages_context.py`
- `.trellis/scripts/common/paths.py`
- `.trellis/scripts/common/safe_commit.py`
- `.trellis/scripts/common/session_context.py`
- `.trellis/scripts/common/task_context.py`
- `.trellis/scripts/common/task_queue.py`
- `.trellis/scripts/common/task_store.py`
- `.trellis/scripts/common/task_utils.py`
- `.trellis/scripts/common/tasks.py`
- `.trellis/scripts/common/trellis_config.py`
- `.trellis/scripts/common/types.py`
- `.trellis/scripts/common/workflow_phase.py`
- `.trellis/scripts/get_context.py`
- `.trellis/scripts/get_developer.py`
- `.trellis/scripts/hooks/linear_sync.py`
- `.trellis/scripts/init_developer.py`
- `.trellis/scripts/task.py`
- `.trellis/spec/backend/database-guidelines.md`
- `.trellis/spec/backend/directory-structure.md`
- `.trellis/spec/backend/error-handling.md`
- `.trellis/spec/backend/foundationloco-bundle.md`
- `.trellis/spec/backend/foundationloco-runtime.md`
- `.trellis/spec/backend/foundationloco-source-build.md`
- `.trellis/spec/backend/index.md`
- `.trellis/spec/backend/logging-guidelines.md`
- `.trellis/spec/backend/quality-guidelines.md`
- `.trellis/spec/frontend/component-guidelines.md`
- `.trellis/spec/frontend/directory-structure.md`
- `.trellis/spec/frontend/hook-guidelines.md`
- `.trellis/spec/frontend/index.md`
- `.trellis/spec/frontend/quality-guidelines.md`
- `.trellis/spec/frontend/state-management.md`
- `.trellis/spec/frontend/type-safety.md`
- `.trellis/spec/guides/code-reuse-thinking-guide.md`
- `.trellis/spec/guides/cross-layer-thinking-guide.md`
- `.trellis/spec/guides/foundationloco-deployment.md`
- `.trellis/spec/guides/index.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/design.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/implement.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/manual-acceptance.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/planning-validation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/prd.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/progress.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/research/baseline.json`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/research/decisions.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/research/observation-contract.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/research/repository-evidence.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/research/source-build.md`
- `.trellis/tasks/11-08-foundationloco-anakin-deployment/task.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/design.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/implement.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/prd.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/analyze-live-capture.py`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/command-trace-validation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/commit-plan.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/commit-plan.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/cr7-fallen-smoke-limitation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/final-independent-review.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/final-independent-review.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/final-release-independent-review.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/final-release-independent-review.md`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/live-smoke-driver.py`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/own-ui.patch`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/release-validation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/root-build-validation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/runtime-chain-representative.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/runtime-chain-validation.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/research/simulator-command-trace-build.json`
- `.trellis/tasks/11-08-foundationloco-anakin-handoff/task.json`
- `.trellis/tasks/11-08-foundationloco-export-bundle/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-export-bundle/design.md`
- `.trellis/tasks/11-08-foundationloco-export-bundle/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-export-bundle/implement.md`
- `.trellis/tasks/11-08-foundationloco-export-bundle/prd.md`
- `.trellis/tasks/11-08-foundationloco-export-bundle/research/check.md`
- `.trellis/tasks/11-08-foundationloco-export-bundle/research/independent-validation.json`
- `.trellis/tasks/11-08-foundationloco-export-bundle/task.json`
- `.trellis/tasks/11-08-foundationloco-mc-inference/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-mc-inference/design.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-mc-inference/implement.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/prd.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/core-interface.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/final-independent-review.json`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/final-independent-review.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/initial-independent-review.md`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/legacy-native-tests.log`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/native-gate-build.cmake`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/native-source-linkage.txt`
- `.trellis/tasks/11-08-foundationloco-mc-inference/research/native-source-validation.json`
- `.trellis/tasks/11-08-foundationloco-mc-inference/task.json`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/design.md`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/implement.md`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/prd.md`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/research/final-independent-review.json`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/research/installed-closure-validation.json`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/research/root-entry-validation.json`
- `.trellis/tasks/11-08-foundationloco-mc-source-deps/task.json`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/design.md`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/implement.md`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/prd.md`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/research/clean-own-patch-validation.json`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/research/minimal-ui-implementation.md`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/research/minimal-ui-validation.json`
- `.trellis/tasks/11-08-foundationloco-minimal-ui/task.json`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/design.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/implement.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/prd.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/research/final-independent-review.json`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/research/final-independent-review.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/research/implementation-validation.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/research/runtime-implementation.md`
- `.trellis/tasks/11-08-foundationloco-mode-transitions/task.json`
- `.trellis/tasks/11-08-foundationloco-torso-imu/check.jsonl`
- `.trellis/tasks/11-08-foundationloco-torso-imu/design.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/implement.jsonl`
- `.trellis/tasks/11-08-foundationloco-torso-imu/implement.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/prd.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/research/independent-review.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/research/runtime-contract.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/research/runtime-implementation.md`
- `.trellis/tasks/11-08-foundationloco-torso-imu/research/runtime-transport-validation.json`
- `.trellis/tasks/11-08-foundationloco-torso-imu/research/torso-site-validation.json`
- `.trellis/tasks/11-08-foundationloco-torso-imu/task.json`
- `.trellis/workflow.md`
- `.trellis/workspace/index.md`
- `.trellis/workspace/zdyukino/index.md`
- `.trellis/workspace/zdyukino/journal-1.md`
- `AGENTS.md`
- `README.md`
- `anakin_env`
- `anakin_mc`
- `anakin_sdk`
- `boostup.sh`
- `docs/foundationloco-deployment.md`
- `scripts/check_dependencies.py`
- `tests/orchestration.py`
- `tests/unitree_setup.py`
- `unitree_mujoco`

## 原有改动保留且不纳入提交

`/home/zdyukino/workspace/AUSIM_mjlab_amp`：

- `.archify/explainer-g1-amp-flat-20261107/candidate.archify.md`
- `README.md`
- `docs/unitree-g1-amp-flat-task-report.delivery.json`
- `docs/unitree-g1-amp-flat-task-report.finalize-summary.json`
- `docs/unitree-g1-amp-flat-task-report.finalize.json`
- `docs/unitree-g1-amp-flat-task-report.html`

`/home/zdyukino/workspace/AnakinC/anakin_env`：

- `ui/src/App.tsx`
- `ui/src/core/format.ts`
- `ui/tests/format.test.ts`
- `ui/src/locales/zh-CN.json: existing numeric-notation hunk only`

## 最终收敛验证

训练提交后重导出，四个核心文件摘要保持；manifest 来源更新。SDK 实际提交写入两个消费者锁，最终统一构建 ENV26/26、MC8/8 通过；安装身份、源码闭包及启动预检通过。父仓 gitlinks 指向实际子提交。

完整结果：[release-validation.json](release-validation.json)，独立复核：[final-release-independent-review.md](final-release-independent-review.md)。原始71目标链路、倒地CR7故障和浏览器不可用结果保留，人工质量判断继续 pending_user。

本次提交经用户一次性确认，来源为 [Trellis Phase3.4](../../../workflow.md)。准确机器清单：[commit-plan.json](commit-plan.json)。
