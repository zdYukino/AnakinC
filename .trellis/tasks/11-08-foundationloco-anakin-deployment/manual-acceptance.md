# FoundationLoco 人工验收交接 — 2026-11-08

软件链路：**passed_foundation_software_chain**。
用户人工验收：**pending_user**。
最终 SDK 提交、消费者 revision locks、父仓 gitlinks 和统一重建：
**passed_release_content**，见最终版本验证记录。没有真机上电结果。

## 可运行入口与身份

在 AnakinC 根目录使用 [FoundationLoco 部署手册](../../../docs/foundationloco-deployment.md)
中的构建和启动命令：

```sh
./build.sh --jobs 4 --test
./em_run.sh --dry-run
./em_run.sh --sim
```

MC 自动从锁定源码准备 ORT、Pinocchio 及传递依赖，缓存位于 `anakin_mc/.deps/`，
来源和构建身份随安装保留。完整缓存可设置 `ANAKIN_DEPS_OFFLINE=1`；
[源码锁](../../../anakin_mc/cmake/dependencies.lock.json)与
[来源说明](../../../anakin_mc/docs/source-dependencies.md)列出实际版本、内容校验及运行库闭包。
模拟器需按手册正常编译 MuJoCo 3.3.6，并提供可用 monitor/OpenGL；本机采集使用
独立虚拟显示 `:98`，没有修改用户原显示。首次 `:0` 可连接但无 monitor，GLFW
启动失败；显示编号不是正常使用时的固定要求。

SDK schema 为 `4 / anakin.g1.canonical29.v4`，执行契约为
`g1_sdk_pd_v1 / PD_REFERENCE`，Foundation 参数注册于 `g1_deployment_v1`。
模型基线 `model_29999.pt`、任务 `Unitree-G1-AMP-Flat`、profile `g1_sim2real_v2`，
checkpoint SHA256 为
`5044886b07eef35d1e2061dd2f9c17e48afea98581987ae14f56e6b70e542c8c`；
部署 ONNX SHA256 为
`cbcff047b11944cb048e886bb52ed1ecbf327b6dd0c6b23bab40016c8ed147e5`。
[部署 manifest](../../../anakin_mc/assets/models/g1/foundationloco/manifest.json)
记录训练导出来源提交、实际源码摘要、URDF/契约/参考样本摘要和导出选项。

采集时四个子仓均有未提交修改，以下只是 base HEAD，不是最终交付提交：

| 子仓 | 采集时 base HEAD | 状态 |
| --- | --- | --- |
| SDK | `0f405a08f9a97f74ba0744d2cae0ce0688f47193` | dirty，schema/profile 已重建 |
| ENV | `fba790cddf03c27165b8fe3b811e04b46c98279e` | dirty，SDK4 消费方已重建 |
| MC | `68d6536acaebc37fbe2798bab44e0f6bb39e244f` | dirty，SDK4 与源码运行库已重建 |
| Unitree MuJoCo | `1eb6642e3f3fdfb7fb13a9794fd6a2dd93ea0e7d` | dirty，胸部 site/收包诊断已构建 |

上述表格只记录原始采集时的 base HEAD。用户已确认本地提交，SDK 与消费者锁已收敛到真实提交并完成统一重建；最终交付身份如下。原始采集与最后的版本/安装检查分别保留。

| 仓库 | 最终提交 |
| --- | --- |
| `AUSIM_mjlab_amp` | `a230e9e8a7747fdf55aa9f9649ff3d2d1d4097a0` |
| `anakin_sdk` | `d5b3554404353973bd604789866a953ca6258e25` |
| `anakin_env` | `741d78dad0250648952d63fc7122b97b43ec3c31` |
| `anakin_mc` | `a3915099103a11ced87043da154b78ad7b914207` |
| `unitree_mujoco` | `396602669068cd15b5557a76287961f22984291b` |

完整结果见[最终版本验证](../11-08-foundationloco-anakin-handoff/research/release-validation.json)。父仓通过 gitlinks 选择这四个子提交，当前父版本可用 `git rev-parse HEAD` 查看。原有训练报告与 UI 工作保持，人工质量结论仍为 pending_user。

## 已取得的软件证据

[本机完整链路报告](../11-08-foundationloco-anakin-handoff/research/runtime-chain-validation.json)
和[代表样本](../11-08-foundationloco-anakin-handoff/research/runtime-chain-representative.json)
保留命令、字段、匹配结果和原始文件 SHA256。原始输出在
`anakin_mc/log/foundation-live-20261108-3/`，包含 `driver-summary.json`、
`mc-trace.jsonl`、`sim-receipt.jsonl`、`web-telemetry.jsonl`、`launcher.log`。
以下为既有采集命令记录；重新采集使用手册中的新目录，保留旧证据：

```sh
ANAKIN_SIM_COMMAND_TRACE="$PWD/anakin_mc/log/foundation-live-20261108-3/sim-receipt.jsonl" \
  ./em_run.sh --sim --input web --mc-ros-arg=-p \
  --mc-ros-arg="trace_jsonl:=$PWD/anakin_mc/log/foundation-live-20261108-3/mc-trace.jsonl"
```

