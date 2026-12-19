# FoundationLoco 部署与人工验收

FoundationLoco 是默认行走入口，旧 `asap_loco`、`asap_cr7` 保留独立选择。
程序仍从 **Disarmed** 启动，不会自动进入行走。本轮以当前下游 G1 MuJoCo
模型接通推理链路；站立、行走、速度范围和切换效果由用户人工验收，状态为
`manual_acceptance=pending_user`。

本轮一次采集在无支撑的 Disarmed 中自由下落，进入 Foundation 时已倒地；随后
切入 CR7 约 0.8 秒出现非有限模型输出并进入 Fault。站立效果、CR7 自然返回和
真实浏览器视觉操作仍待验收，详见文末本轮记录。

## 构建与正常启动

在 AnakinC 根目录执行。系统需准备 ROS 2 Humble、C++17 编译工具及 CMake
3.26+；详细系统依赖见[主 README](../README.md)。首次初始化使用
`./boostup.sh`，已有未提交改动的开发树应保留当前分支，不通过初始化脚本覆盖它。

```sh
./build.sh --jobs 4 --test
./em_run.sh --dry-run
./em_run.sh --sim
```

根构建按 SDK → ENV → MC 排序。MC 构建会自动从锁定源码拉取、构建 ORT
1.20.1、Pinocchio 3.8.0 及使用的传递依赖；不需要手动安装 ORT 二进制包或
Python 推理包。源码归档、源码树、构建、安装和日志保存在 `anakin_mc/.deps/`。
缓存重用前会验证来源、构建身份和内容，完整缓存可离线复用：

```sh
ANAKIN_DEPS_OFFLINE=1 ./build.sh --jobs 4 --test
python3 anakin_mc/scripts/setup_deps.py --check
python3 anakin_mc/scripts/verify_runtime_deps.py --prefix "$PWD/anakin_mc/install/anakin_mc"
```

`ANAKIN_SOURCE_CACHE` 可指向包含锁定文件名与校验和的源码归档目录；缺失、损坏
或不匹配会明确失败。第三方构建并行数用 `ANAKIN_DEPS_BUILD_JOBS` 和
`ANAKIN_ORT_BUILD_JOBS` 设置，默认各 2；与 MC 的 `--jobs` 独立。
安装内 `lib/anakin_mc/deps` 携带实际运行库闭包，源码锁和 provenance 随安装
保留，启动时验证。[完整源码构建说明](../anakin_mc/docs/source-dependencies.md)
说明了具体来源、工具和缓存规则。

模拟器单独正常构建，首次需按[安装说明](../unitree_mujoco/readme.md)准备
MuJoCo 3.3.6 和图形依赖：

```sh
cmake -S unitree_mujoco/simulate -B unitree_mujoco/simulate/build \
  -DCMAKE_PREFIX_PATH="${UNITREE_SDK2_PREFIX:-$PWD/thirdparty/unitree_sdk2-install}"
cmake --build unitree_mujoco/simulate/build --parallel 2
```

桌面显示需要向 GLFW 提供可用的 monitor 和 OpenGL 上下文，仅能连接 X server
还不够。无头环境需先准备可用虚拟显示，再按本机设置 `DISPLAY`、`XAUTHORITY`；
本文不固定显示编号。根启动器保持当前 `scene_29dof.xml`，不替换机器人动力学。

默认启动模拟器、ENV 和只读 UI，浏览器打开 <http://127.0.0.1:8877/> 并按需启动 MC。
实体手柄和虚拟 Joy 都经 LowState 回读。网页虚拟遥控器请用 `./em_run.sh --full --web-control` 并保留 auto。以下分别固定网页直连和手柄来源。

```sh
./em_run.sh --sim --full --web-control --input web
./em_run.sh --sim --full --input gamepad
```

网页先连接数据源，再点击“网页控制”获取控制租约。页面隐藏、失焦、断连或关闭
控制会释放输入；重连后需重新激活。来源切换会关闭移动开关。退出用 Ctrl+C，
根启动器清理本次启动的子进程。ENV 日志与模拟器输出位于
`anakin_env/log/run-*/`，MC 输出位于 `anakin_mc/log/run-*/console.log`。

