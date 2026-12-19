# 2026-12-19 仿真验收记录

测试使用虚拟显示、lo SDK 41、ROS 177、UI 8877，真机服务保持原状。所有状态切换与故障注入仅作用于本机模拟器。操作与复跑命令见 [仿真说明](../../../../../docs/sim-parity.md)。

## 结果

| 范围 | 验证结果 |
| --- | --- |
| A | 两个可控组合均通过 Disarmed → Align → Hold → Preparing → FoundationLoco → Damping → Disarmed。重建 MC 后追加联启测试，Align 许可后约 2 秒，Preparing 约 418 ms，退出阻尼约 102 ms。退出后发布计数稳定在 2483。 |
| B | 启动为 ai / FSM 0。通过网关核对 1、500、0。正常接管有 ReleaseMode 与空闲复查。拒绝和超时均 Fault 且发布 0 条。Align 中模拟服务重新占有时 Fault，计数在 358 停止增长。正常退出后未恢复 ai。 |
| C | 四种参数组合均通过。只读拒绝网页输入，MC 可重复请求且单实例，日志可读。--full 等待就绪。启动器与真机入口离线回归通过。 |
| D | 经 WebSocket → 模拟器 → LowState → Env → UI 回读四轴、L2/R2/F1/F3 和策略组合键。SDL 虚拟设备测试覆盖 16 键、校验、断连和防重放。 |
| E | 状态序列和 tick 递增，29 关节与躯干 IMU 更新，validity 含关节、IMU、指令、里程计和躯干 IMU。独立 ROS 178 / SDK 42 的 rc-loss 测试采集 2470 条指令，36 条规范目标匹配，异常 0，授权前写入 0，丢输入时速度归零并保留策略。 |

## 验证范围

- ANAKIN_DEPS_OFFLINE=1 ./build.sh --jobs 2 --test 通过，Env 26 项，MC 8 项。模拟器 CTest、根仓 orchestration 和 unitree_setup、真机启动与网络模拟测试 10 项通过。
- TypeScript、生产构建、46 项 Vitest 和 54 项 Python 网关测试通过。为避开系统 ROS launch_testing 与 pytest 的版本冲突，禁用外部插件自动加载。三个仓库 git diff --check 通过。
- [自动验收脚本](../../../../../tests/sim_acceptance.py) 的 7 个场景均通过。下方摘录为本次实测，计数不构成性能门槛。
- 当前未连接 Xbox，未验证实体按键与手感。浏览器自动化环境没有可操作的浏览器，网页验证覆盖组件、HTTP、WebSocket 和实际进程链路，未做浏览器视觉走查。未验收站立行走质量或真机运动。仿真原厂服务为本地模拟。仿真发生服务冲突时会撤权，真机现有服务观测仍为只读。
- 交付会话重新启动为 --web-control，原厂 ai / 0，Env Disarmed，MC stopped，无网页租约，LowCmd 0。采样时 tick 从 4646 到 5832，state_seq 从 1512 到 1968。

```text
TEST ./em_run.sh --port 8877
PASS FSM 1, 500, 0
MC stopped → running, logs available
PASS read-only, zero writes
TEST ./em_run.sh --port 8877 --full
PASS FSM 1, 500, 0
MC running → running, logs available
PASS read-only, zero writes
TEST ./em_run.sh --port 8877 --web-control
MC stopped → running, logs available
align remote 0
hold remote 1004
preparing remote 1309
foundationloco remote 1511
damping remote 2426
disarmed remote 2471
PASS virtual remote, authority, policy, release 2471 writes 229 snapshots
TEST ./em_run.sh --port 8877 --full --web-control
MC running → running, logs available
align remote 0
hold remote 995
preparing remote 1298
foundationloco remote 1502
damping remote 2402
disarmed remote 2449
PASS virtual remote, authority, policy, release 2449 writes 229 snapshots
TEST ./em_run.sh --port 8877 --web-control denied
MC stopped → running, logs available
fault remote 0
PASS denied fault, final writes 0
TEST ./em_run.sh --port 8877 --web-control timeout
MC stopped → running, logs available
align remote 0
fault remote 0
PASS timeout fault, final writes 0
TEST ./em_run.sh --port 8877 --web-control lost
MC stopped → running, logs available
align remote 0
fault remote 358
PASS lost fault, final writes 358
```