以上路径标识既有证据，重新采集请按手册使用新的目录，避免截断旧文件。
构建/检查结果包括 ENV 26/26、MC 源码依赖路径 8/8、UI 测试/类型/构建检查；
诊断的[正常模拟器构建记录](../11-08-foundationloco-anakin-handoff/research/simulator-command-trace-build.json)
与[独立格式/默认关闭检查](../11-08-foundationloco-anakin-handoff/research/command-trace-validation.json)
也已保留。代表性 FK/观测/动作数值对齐由各前置任务记录，运行不引用训练 checkout。

本机第三次采集的结果为：

- 初始 Disarmed，显式 Align → Hold → Preparing → Foundation active。
- 71 个 Foundation 样本全部包含有限的 666 维历史、29 维动作/PD 参考、五点共 15 维 FK。
- 1039 条模拟器收包记录中，71/71 发布目标匹配实际 subscriber 缓存映射；
  SDK float32 目标误差 0，Kp/Kd 与导出逐项一致，bridge PD 映射公式误差 0。
- 直接胸部来源为 `rt/secondary_imu / imu_in_torso / torso_link`。
  最大接收 age 为 4.610011ms，加 MC 持有后最大 8.520209ms；最大 skew 为 4.519391ms，
  在实际 20/10ms 预算内。小速度指令约 `[0.2,-0.2,-0.1]`，高度动作禁用。
- `sim.strict_deadlines=false` 时暂停本次启动的模拟器，出现明确 torso lost → Fault；
  SDK 发布计数停止在 1843。恢复源后保持 Fault，显式 Clear fault 后回到 Disarmed。

这次源暂停同时停止 lowstate 和 secondary，不能描述成只断胸部传感器。
独立 task04 [DDS 传输证据](../11-08-foundationloco-torso-imu/research/runtime-transport-validation.json)
另行覆盖仅 secondary 停止的原接收时间过期，以及 malformed-secondary 与 legacy 隔离。
模拟器 receipt 证明真实进程收到并写入 `mj_data.ctrl`，不证明限幅后执行器行为或硬件效果。

## 保留的失败与能力边界

第二次三模式采集保留在 `anakin_mc/log/foundation-live-20261108-2/`：
无支撑 Disarmed 中机器人自由下落，进入 Foundation 时 `base_z≈0.06m`，已倒地。
之后旧 ASAP Loco 和 CR7 均确认 active，但 CR7 约 0.8 秒时 previous-action
递归增大到约 `1e37`，MC 报 `Nonfinite model output`，ENV 进入 Fault。
真实 CR7 自然完成/返回没有通过验收；离线返回/回中逻辑通过，不替代实际切换质量。
首次无 monitor 的启动失败保留在 `foundation-live-20261108-1/`。后续成功采集没有
删除或覆盖这些失败。当前机器人动力学和 legacy 数值行为保留，未换 plant 或策略。

这次软件链路采集没有证明站立稳定、行走稳定、自起身或完整速度包络。训练匹配 URDF
与保留的下游机器人存在几何、质量、限幅和被动动力学差异；例如 torso 质量为
训练 7.818kg、下游 9.598kg。Foundation 的横移 ±2m/s、转向 ±1rad/s 按用户要求配置，
超出 checkpoint 的训练横移 ±1m/s、转向 ±0.7rad/s 区间，能力由用户评估。

浏览器工具没有可用 browser，iab 打开失败；UI 代码检查与 live gateway 数据契约
通过，真实网页视觉/WebGL 操作仍待人工检查。没有硬件上电或硬件校准验收。

## 用户人工检查项

- [ ] 从手册正常根入口构建和启动，确认初始 Disarmed。
- [ ] 检查 Align/Hold 的 Foundation 默认站姿、PD 和过渡效果。
- [ ] R1+Down 或 UI 选择 Foundation，检查 Preparing/Active、直接胸部数据和实际机器人表现。
- [ ] 按需逐步评估静止、前后/横移 ±2m/s、转向 ±1rad/s；记录实测可用范围。
- [ ] 确认 Foundation 高度控件禁用、速度与 20/10ms 接收时间预算可配置。
- [ ] 显式 UI 选择旧 ASAP Loco，R1+Up 或 UI 选择 CR7；评估在当前机器人上的表现。
- [ ] 对 CR7 自然完成、返回 Foundation、速度清零、摇杆回中后重新运动给出实际结论。
- [ ] 检查停止、Fault、清除故障和胸部异常处理，确认不会静默替换数据源/策略。
- [ ] 在真实浏览器检查网页控制、状态可用性、租约与显示效果。
- [ ] 用户填写通过、需要修复或暂缓，并注明配置、日志和观察。

人工结论：**pending_user**。这些是手动检查项，不是长时间运行或固定次数的自动门槛。
真机上电验证另立任务。
