# AnakinC

Anakin 部署版本的统一管理仓库。Git submodule 固定 SDK、执行环境、模型控制器和 Unitree MuJoCo 的提交；父仓负责初始化、构建顺序和联合启动。

首版支持 Ubuntu 22.04 x86_64、ROS 2 Humble。使用原生 CMake，保留 ROS 2/ament 接口与运行通信。

## 快速开始

```sh
git clone https://github.com/zdYukino/AnakinC.git
cd AnakinC
./boostup.sh
./build.sh --test
./em_run.sh
```

`boostup.sh` 按父仓锁定的提交初始化 submodule、检查系统依赖，并调用 MC 的源码依赖准备器，自动校验、拉取并构建 ORT 1.20.1、Pinocchio 3.8.0 及使用的传递依赖。未检测到 Unitree SDK2 时会从官方仓库拉取并安装到 `thirdparty/`，再次执行会复用本地安装；有未提交子仓改动时停止，干净子仓则更新到部署锁。无需 `git submodule update --remote`。

仿真入口默认启动 G1 MuJoCo、Disarmed Env 和只读网页。打开 [仿真 UI](http://127.0.0.1:8877/)，连接 `ws://127.0.0.1:8877/ws` 后可启动 MC 并查看日志。网页控制需显式开启。首次启动 UI 可能安装依赖并构建前端。Ctrl+C 或 SIGTERM 清理本次启动的子进程。详见[仿真操作及自动验收](docs/sim-parity.md)。

仿真开发直接执行 `./em_run.sh`，默认不单独运行安装预检，也不访问真机网络。显式 `--dry-run` 可检查安装。真机使用 [G1 真机连接与运行手册](docs/real-robot.md) 和 `./em_run_true.sh`，默认检查网络及 DDS，启动 Env 与只读 UI，在网页中按需启动 MC。根目录不再提供独立 UI 脚本。

默认行走入口为 FoundationLoco，保留 ASAP Loco 和 CR7；启动仍处于 Disarmed。
构建、Align/Hold、模式切换、胸部 IMU、速度配置及人工验收步骤见
[FoundationLoco 部署手册](docs/foundationloco-deployment.md)。

首次使用还需按 [Unitree MuJoCo 安装说明](unitree_mujoco/readme.md) 准备 MuJoCo 3.3.6 和模拟器系统依赖，然后编译模拟器。若 `boostup.sh` 自动安装了 Unitree SDK2，请将其安装前缀加入 CMake 搜索路径：

```sh
ln -s ~/.mujoco/mujoco-3.3.6 unitree_mujoco/simulate/mujoco
cmake -S unitree_mujoco/simulate -B unitree_mujoco/simulate/build \
  -DCMAKE_PREFIX_PATH="${UNITREE_SDK2_PREFIX:-$PWD/thirdparty/unitree_sdk2-install}"
cmake --build unitree_mujoco/simulate/build --parallel 4
```

```sh
./build.sh mc --jobs 4 --test           # SDK → MC
./build.sh env --build-type Release    # SDK → ENV
./build.sh sdk                         # 只构建 SDK
./em_run.sh --dry-run                  # 检查安装并显示命令，不启动节点
./em_run.sh --full                     # 收到反馈后自动启动 MC
./em_run.sh --web-control              # 开放网页控制及虚拟遥控器
./em_run.sh --full --web-control       # 自动启动 MC 并开启网页控制
./em_run.sh --sim --real-checks         # 仿真回环 + 实机状态机和检查
./em_run.sh --no-simulator             # 使用已启动的仿真器
./em_run.sh --no-ui                    # 不启动 UI
./em_run_true.sh                       # 真机 Env + 只读 UI，MC 按需启动
./em_run_true.sh --full                # 真机 Env + MC + 只读 UI
```

真机启动器使用 `--interface` 选择网卡，默认 `enp2s0`。仿真启动器读取所选安装或 `--config` 的 `transport.ros_domain`，保证 MC 与 ENV 一致；SDK DDS domain 与 ROS domain 是两套编号。默认仿真使用 SDK `lo/domain 41`、ROS `domain 177`。

`--sim --real-checks` 仍只使用仿真回环，从安装目录的 `real.yaml` 加载状态转换、守卫和时序；默认已经启用这些检查。权限请求经过相同的本地异步流程，但使用模拟服务，不访问机器人的权限服务。要验证自定义实机规则，可增加 `--real-config /absolute/path/robot-real.yaml`。发起受控状态请求时需要新鲜的主输入；输入断连时清零运动指令并保留当前状态。仿真 reset 导致的 tick 回退、坏反馈等仍按 real 规则处理。

如需单独启动模拟器，可使用对应的 G1 29 自由度场景。下列命令仅供独立查看场景。联合控制还需[私有服务套接字](docs/sim-parity.md)。本地安装 SDK2 时，先将其 `lib` 加入动态库路径：

```sh
export LD_LIBRARY_PATH="${UNITREE_SDK2_PREFIX:-$PWD/thirdparty/unitree_sdk2-install}/lib:${LD_LIBRARY_PATH:-}"
./unitree_mujoco/simulate/build/unitree_mujoco \
  -r g1 -i 41 -n lo -t 1 \
  -s "$PWD/unitree_mujoco/unitree_robots/g1/scene_29dof.xml"
```

联合启动会为模拟器设置 Unitree 动态库路径。模拟器的安装、启动、摆正与 reset 由用户管理。ENV 输入、状态和实机操作见 [独立运行说明](anakin_env/docs/standalone-operation.md)。

## 目录与独立使用

```text
AnakinC/
├── boostup.sh / build.sh / em_run.sh / em_run_true.sh
├── thirdparty/              # 自动安装的 Unitree SDK2（不纳入 Git）
├── scripts/                 # 初始化检查和联合启动实现
├── tests/                   # 使用假子进程的编排回归
├── anakin_sdk/              # submodule；消息、服务和合同
├── anakin_env/              # submodule；执行、输入与 SDK 通信
├── anakin_mc/               # submodule；推理、部署包与 .deps/ 源码依赖
└── unitree_mujoco/          # submodule；官方 G1 仿真器
```

每个子仓的原生 CMake 产物位于 `build/子仓名/`，安装位于 `install/子仓名/`，构建日志位于 `log/`。ROS 日志也位于对应子仓；联合启动时 MC 输出写入 `anakin_mc/log/run-*/console.log`，ENV 输出保留在终端。主仓根目录不会生成 `build/`、`install/`、`log/`。

单仓不需要 AnakinC 的脚本。使用自动安装的 SDK2 时，单独构建或启动 ENV 前先设置 `export UNITREE_SDK2_PREFIX=/path/to/AnakinC/thirdparty/unitree_sdk2-install`：

```sh
/path/to/anakin_sdk/build.sh
ANAKIN_SDK_PREFIX=/path/to/anakin_sdk/install/anakin_sdk /path/to/anakin_env/build.sh --test
ANAKIN_SDK_PREFIX=/path/to/anakin_sdk/install/anakin_sdk /path/to/anakin_mc/build.sh --test

ANAKIN_SDK_PREFIX=/path/to/anakin_sdk/install/anakin_sdk /path/to/anakin_env/em_run.sh --sim
ANAKIN_SDK_PREFIX=/path/to/anakin_sdk/install/anakin_sdk /path/to/anakin_mc/em_run.sh
```

ENV 单独入口沿用默认 `real`；父仓联合入口默认 `sim`。单仓默认使用相邻 `../anakin_sdk/install/anakin_sdk`，从自己的安装目录运行；正常构建和启动不引用旧 `anakin_cpp_ws` 或研究仓 `Anakin/assets`。

## 系统依赖与覆盖

初始化不会执行 sudo，也不会安装系统软件包。需要先配置 ROS 2 Humble 软件源并安装开发依赖，例如：

```sh
sudo apt install build-essential cmake git curl patch python3 python3-yaml \
  libyaml-cpp-dev libsdl2-dev libx11-dev \
  ros-humble-ros-base ros-humble-rosidl-default-generators \
  ros-humble-common-interfaces ros-humble-unique-identifier-msgs \
  ros-humble-rmw-fastrtps-cpp
```

Unitree SDK2 默认先查找 `/usr/local`，缺失时克隆官方仓库到 `thirdparty/unitree_sdk2`，并安装到 `thirdparty/unitree_sdk2-install`；源代码和安装结果会保留并复用，不自动更新。`UNITREE_SDK2_PREFIX` 显式指定时只检查该位置，不自动安装或覆盖。MC 的源码依赖要求 CMake 3.26+；Ubuntu 22.04 默认 CMake 3.22 不足，请将较新版本加入 `PATH`，或用 `ANAKIN_CMAKE` 指定它的可执行文件。ROS 接口生成默认使用系统 `/usr/bin/python3`。

| 变量 | 用途 / 默认 |
| --- | --- |
| `ROS_PREFIX` | ROS 安装；`/opt/ros/${ROS_DISTRO:-humble}` |
| `UNITREE_SDK2_PREFIX` | Unitree SDK2 完整安装前缀；优先 `/usr/local`，否则使用 `thirdparty/unitree_sdk2-install` |
| `ANAKIN_PYTHON` | 包含 ROS 生成依赖及 PyYAML 的 Python；`/usr/bin/python3` |
| `ANAKIN_BUILD_JOBS` | 编译并行数；8，也可用 `--jobs` |
| `ANAKIN_SDK_PREFIX` | 单仓构建/运行和联合启动选择 SDK；父构建固定使用本仓 SDK |
| `ANAKIN_ENV_PREFIX` / `ANAKIN_MC_PREFIX` | 联合启动显式选择两个安装前缀 |
| `ANAKIN_PREFIX` | 单仓启动时选择该包安装；联合启动使用上面两个专用变量 |
| `ANAKIN_CMAKE` | MC 源码依赖和 MC 构建使用的 CMake；默认 `PATH` 中的 `cmake`，要求 3.26+ |
| `ANAKIN_DEPS_BUILD_JOBS` / `ANAKIN_ORT_BUILD_JOBS` | MC 第三方 / ORT 源码编译并行数；各为 2，与 MC `--jobs` 独立 |
| `ANAKIN_SOURCE_CACHE` | 可选本地源码归档目录；文件名和 SHA256 必须匹配 MC source lock |
| `ANAKIN_DEPS_OFFLINE` | 设为 `1`，只使用完整且校验通过的 MC 源码缓存 |
| `ANAKIN_ASSETS` | 覆盖 MC 模型资源根目录，保留原模型目录结构 |
| `ANAKIN_LOCO_MODEL` / `ANAKIN_MIMIC_MODEL` | 分别覆盖两个 ONNX 文件 |

MC 自带部署模型并将其安装到 `share/anakin_mc/assets/`。全部使用的 MC 第三方库由固定源码构建；完整 URL、版本 / commit 和 SHA256 见 [源码锁](anakin_mc/cmake/dependencies.lock.json)，构建与缓存说明见 [MC 源码依赖说明](anakin_mc/docs/source-dependencies.md)。归档、源码、构建和依赖安装均位于 MC 的 `.deps/`；原生 `./build.sh` 会自动准备依赖，无需单独运行初始化脚本。已安装的 MC 携带共享库闭包、许可与源码构建记录，启动优先加载并校验自己的库。

本地源码归档可交给初始化入口，或在已有完整缓存时直接离线重建：

```sh
./boostup.sh --source-cache /path/to/locked-source-archives --offline
ANAKIN_DEPS_OFFLINE=1 ./build.sh --test
```

`--offline` 仅控制 MC 依赖下载；Git 子模块初始化和缺失时的 Unitree SDK2 初始化仍沿用原有流程。`--ort-archive` / NuGet 二进制初始化已明确拒绝，`ONNXRUNTIME_ROOT` 二进制运行覆盖也已停用；不能用旧 ORT 二进制缓存代替源码构建。

额外 ROS 参数逐 token 传递，例如：

```sh
./em_run.sh --env-ros-arg=-p --env-ros-arg=use_sim_time:=false \
  --mc-ros-arg=-p --mc-ros-arg=use_sim_time:=false
```

## 版本更新与验证

父仓 gitlink 是部署版本的唯一选择；`.gitmodules` 的 URL 指向四个独立远端。初始化不追踪远端最新分支。更新时在对应子仓分支提交和测试，先发布子仓提交，再提交父仓 gitlink。

SDK 的安装元数据记录其实际 Git HEAD。修改 SDK 时先提交 SDK，将最终提交写入 ENV/MC 的 `anakin_sdk.revision`，再成套重建和验证；旧产物会被启动器拒绝。即便仅修改 SDK 文档或构建脚本，也需要更新锁。

```sh
./build.sh --test
/usr/bin/python3 tests/orchestration.py
/usr/bin/python3 tests/unitree_setup.py
```

离线检查包括现有 C++ 合同、配置、输入和安装测试，以及假子进程的 无终端启动、信号、退出清理与参数传递；不启动实际 ENV/MC、ROS/DDS、模拟器或机器人。实际仿真和实机行为由使用者另行验收。

原 workspace 同级项目与旧 `anakin_cpp_ws` 保留原状。ENV 原有未提交 UI 不在本部署基线内。子仓历史集成测试/检查点可能保留旧路径，属于历史或显式开发工具。

FoundationLoco 当前交付及人工验收入口见 [部署手册](docs/foundationloco-deployment.md)；此前基础工程的历史检查保留在 [部署基线验证](docs/validation.md)。
