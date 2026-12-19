# Anakin Sim and G1 parity

## 1. Scope / trigger

Applies to the parent launchers, Env admission, Anakin Sim session, MC supervision and web controller. Preserve the [Foundation runtime contract](foundationloco-runtime.md) and the hardware launcher's read-only boundary.

## 2. Signatures

- `./em_run.sh [--full] [--web-control] [--port 8877]` launches simulation. `--real-checks` remains a compatible explicit spelling of the default checks.
- `./em_run_true.sh [--full]` retains the hardware checks. Never pass simulator capability sockets to hardware.
- `GET /api/mc`, same-origin `POST /api/mc` with `X-Anakin-MC: start` and empty body, `GET /api/mc/logs`. The gateway sends only status/start to the private launcher socket.

## 3. Contracts

- Default sim uses lo SDK 41, local ROS 177, port 8877. Hardware uses SDK 0, ROS 87 and port 8765. Never use the hardware domain for a simulator. Both profiles use rt/odommodestate, unitree_base and unitree_odom. Tick is simulation time in ms. Freshness uses monotonic receive time.
- Private Unix datagrams on ANAKIN_SIM_AUTH_SOCKET. CHECK returns ai 0 on boot. RELEASE returning ok still requires a new CHECK returning empty. Local release never selects a factory mode. Service status, local command authority and browser lease are independent.
- Only a leased simulation web session with virtual remote capability may send `{"v":1,"kind":"control","operation":"remote","keys":1027,"axes":[0,0,0,0]}`. Gateway packs little-endian Hffff into ANAKIN_SIM_REMOTE_SOCKET and sends neutral lease heartbeats. The simulator writes LowState bytes 55 51, little-endian buttons at 2, LX/LY/RX/RY floats at 4/20/8/12, big-endian sum of bytes 2..37 at 38. No second SDL action path.
- MC requires one live Disarmed Env publisher, 29 joints, advancing state and tick, valid joints/IMU, no authorization or writes, and no MC publisher. Starting MC cannot grant command permission.

## 4. Validation and errors

| Condition | Response |
| --- | --- |
| Non-loopback SDK, SDK zero, ROS 87 or occupied UI port | Reject simulation before children start |
| Missing service or failed, late or denied release | No command permission |
| Simulated service retakes ownership | Revoke permission, stop motion writes |
| No web opt-in or lease | Reject virtual remote input |
| Remote datagrams expire after 250 ms | Invalidate virtual sample, no held-input replay |

## 5. Good / base / bad

Good includes neutral samples before a new Align edge and fresh permission before LowCmd. Base is Disarmed, zero writes, factory ai and zero torque. Bad includes using the state of the MC process as proof of control ownership.

## 6. Required tests

Run tests/orchestration.py and tests/test_real_launcher.py, Env offline tests, simulator CTest, UI gateway and component suites. For each launch combination run tests/sim_acceptance.py with the UI venv on a fresh simulation. Assert source, authorization, transitions, release and stable final command count. Report physical gamepad and walking verification separately.

## 7. Wrong vs correct

Wrong: enable virtual control by displaying a browser button alone or forward the same command directly and through LowState. Correct: check gateway read-only state, unique simulation source, lease and private endpoint. Feed the remote payload through the simulator and shared decoder once.
