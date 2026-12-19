# 已确认的本地提交分组

以下列出提交前的工作树文件。真机验收的既有改动与本次代码有重叠，需一起核对。仅本地提交，不推送。

## unitree_mujoco · 模拟 G1 运控服务与 LowState 手柄输入

```text
 M readme.md
 M readme_zh.md
 M simulate/CMakeLists.txt
 M simulate/src/main.cc
 M simulate/src/unitree_sdk2_bridge.h
?? doc/anakin-session.md
?? simulate/src/sim_session.h
?? tests/sim_session.cpp
```

## anakin_env · 统一仿真状态机与遥控器链路，接入原厂状态和可控网页

```text
 M README.md
 M config/sim.yaml
 M docs/standalone-operation.md
 M include/anakin_env/authority.hpp
 M include/anakin_env/input.hpp
 M scripts/integration_run.sh
 M src/authority.cpp
 M src/authority_sdk.cpp
 M src/config.cpp
 M src/input/unitree.cpp
 M src/input_telemetry.cpp
 M src/native_node.cpp
 M src/runtime.cpp
 M src/transport.cpp
 M tests/authority.cpp
 M tests/input.cpp
 M tests/input_telemetry.cpp
 M tests/migration.cpp
 M tests/mode_config.cpp
 M tests/native_core.cpp
 M tests/sim_plan.hpp
 M tests/sim_probe.cpp
 M tests/sim_runner.cpp
 M ui/README.md
 M ui/em_run.sh
 M ui/gateway/control.py
 M ui/gateway/ros_adapter.py
 M ui/gateway/server.py
 M ui/scripts/gateway.sh
 M ui/src/App.tsx
 M ui/src/components/ControllerStatus.tsx
 M ui/src/components/MissionOverview.tsx
 M ui/src/components/WebControl.tsx
 M ui/src/core/control.ts
 M ui/src/core/telemetry.ts
 M ui/src/locales/zh-CN.json
 M ui/src/styles.css
 M ui/tests/controllers.test.tsx
 M ui/tests/core.test.ts
 M ui/tests/i18n.test.tsx
 M ui/tests/test_control.py
 M ui/tests/test_launcher.py
 M ui/tests/web-control.test.tsx
?? include/anakin_env/remote_packet.hpp
?? ui/gateway/mc.py
?? ui/src/components/McLauncher.tsx
?? ui/src/components/McLogs.tsx
?? ui/tests/mc-launcher.test.tsx
?? ui/tests/mc-logs.test.tsx
?? ui/tests/test_mc.py
```

## . · 统一仿真与真机启动管理，补充隔离验收及使用文档

```text
 M .trellis/spec/backend/foundationloco-runtime.md
 M .trellis/spec/backend/index.md
 M README.md
 m anakin_env
 M docs/foundationloco-deployment.md
 M scripts/run.py
 M tests/orchestration.py
 D ui.sh
 m unitree_mujoco
?? .trellis/spec/backend/sim-g1-parity.md
?? .trellis/tasks/12-19-sim-g1-parity/
?? docs/real-robot.md
?? docs/sim-parity.md
?? em_run_true.sh
?? scripts/mc_supervisor.py
?? scripts/real_robot/
?? scripts/run_true.py
?? tests/real_launcher_smoke.py
?? tests/sim_acceptance.py
?? tests/test_real_launcher.py
?? tests/test_real_network.py
```

上一任务目录 .trellis/tasks/12-17-g1-live-acceptance/ 排除在本次提交之外。保留工作树其他在途改动。