## 模式、摇杆与配置

推荐人工操作顺序为 Disarmed → Align → Hold → FoundationLoco。Align 和 Hold
使用 checkpoint 的 29 关节默认姿态与 PD 参数。Align 默认用 2 秒插值，完成后
自动进入 Hold；Hold → 行走策略保留 10 个有效控制步预热和 10 步目标插值，
在 50Hz 策略频率下约 0.4 秒。正在运行的策略切换经过 Preparing/direct 事务，
完成需要匹配的新策略目标和当前事务 SDK writer 回执。

| 操作 | 实体手柄 / 虚拟 Joy | 网页状态选择 |
| --- | --- | --- |
| Align | L1 + R1 + X | Align |
| Hold | L1 + R1 + Up | Hold |
| 默认行走 | 仅 R1 + Down | FoundationLoco |
| CR7 | 仅 R1 + Up | ASAP CR7 |
| 旧行走策略 | 保留显式动作 `asap_loco`，无新增组合键 | ASAP Loco |
| 移动开关 | 无肩键 + Left | 移动开关 / 虚拟 Joy |
| Disarmed | L1 + R1 + Down | Disarmed |
| 紧急停止 | A 或 B，任意肩键组合 | 紧急停止 |
| 清除 Fault | L1 + R1 + Y | Clear fault |

普通组合精确匹配肩键；L1+R1 不会触发“仅 R1”的动作。按键需先松开再按，
才能产生新请求。网页灰色按钮表示 ENV 当前不允许该入口，执行时仍会重新检查。
更完整的输入与权限语义见[ENV 独立运行说明](../anakin_env/docs/standalone-operation.md)。

CR7 完成后自动请求 FoundationLoco，清零速度并屏蔽此前保持的摇杆命令。
先把摇杆回中，再次推动才恢复移动。旧 ASAP Loco 仍保留自己的观测、历史、
动作缩放和 PD 配置；胸部传感器异常不会自动切换到旧策略。

FoundationLoco 默认每轴范围为前后 `vx ∈ [-2,+2] m/s`、横移
`vy ∈ [-2,+2] m/s`、转向 `yaw ∈ [-1,+1] rad/s`。输入参数在
`anakin_env/config/inputs.yaml` 的 `motion.policy_overrides.foundationloco`：

```yaml
foundationloco:
  height_control: false
  velocity_axes:
    forward: {axis: left_y, scale: 2.0}
    lateral: {axis: left_x, scale: -2.0}
    yaw: {axis: right_x, scale: -1.0}
```

横移与转向的负号是手柄轴到逻辑指令的映射。FoundationLoco 不消费高度指令，
UI 在该模式禁用高度控件。checkpoint 训练最终范围为 vx `[-2,3]`、vy `[-1,1]`、
yaw `[-0.7,0.7]`，当前横移与转向默认值按用户要求设置，能力仍待人工确认。
参数只在启动时加载：修改源码配置后重建 ENV，或用 `--input-config /绝对路径/inputs.yaml`
明确选择自定义文件；不是热更新。模式和时序可用 `--config` 指定同模式 YAML。

## 直接胸部 IMU 与版本

SDK 使用 schema 4：`anakin.g1.canonical29.v4`。`RobotStateFrame.imu` 继续表示
pelvis；新增 `torso_imu` 直接来自官方 `rt/secondary_imu`，frame 为
`imu_in_torso`，安装在 `torso_link`，局部位置 `[-0.03959,-0.00224,0.14792] m`、
局部旋转为单位四元数。FoundationLoco 直接读取胸部姿态和局部 rad/s 角速度，
不会以 pelvis 或 FK 重建值替代它。Pinocchio 只负责训练契约的五点 FK。

ENV 在每个有效关节接收样本上冻结最近一次胸部接收数据。其原接收时间不会因
重用或重新组帧刷新；MC 再加上自己持有该帧的单调时间。初值和配置入口为
`anakin_env/config/sim.yaml`、`real.yaml` 的：

