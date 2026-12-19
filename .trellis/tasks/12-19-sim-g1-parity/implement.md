# 实施和验证计划

1. 规划获批后核对各仓差异、运行实例和隔离域。先固定 tests/orchestration.py、Env authority/runtime/mode_config 与 UI 网关测试的旧行为和目标断言。
2. E 先锁定 DDS 话题、类型、时间与遥控器样本，成对调整模拟器 bridge 和 Env 仿真配置。记录旧里程计配置迁移方式。
3. B、A 接入模拟服务和查询，复用严格状态机。用可控测试时钟覆盖释放失败、超时、迟到结果、失权和正常退出，检查每个阶段命令计数。
4. C 调整 scripts/run.py、网关与 UI。验证 --full、--web-control 独立组合、重复启动 MC、启动失败清理和只读拒写。回归真机入口不接受仿真能力。
5. D 接入实体与虚拟手柄，验证原始帧、冲突仲裁、组合键、失焦复位和非法帧。更新启动说明和人工验收表。
6. 在独立域重建并运行下列检查。新参数仅在实现后使用。真机相关测试限离线模拟。检查现有服务未受影响。

```bash
cmake --build unitree_mujoco/simulate/build --parallel 4
./build.sh --test
/usr/bin/python3 tests/orchestration.py
/usr/bin/python3 -m unittest discover -s tests -p 'test_real_*.py'
(cd anakin_env/ui && npm run typecheck && npm test && npm run build)
git diff --check
```

逐次启动 ./em_run.sh、./em_run.sh --full、./em_run.sh --web-control 及两参数组合，每次先确认域和端口仅属于本次仿真。记录 UI 地址、初始原厂状态、MC 日志、Remote 有效位、策略切换与退出计数。人工核对实体手柄，自动测试不得替代实物验收。若无法确认隔离则停止写入测试。按 PRD A–E 分项报告证据与未验证项。
