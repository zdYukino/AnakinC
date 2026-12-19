# Anakin Sim 操作与自动验收

## 启动

在主仓根目录执行。先按 [README](../README.md) 构建 SDK、Env、MC 和模拟器。模拟器需要 SDL2 开发库、MuJoCo 和图形显示。无头机器需提供可用的虚拟显示。

| 命令 | 网页 | MC |
| --- | --- | --- |
| `./em_run.sh` | 只读监控，可查看日志 | 网页按需启动 |
| `./em_run.sh --full` | 只读监控，可查看日志 | 等待 Disarmed 连续反馈后启动 |
| `./em_run.sh --web-control` | 可激活网页输入和虚拟遥控器 | 网页按需启动 |
| `./em_run.sh --full --web-control` | 可激活网页输入和虚拟遥控器 | 等待反馈后启动 |

打开 [仿真 UI](http://127.0.0.1:8877/)，点击“连接数据源”，核对 `ws://127.0.0.1:8877/ws`。可用 `--port` 改端口。以启动器验证后打印的地址为准。仿真使用回环网卡、SDK 域 41、ROS 域 177。真机入口保留 SDK 域 0、ROS 域 87、网页端口 8765。仿真启动器拒绝使用 ROS 域 87。旧自定义 YAML 需迁移域号。里程计默认使用 `rt/odommodestate`，自定义 `transport.odometry_topic` 同步传给联合启动的模拟器。

仿真不检查有线网和机器人 DDS。状态切换、输入新鲜度、超时和 tick 回退检查默认加载 real.yaml。`--real-checks` 仍兼容。启动后保持 Disarmed。只读仅限制网页输入，实体手柄在自动模式下仍然有效。Ctrl+C 清理本次进程。

## 手动核对

1. 系统状态应显示仿真、原厂 ai、零力矩、原厂占有。连续采样后 Anakin LowCmd 为 0 Hz。确认 29 关节和两组 IMU 有反馈。启动 MC 并观察日志，确认没有自动接管。
2. 使用 Xbox 手柄，或以 `--web-control` 启动并保留默认 auto，激活网页控制后打开“虚拟 Joy”。先松开全部按键并回中，再核对遥控器状态。左摇杆 WASD，右摇杆 IJKL，数字 1–4 对应 L2、R2、F1、F3。实体手柄按下左右摇杆分别对应 F1、F3。切回虚拟手柄前须先回中松键。强制 `--input web` 只验证网页直连输入，无法覆盖 LowState 解码。
3. L1 + R1 + X（Q + E + X）请求 Align。确认原厂释放并复查空闲后才出现 LowCmd。约两秒后进入 Hold。松开按键，再按 R1 + Down（E + ↓）进入 Preparing 和 FoundationLoco。
4. L1 + R1 + Down（Q + E + ↓）请求退出。经过短暂 Damping 后返回 Disarmed，释放本地许可，原厂不会自动重新激活。等待频率统计窗口刷新，确认 LowCmd 回到 0 Hz。

模拟服务只复现原厂状态查询和控制权交互。零力矩时无支撑模型可能倒地。策略激活、命令计数和仿真模式标签均不能证明站立、行走质量或真机固件行为。

## 自动验收

退出已有仿真并断开实体手柄。使用已初始化的 UI 虚拟环境运行下列命令。矩阵会启动和停止本机模拟器，向模拟器发送控制输入，固定使用默认域和端口 8877，不能用于真机。

```sh
python3 tests/orchestration.py
ctest --test-dir unitree_mujoco/simulate/build --output-on-failure
anakin_env/ui/.venv/bin/python tests/sim_acceptance.py --matrix
```

矩阵检查四个启动组合、原厂 FSM 标签、只读拒写、MC 拉起及日志、虚拟遥控器反馈、策略切换和退出，另测拒绝释放、服务超时及运行中失权。每个场景使用独立临时套接字。模拟器 CTest 使用 SDL 虚拟设备，实体手柄仍需人工验收。

## 外部模拟器

独立启动时用 `mktemp -d` 创建本次私有目录。启动模拟器前将 `ANAKIN_SIM_AUTH_SOCKET` 设为该目录下的 `auth.sock`，虚拟遥控器另需 `ANAKIN_SIM_REMOTE_SOCKET` 指向 `remote.sock`。使用 lo 和 SDK 域 41，再运行 `./em_run.sh --no-simulator --sim-socket-dir /绝对目录 --web-control`。未提供服务路径时 Env 无法获取控制权。协议和按键映射见 [模拟器会话文档](../unitree_mujoco/doc/anakin-session.md)。