```yaml
guards:
  torso_imu_max_age_ms: 20
  torso_joint_max_skew_ms: 10
```

这表示有界接收时间配对，不代表严格同一物理步或硬件采样时间戳。运行诊断
`anakin_env/torso_imu` 给出 source、frame/mount、接收序号、age、skew 和预算。
无胸部数据时拒绝进入 FoundationLoco；Preparing 有限超时，活动 Foundation
胸部数据缺失、损坏或过期会明确 Fault，最终 SDK 写入前再检查。
该要求在宽松仿真守卫下仍生效。pelvis 数据和旧策略的接入条件保留。

SDK 变更必须先构建 SDK，再重建 ENV、MC；不得混用旧消息二进制。
最终交付时两个消费者的 `anakin_sdk.revision`、安装 metadata、父仓 gitlink
必须指向真实 SDK 提交。开发期同一 dirty tree 的构建只记录其 base HEAD，
不能用该 HEAD 代替未提交改动的内容身份。

## checkpoint、部署包与机器人差异

模型任务为 `Unitree-G1-AMP-Flat`，profile 为 `g1_sim2real_v2`，部署包位于
`anakin_mc/assets/models/g1/foundationloco`，构建后安装到同包资源目录。
[manifest](../anakin_mc/assets/models/g1/foundationloco/manifest.json)记录来源提交、
实际源码文件摘要、依赖版本、训练命令范围和所有文件摘要。

| 交付物 | SHA256 |
| --- | --- |
| `model_29999.pt` | `5044886b07eef35d1e2061dd2f9c17e48afea98581987ae14f56e6b70e542c8c` |
| `policy.onnx` | `cbcff047b11944cb048e886bb52ed1ecbf327b6dd0c6b23bab40016c8ed147e5` |
| `policy.observations.json` | `914ac399bcb7cfb1d12898289e323bbd291eeae89821616a154c3ef9c3192433` |
| `kinematics.urdf` | `1a53e061b779eed7ac14cb75662e41e4922f7fad781878db5d45f1b45890bc21` |

ONNX 输入为 `float32[1,666]`，输出为 `float32[1,29]`。每帧 111 维，六帧按
从旧到新排列，首个有效帧回填六次；checkpoint 归一化嵌入 ONNX 一次，逐关节
动作尺度、默认姿态与 Kp/Kd 来自契约。部署动作无额外策略裁剪。

五点按 `left_wrist_roll_link`、`right_wrist_roll_link`、`left_ankle_pitch_link`、
`right_ankle_pitch_link`、`waist_roll_link` 排列，表示相对 pelvis link 原点、
在 pelvis 轴系中的米制坐标。固定训练几何 URDF 是观测模型，不是下游仿真器的
动力学模型；运行不依赖训练 checkout。

当前部署保留原下游机器人，只修正胸部 IMU site。训练与下游的腰部/肩部几何、
质量、被动动力学、接触与电机限幅不同，例如 torso 质量分别为 7.818kg 与
9.598kg。训练匹配的 FK 数值对齐与当前机器人闭环效果分别验证；不能通过替换
plant、提高限幅或换 checkpoint 来声明当前部署成功。

## 采集模拟器内的命令收包证据

`SDK Write` 成功表示本地发布完成。新增可选诊断从**实际模拟器进程**的 LowCmd
subscriber 缓存读取命令，在原互斥锁内、写入 `mj_data.ctrl` 后记录。它证明收到
并映射到模拟器控制输入，不代表执行器实际接受、限幅后力矩或行走质量。
默认关闭，开启时指定可写文件的绝对路径；文件在模拟器构造时截断，父目录应已存在。

下面用正常根入口限定一次 45 秒采集；可在窗口内通过网页进行所需操作。
45 秒只是采集窗口，不是稳定性验收门槛。到期 `timeout` 返回 124 是预期停止方式。

