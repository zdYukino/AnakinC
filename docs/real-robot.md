# AnakinC · Unitree G1 真机连接与运行手册

以下命令从 AnakinC 根目录执行。主机使用 Ubuntu 22.04 和 ROS 2 Humble。

| 用途 | 命令 | 启动内容 |
|---|---|---|
| 仿真开发 | `./em_run.sh` | MuJoCo、仿真 Env、只读 UI，网页按需启动 MC。跳过额外安装预检，不访问真机网口 |
| 真机观测 | `./em_run_true.sh` | 先检查网络、DDS 与所需安装，再启动 Disarmed Env 和本机只读 UI。可从网页启动 MC |
| 真机联启 | `./em_run_true.sh --full` | 检查通过后启动 Env，确认反馈后启动 MC 和只读 UI |

根目录旧的 `ui.sh` 已删除。原 `./em_run.sh --real` 改用真机入口。`./em_run.sh --real-checks` 仍在仿真回环中测试真机规则。[仿真](sim-parity.md)默认使用 ROS Domain 177 及 UI 端口 8877。真机使用 ROS Domain 87 及 UI 端口 8765。真机启动器检查已有 Env 和 MC 进程，启动真机前先退出仿真。

## 1. 首次准备

全新检出时按 [README](../README.md) 初始化。已完成安装的机器可直接检查网口。修改 Env 源码后用 `./build.sh env` 重建对应安装。UI 启动时按源码指纹判断是否需要重新构建。

```bash
./boostup.sh
./build.sh --test
./em_run_true.sh --help
```

需要 NetworkManager、iproute2、ping、C++17 编译器、Unitree SDK2、Python 3 与 PyYAML。UI 使用项目锁定的 Node、npm、Python 网关依赖，详情见 [UI 说明](../anakin_env/ui/README.md)。首次在线准备可运行 `./anakin_env/ui/em_run.sh --prepare`。

## 2. 网口配置及检查

