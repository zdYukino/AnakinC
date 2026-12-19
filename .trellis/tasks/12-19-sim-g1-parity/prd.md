# Anakin Sim 与 G1 真机行为对齐（A–E）

## 目标

在不连接真机的情况下，通过本机 SDK2 DDS、Env、MC 和 UI 验证与 G1 一致的启动、控制权、输入反馈和策略切换行为。仿真跳过物理网络及真机启动前检查，保留运行期保护。用户已确认 A–E，当前仅授权规划。

## 现状与证据

- 12 月 19 日隔离仿真实测，默认和 --real-checks 均能进入 FoundationLoco。默认允许跳过 Align，退出直接进入 Disarmed。后者经约 100 ms Damping 退出。两者均有 29 关节反馈，无有效遥控器帧。未实测真机接管。
- anakin_env/src/config.cpp:682-695 与 anakin_env/src/runtime.cpp:81 已支持仿真加载真机检查。anakin_env/src/authority.cpp:9-17 中模拟服务恒为空闲，:91-97 本地释放不会激活原厂服务。anakin_env/tests/authority.cpp:32-78 有可复用的异常测试场景。
- docs/real-robot.md:8-9,86,95-105 说明真机网页能启动 MC，不能发运动输入。原厂模式与本地许可分开判定。:151-152 记录实测遥控器协议。
- unitree_mujoco/simulate/config.yaml:9-12 默认关闭 Xbox 与 Switch 手柄适配。anakin_env/config/inputs.yaml:2-6,14 的 SDL 手柄和 LowState 遥控器是两路输入。模拟同一设备时须防止重复触发。
- sim.yaml 与 real.yaml 的里程计来源分别为 rt/sportmodestate 与 rt/odommodestate。仿真有物理引擎真值，真机缺少可靠基座高度。

## 已确认行为与验收

**B 初始与退出**  每次新启动模拟器，原厂 ai 占有，FSM 0 零力矩。请求 Align 后检查原厂状态，若被占用须请求释放并复查空闲才授予本地许可。正常退出仅释放本地许可，预期显示未接管，不调用 SelectMode。见 anakin_env/src/authority.cpp:297-307 和 anakin_env/tests/authority.cpp:445。

**C 网页权限**  仿真默认网页只读监控，允许启动 MC 和查看日志，网关禁止发布机器人输入。仅仿真显式指定 `--web-control` 时开放网页控制，仍需输入授权和状态机检查。真机入口不得因此开启网页控制。

**D 输入路径**  实体 Xbox 手柄和网页虚拟遥控器（鼠标与键盘）统一由 Anakin Sim 生成 LowState 无线遥控器原始帧，经 Env 真机解码器进入状态机与 UI。仅 --web-control 下开放网页虚拟遥控器。验收两种输入源的摇杆、按键、组合键和释放，同一操作不得再经 SDL 或网页直连路径重复触发。

| 项 | 要求 | 可观察结果 |
| --- | --- | --- |
| A 状态切换 | 默认复用真机状态机、输入门槛、超时和异常保护 | Disarmed 拒绝直接 Hold 或启动策略。满足条件后经 Align、Hold、Preparing 进入 FoundationLoco。主动退出经 Damping 回 Disarmed，发布计数停止增长 |
| B 控制权 | 模拟有状态的原厂服务，区分服务、FSM、网页输入与 Env 许可 | UI 能区分零力矩、阻尼、行走及未知。覆盖原厂占用、释放后复查、拒绝、超时和运行中丢失。未获许可不得发布运动指令。退出核对本地撤权与原厂状态，确认不自动恢复 |
| C 启动 | 对齐默认 Env 与 UI、网页拉起 MC 和 --full 联启流程 | 默认 Disarmed 且 MC 未启动，网页可启动并查看日志。联启等反馈就绪后启动 MC。两者均不自动接管，跳过真机预检且不访问真机 |
| D 遥控器 | 模拟原始遥控器帧并复用现有解码路径 | 四轴方向、16 键按下和松开、有效性及校验可验证。覆盖 FE EF 与 55 51，L2/R2/F1/F3 对应 0x20/0x10/0x40/0x80，仅显示 |
| E 通信 | 以真机接口为基准核对话题、字段、单位、坐标系、时钟及有效性 | 核验 LowState、LowCmd、双 IMU、里程计和 ROS2/UI 帧。记录 tick 连续性与发布频率，缺失值标记不可用，避免将仿真高度当作真机反馈 |

## 范围外

不建设通用故障注入平台（F），不模拟电机固件及底层执行保护（G）。不改变真机权限策略，不进行真机运动验收，不以仿真发布成功推断硬件执行。