```sh
capture_dir=$(mktemp -d "$PWD/anakin_mc/log/foundationloco-capture.XXXXXX")
timeout --signal=INT --kill-after=5s 45s env \
  ANAKIN_SIM_COMMAND_TRACE="$capture_dir/sim-receipts.jsonl" \
  ./em_run.sh --sim --full --web-control --input web \
  --mc-ros-arg=-p --mc-ros-arg="trace_jsonl:=$capture_dir/mc-inference.jsonl"
```

`sim-receipts.jsonl` 的成功事件为 `sim_lowcmd_applied`，包括 `steady_ns`、
`sim_time`、缓存 `crc`、记录序号以及 SDK 顺序的 `motor_mode/q/dq/tau/kp/kd`、
`measured_q/measured_dq/applied_ctrl`；G1 每个数组 29 项。仅在缓存 CRC 非零且
变化时写入并立即 flush，初始零缓存不算收包。相同 CRC 的重复应用不增加记录，
因此记录数不是 DDS 包数或物理控制步数。`applied_ctrl` 是本次 bridge 计算后
写入 MuJoCo 的控制输入，物理限幅和反馈另行观察。

MC trace 提供 `state_seq/epoch/target_seq`、直接 torso 来源与接收时间指标、
五点 FK、666 维 observation、29 维 raw action 和发布目标。把它与 ENV 的当前
事务 SDK publication 字段、模拟器 CRC/参考角/测量反馈一并核对，才能覆盖整条链。
仿真 `steady_ns` 是本地单调时间，`sim_time` 是记录时模拟时间，均不是机器人
硬件采样时间。诊断遇到非有限值会写 `sim_command_trace_error` 并停用追踪；
文件写失败也在模拟器日志明确报错。任何 error 记录都不能作为成功收包证据。

可只运行诊断格式检查，完全不启动 DDS、模拟器或硬件：

```sh
python3 unitree_mujoco/tests/command_trace.py
```

## 本轮记录与人工检查

| 项目 | 当前状态 |
| --- | --- |
| 源码依赖与代表性数值对齐 | 见[部署任务证据](../.trellis/tasks/11-08-foundationloco-anakin-deployment/research/)和各子任务记录 |
| 模拟器命令追踪格式/默认关闭检查 | [已通过](../.trellis/tasks/11-08-foundationloco-anakin-handoff/research/command-trace-validation.json) |
| 正常入口的本机软件链路 | [已通过](../.trellis/tasks/11-08-foundationloco-anakin-handoff/research/runtime-chain-validation.json)：71 个 Foundation 样本全部匹配模拟器收包；源停顿故障链路通过 |
| 最终 SDK 提交、消费者锁与父仓版本收敛 | [已验证](../.trellis/tasks/11-08-foundationloco-anakin-handoff/research/release-validation.json)，统一重建及安装身份检查通过 |
| 用户人工验收 | `pending_user` |

第三次正常入口采集得到 71 个 Foundation 样本，每个包含有限的 666 维历史、
29 维动作/参考和 15 个 FK 坐标。1039 条模拟器 receipt 中匹配到全部 71 个发布
目标；目标缩窄到 SDK float32 后误差为 0，Kp/Kd 与导出参数逐项一致，bridge
映射到 `mj_data.ctrl` 的 PD 公式误差为 0。胸部最大接收 age 为 4.610011ms，
加 MC 本地持有时间后最大 8.520209ms，最大接收 skew 为 4.519391ms，均在
实际配置的 20/10ms 内。见[代表样本](../.trellis/tasks/11-08-foundationloco-anakin-handoff/research/runtime-chain-representative.json)
及完整关联报告；这些数值证明本次软件链路，不代表站立/行走稳定性。

