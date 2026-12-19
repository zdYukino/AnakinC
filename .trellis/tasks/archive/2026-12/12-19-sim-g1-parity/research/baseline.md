# 12 月 19 日隔离仿真基线

- 同一组 Web 操作，ROS 177、SDK 41、lo、端口 8877。默认与 --real-checks 各测一次。前者策略退出直达 Disarmed，后者经约 100 ms 阻尼。Align 均约 2 s。两次 SDK 发布增量分别为 2316、2359。采样时长不同，计数不作性能门槛。
- 两组 validity 55，遥控器位缺失。docs/real-robot.md 第 95–105、151–152 行是服务归属、FSM 标识和四键掩码的对照。此前实机观测 ai 与 FSM 0 同时存在。真机接管、行走和退出未实测。
- scripts/run.py 与 scripts/run_true.py 编排不同。仿真和真机 YAML 默认 ROS 域都为 87，默认 UI 端口都为 8765。仅隔离 SDK 域无法防止 ROS 话题串用。
- unitree_mujoco 是独立子仓，基线 2c710ff。simulate/src/unitree_sdk2_bridge.h 第 31–37、165–180 行已有手柄接入。Env 的 inputs.yaml 也可读取 SDL，必须防止同一设备重复消费。