连接 G1 有线网口并确认机器人已开机。参考 [G1 有线连接手册](https://yfrobotics.github.io/unitree-g1-handbook/networking/connect-to-robot/)。下面是本次现场参数，其他设备以实际交付地址为准。

| 参数 | 本次实测值 |
|---|---|
| 机器人侧有线接口 | `enp2s0` |
| 电脑首个 IPv4 | `192.168.123.99/24` |
| 电脑原有有线地址 | `192.168.1.50/24` |
| G1 通信端点 | `192.168.123.161` |
| 机器人 DDS | SDK2 Domain 0，绑定上述有线接口 |
| Env、MC、Gateway | ROS 2 Domain 87，仅本机 |

```bash
ip -br addr
nmcli device status
ip route
./em_run_true.sh --check-network
```

若接口为 DOWN，先检查网线和链路。若网段或地址顺序不符，确认目标 IP 未被占用，再显式执行临时配置。普通启动不会修改网络。

```bash
./em_run_true.sh --setup-network
./em_run_true.sh --check-network
ip route get 192.168.123.161
ping -I enp2s0 -c 5 192.168.123.161
```

预期路由包含 `dev enp2s0 src 192.168.123.99`。本机验收时仅追加地址可以 Ping 通，但 SDK 未收到数据。把机器人网段地址排到第一位后恢复。

配置工具要求已激活的 NetworkManager 静态 IPv4 有线连接，且默认路由不走该接口。它通过 sudo 临时调整设备地址，可能短暂中断原有有线会话。不要经待修改接口远程操作。工具保留原地址并核对默认路由，不保存密码。原配置快照默认位于 `~/.local/state/anakin/network/<接口>.json`，支持 `XDG_STATE_HOME`。网络配置随连接重新激活可能失效。

换机器时在每次调用中传入对应参数，例如：

```bash
./em_run_true.sh --check-network --interface enp2s0 --host-ip 192.168.123.99 --robot-ip 192.168.123.161
```

地址使用裸 IPv4，工具按 /24 处理。`--robot-ip` 用于路由和 Ping，DDS 通过选定接口发现发布端。请在同一链路上只连接目标机器人。

## 3. DDS 与环境测试

```bash
./em_run_true.sh --check-dds
./em_run_true.sh --check
```

第一条先检查网口，再临时编译并运行只订阅的 SDK2 探针。最多等 5 秒发现首帧，随后观察约 2 秒。检查 `rt/lowstate` 的 G1 机型标记（5）、tick、新鲜度、29 个关节及骨盆 IMU，打印频率。无反馈、tick 回退或冻结、无效关节或 IMU 会阻止启动。遥控数据或 `rt/secondary_imu` 缺失会报警告。第二条还检查 Env、MC 安装、UI 端口与构建，使用已有依赖，不启动业务进程。请在组件未运行时执行。

现场参考值为 Ping 约 0.116 ms、LowState 约 1000 Hz、Env 约 500 Hz、页面快照约 29 Hz。它们是一次测量结果，不是启动门槛。

## 4. 启动 Env、MC 与 UI

### 推荐流程

```bash
./em_run_true.sh
```

1. 通过真机检查后，从 Env 安装目录的 `share/anakin_env/config/real.yaml` 生成本次日志目录中的 `real.yaml`。源文件保持不变。初始状态必须为 Disarmed，且该状态禁用 LowCmd。
2. 通过 `anakin_env/em_run.sh --real --config <本次配置路径> --input web` 启动 Env。主输入固定到 web，同时只读网关不创建网页机器人输入发布端。遥控器仍可显示。只读限制针对本次网页，不会停用机器人原厂遥控器或其他独立程序。
3. 启动器检查单一 `/anakin/state` 发布端、状态序列和 tick 更新、29 个关节、IMU、未授权及 SDK 发布计数为零。随后启动 UI 并通过 WebSocket 检查连续快照。看到 `[READY] monitor` 后打开 [本机页面](http://127.0.0.1:8765/)。
4. 点击“连接数据源”，输入 **`ws://127.0.0.1:8765/ws`**。ROS 话题 `/anakin/state` 和 `/anakin/input_state` 由网关订阅。
5. 需要推理进程时，点击页头 **启动 MC**。页面显示“MC 启动中”，检测到 MC 的 `/anakin/inference_status` 发布端后显示“MC 运行中”。重复点击不会创建第二个实例。启动 MC 不发送运动指令，也不请求 Align 或控制权。

仿真和真机联合入口均提供网页 MC 管理。网关只接受本机同源请求，向本次启动器的私有 Unix socket 发送固定请求。启动器仅执行 `anakin_mc/em_run.sh`。无新鲜 Disarmed 反馈或已有外部 MC 时拒绝新启动。浏览器关闭后进程仍由终端管理。网页启动的 MC 退出后保留遥测服务，可查看日志再重试。

### 总览中的控制权与发布频率

左侧“系统状态”分别显示原厂运控服务、原厂运动状态及控制权归属。真机 Env 在后台约每秒只读查询一次 MotionSwitcher 的 `CheckMode`。显示的是最近有效的模式和 Env 本地控制许可，不能证明底层有排他锁，也不覆盖其他 DDS 写入者。

| 原厂返回 | Env 本地许可 | 显示含义 |
|---|---|---|
| 非空，例如 `ai` | 否 | 宇树原厂 |
| 非空 | 是 | 控制权冲突，需核查 |
| 成功且模式为空 | 是 | Anakin 本地权限 |
| 成功且模式为空 | 否 | 未接管 |
| 失败、过期或来源不明确 | 任意 | 未知 |

原厂服务处于活动状态时，后台通过 G1 LocoClient 的 GetFsmId 只读查询运动状态。按[宇树 SDK 接口](https://github.com/unitreerobotics/unitree_ros2/blob/master/example/src/include/g1/g1_loco_client.hpp)，0 为零力矩，1 为阻尼，2 为下蹲，3 为坐下，4 为起立，500 对应 Start（行走模式）。模式不代表机器人此刻正在移动。查询失败显示不可用，未识别的编号保留原值。服务名 ai 可与零力矩等状态同时存在。

首个仪表显示 Anakin LowCmd 发布频率。用同一会话内 `sdk_publish_count` 的增量除以状态帧源时间差，统计约 1 秒。正常观测时应为 0 Hz。缺少足够新鲜样本时显示“—”。该值不包含原厂控制器的发布，也不能证明电机实际执行。总览不再用里程计 Z 值推断基座高度。网页控制面板中的目标高度仅代表设定值。

### 在网页查看 MC 日志

点击页头的 **MC 日志**，面板展示本次运行的启动信息、标准输出和错误。尚未启动 MC 时内容为空。打开时每 1.5 秒刷新，可取消跟随以查看较早的消息，按 Esc 关闭。网关只提供末尾最多 300 行、64 KiB 的文本，不能指定其他文件。日志读取和 MC 启动均限本机同源请求。

- 真机联合启动保存至 `log/real-<时间>/MC.log`。若网页启动失败，检查启动器消息、SDK 版本、依赖库和模型路径。未在 60 秒内发现状态发布端时，启动器回收这次启动的 MC，允许重试。
- 仿真联合启动保存至 `anakin_mc/log/run-<时间>/console.log`。仿真默认已启动 MC，仅显示日志入口。
- 独立 `--ui-only` 不读取其他进程的日志。独立 `--mc-only` 请查看终端打印的运行目录。

### 联合启动及独立调试

```bash
./em_run_true.sh --full         # 自动联启 MC，仍保持 Disarmed
./em_run_true.sh --status       # 查看本机 Env、MC 进程和网关健康状态
```

需要拆分排查时，可分别在三个终端执行下列命令。不要与联合入口重复运行。独立 UI 不管理外部 MC。

```bash
./em_run_true.sh --env-only
./em_run_true.sh --mc-only
./em_run_true.sh --ui-only
```

前两条执行真机网络与 DDS 检查。独立 UI 可在无机器人时启动，仅验证本机只读网关。可加 `--port 8877` 同时修改 HTTP 和 WebSocket 的端口，或用 `--rebuild-ui` 强制重新构建。

### 从另一个终端核对 ROS 2

```bash
source /opt/ros/humble/setup.bash
source anakin_sdk/install/anakin_sdk/local_setup.bash
export ROS_DOMAIN_ID=87 ROS_LOCALHOST_ONLY=1
ros2 topic list
ros2 topic hz /anakin/state
ros2 topic echo /anakin/input_state --once
ros2 topic info /anakin/inference_status
```

最后一项用于 MC 启动后的检查。“运行中”表示已发现进程及发布端，不代表已完成策略运动验收。

## 5. 人工验收

- [ ] G1 模型、29 个关节、IMU 和实时曲线持续更新，页面不在演示或历史模式。
- [ ] 遥控器状态显示 LIVE，四轴方向和数值正确，16 个按键可见。
- [ ] 仅在现场确认安全时核对按键高亮和松开复位。当前 G1 实测 L2、R2、F1、F3 分别为 `0x20`、`0x10`、`0x40`、`0x80`。这四键只用于显示。遥控器支持 `FE EF` 和带累加校验的 `55 51` 包头。
- [ ] 默认无 MC。网页启动后只出现一个 MC，Env 仍为 Disarmed，`execution_authorized=false`，`sdk_publish_count=0`。

## 6. 退出、恢复与排障

在启动终端按 Ctrl+C 清理该次启动的子进程，独立启动时分别退出。日志和生成配置在 `log/real-<时间>/`。退出不会自动撤销网口配置。需要恢复时执行：

```bash
./em_run_true.sh --restore-network --interface enp2s0
```

| 现象 | 优先检查 |
|---|---|
| 网口检查失败 | 物理载波、首个 IPv4、直连路由和目标地址 |
| Ping 通但没有 DDS | 地址顺序、SDK2 安装、网卡绑定、Domain 0 与发布端 |
| Env 没有连续状态 | 查看 ENV.log、observer.log，检查是否另有仿真或 Env 占用 Domain 87 |
| 页面缺少按钮 | 确认使用真机联合入口和当前端口，检查 UI.log，必要时用 `--rebuild-ui` 重启并强制刷新 |
| MC 无法启动 | 查看 MC.log，核对 SDK 锁、模型、运行依赖、现有进程和 Env 反馈 |
| UI 端口冲突 | 使用 `--status` 查占用，停止旧实例或指定新端口 |