已观察到的本机运行限制必须随成功采集一并保留：一次正常根入口采集进入了
Foundation active，取得 72 个 666/29 推理记录、1483 次以上 SDK 发布和 1029 条
模拟器收包记录；该次非支撑 Disarmed 下机器人自由下落，Foundation 进入时
`base_z` 约 0.06m，处于倒地姿态。随后旧 ASAP Loco 和 CR7 都曾确认 active，
CR7 约 0.8 秒时 previous-action 递归增大到约 `1e37`，MC 报
`Nonfinite model output`，ENV 进入 Fault。真实 CR7 自然返回没有通过验收；
返回/回中逻辑的离线测试和本次实际运行结果分别记录。保留 legacy 原数值行为及
当前下游机器人，后续成功样本不能替代这次失败记录。

本轮自动工具未能打开可用浏览器，真实网页视觉操作尚未验证；UI 的代码检查和
live gateway 数据检查应另行记录，不能据此填写浏览器人工验收通过。

Foundation-only 第三次采集通过正常根入口完成 Align → Hold → Preparing →
Foundation active，并在 `sim.strict_deadlines=false` 下暂停模拟器数据源，观察到
明确的 torso lost → Fault；恢复数据后保持 Fault，显式 Clear fault 后回到
Disarmed，Fault 后 SDK 发布计数停止在 1843。该操作同时暂停 lowstate 和
secondary；只有 secondary 停止的过期行为由独立 task04 DDS 夹具验证。
本机原始输出保留在 `anakin_mc/log/foundation-live-20261108-3/`，包括
driver-summary、MC trace、模拟器 receipt、web telemetry 和 launcher 日志。
第二次 CR7 失败记录保留在 `foundation-live-20261108-2/`；首次显示环境无 monitor
而启动失败的记录保留在 `foundation-live-20261108-1/`。代表样本与摘要随关联报告
保留，后续成功采集不删除或改写前述失败结果。

面向本次交付的[人工验收交接记录](../.trellis/tasks/11-08-foundationloco-anakin-deployment/manual-acceptance.md)
汇总软件证据、原始采集版本、最终本地交付身份和用户检查项。

人工检查时记录实际命令、配置、日志目录和机器人表现：

- 启动保持 Disarmed；Align/Hold 的姿态和过渡符合预期。
- Foundation 能从直接胸部数据持续推理；先观察静止，再按需检查前后、横移、转向。
- 通过 UI 分别选择 FoundationLoco、ASAP Loco、CR7，观察 Preparing 和实际完成。
- CR7 完成返回 Foundation，保持旧摇杆输入时速度为零，回中再推动后恢复。
- 胸部数据缺失/过期明确失败，Fault 信息可见；清除故障不自动重新授权行走。
- 停止、退出和输入来源丢失行为符合使用预期；记录尚未满意的站立/步态/切换表现。

软件链路记录与人工质量结论分开填写。没有本轮真机上电结果，也没有将长时间稳定
行走、全速度包络或固定重复次数作为已完成的验收结论。

## 最终本地交付身份

用户已确认本地提交。训练导出来源已刷新，策略、观测契约、URDF 与参考样本摘要保持不变；SDK schema4 与两个消费者的源码锁、安装 revision 完全一致。最终统一构建通过 ENV26/26、MC8/8；安装运行库闭包校验和正常启动预检通过。

| 仓库 | 最终提交 |
| --- | --- |
| `AUSIM_mjlab_amp` | `a230e9e8a7747fdf55aa9f9649ff3d2d1d4097a0` |
| `anakin_sdk` | `d5b3554404353973bd604789866a953ca6258e25` |
| `anakin_env` | `741d78dad0250648952d63fc7122b97b43ec3c31` |
| `anakin_mc` | `a3915099103a11ced87043da154b78ad7b914207` |
| `unitree_mujoco` | `396602669068cd15b5557a76287961f22984291b` |

父仓提交固定上述四个子仓 gitlinks，可在 AnakinC 根用 `git rev-parse HEAD` 查看当前父版本。完整记录见[最终版本验证](../.trellis/tasks/11-08-foundationloco-anakin-handoff/research/release-validation.json)。原有训练报告与 UI 工作保留，未纳入本次部署提交；35 项 UI 测试另在仅应用本次补丁的干净 HEAD 上通过。原始采集及失败记录保留，人工验收继续为 `pending_user`。
