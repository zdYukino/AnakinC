"""Short, simulation-only validation through the normal Anakin launcher and web API."""
import asyncio
import contextlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
import urllib.request

import websockets

ROOT = Path('/home/zdyukino/workspace/AnakinC')
OUT = Path(os.environ.get('FOUNDATION_SMOKE_OUT', '/tmp/foundation-live-smoke'))
OUT.mkdir(parents=True, exist_ok=False)
SUMMARY = {'result': 'running', 'hardware': False, 'manual_acceptance': 'pending_user',
           'scope': 'Foundation inference/native receipt and source-loss fault; locomotion quality manual', 'stages': []}


def stage(name, **details):
    item = {'stage': name, 'steady_ns': time.monotonic_ns(), **details}
    SUMMARY['stages'].append(item)
    print(json.dumps(item, ensure_ascii=False), flush=True)


async def main():
    env = dict(os.environ, DISPLAY=os.environ.get('FOUNDATION_SMOKE_DISPLAY', ':0'),
               XAUTHORITY=os.environ.get('FOUNDATION_SMOKE_XAUTHORITY', '/run/user/1000/gdm/Xauthority'),
               ANAKIN_SIM_COMMAND_TRACE=str(OUT / 'sim-receipt.jsonl'))
    command = [str(ROOT / 'em_run.sh'), '--sim', '--input', 'web',
               '--mc-ros-arg=-p', '--mc-ros-arg=trace_jsonl:=' + str(OUT / 'mc-trace.jsonl')]
    SUMMARY['command'] = command
    latest = {'control': {}, 'frame': {}, 'topics': set(), 'snapshots': {}}
    stopped = None
    tasks = []
    with (OUT / 'launcher.log').open('w') as log, (OUT / 'web-telemetry.jsonl').open('w') as capture:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        SUMMARY['launcher_pid'] = process.pid

        async def until(predicate, seconds, label):
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(f'Normal launcher exited {process.returncode}; see launcher.log')
                if tasks and tasks[0].done():
                    tasks[0].result()
                    raise RuntimeError('Web telemetry stopped')
                if predicate():
                    return
                await asyncio.sleep(.02)
            raise TimeoutError(f'{label}; last control={latest["control"]}')

        def health():
            try:
                with urllib.request.urlopen('http://127.0.0.1:8765/api/health', timeout=.25) as response:
                    return json.load(response).get('ready') is True
            except Exception:
                return False

        try:
            await until(health, 25, 'UI gateway ready')
            stage('normal_launch_ready')
            async with websockets.connect('ws://127.0.0.1:8765/ws', max_size=8_000_000) as ws:
                send_lock = asyncio.Lock()
                axes = [0., 0., 0., 0.]

                async def send(packet):
                    async with send_lock:
                        await ws.send(json.dumps({'v': 1, **packet}))

                async def reader():
                    previous = None
                    async for raw in ws:
                        packet = json.loads(raw)
                        capture.write(json.dumps({'receive_steady_ns': time.monotonic_ns(), **packet}, allow_nan=False) + '\n')
                        if packet['kind'] == 'control_state':
                            latest['control'] = packet
                            state = (packet.get('state'), packet.get('requested_state'), packet.get('moving'))
                            if state != previous:
                                stage('control_state', state=state, sdk_publish_count=packet.get('sdk_publish_count'))
                                previous = state
                        elif packet['kind'] == 'topics':
                            latest['topics'] = {entry['name'] for entry in packet['topics']}
                        elif packet['kind'] == 'batch':
                            for snapshot in packet.get('snapshots', []):
                                latest['snapshots'][snapshot['topic']] = snapshot['data']
                                if snapshot['topic'] == '/anakin/state':
                                    latest['frame'] = snapshot['data']
                        elif packet['kind'] == 'error':
                            stage('gateway_error', packet=packet)
                        capture.flush()

                tasks.append(asyncio.create_task(reader()))
                wanted = ['/anakin/state', '/anakin/control_target', '/anakin/inference_status', '/anakin/input_state']
                await until(lambda: set(wanted) <= latest['topics'], 12, 'ROS graph discovery')
                await send({'kind': 'subscribe', 'subscriptions': [{'topic': topic, 'fields': []} for topic in wanted]})
                await until(lambda: latest['control'].get('available') and latest['control'].get('enabled'), 5, 'Web control availability')
                if latest['control'].get('state') != 'disarmed':
                    raise RuntimeError('Normal launch must initially be Disarmed')
                await send({'kind': 'control', 'operation': 'activate'})

                async def heartbeat():
                    while True:
                        await send({'kind': 'control', 'operation': 'input', 'axes': axes,
                                    'buttons': [False] * 10, 'shoulders': 0})
                        await asyncio.sleep(.05)

                tasks.append(asyncio.create_task(heartbeat()))
                await until(lambda: latest['control'].get('owned'), 5, 'Web control activation ACK')
                stage('web_control_owned')

                async def action(name):
                    await until(lambda: latest['control'].get('actions', {}).get(name), 5, f'Action available: {name}')
                    await send({'kind': 'control', 'operation': 'input', 'axes': axes,
                                'buttons': [False] * 10, 'shoulders': 0, 'action': name})
                    stage('action_sent', action=name)

                async def state(name, budget=7):
                    await until(lambda: latest['control'].get('state') == name, budget, f'Confirmed state {name}')

                await action('align')
                await state('hold')
                stage('align_hold_confirmed')
                await action('foundationloco')
                await state('foundationloco')
                await asyncio.sleep(.5)
                frame = latest['frame']
                SUMMARY['foundation_frame'] = frame
                SUMMARY['foundation_control'] = latest['control'].copy()
                if frame.get('schema_version') != 4 or not frame.get('validity', 0) & 32:
                    raise RuntimeError('Foundation has no schema4 direct torso frame')
                if latest['control']['actions'].get('height_up') or latest['control']['actions'].get('height_down'):
                    raise RuntimeError('Foundation unexpectedly exposes height controls')
                stage('foundation_active', sdk_publish_count=frame.get('sdk_publish_count'),
                      torso_age_ns=frame.get('torso_imu_age_ns'), torso_skew_ns=frame.get('torso_joint_receive_skew_ns'))
                await action('motion_toggle')
                axes[:] = [.1, .1, .1, 0.]
                await asyncio.sleep(.5)
                SUMMARY['small_command_frame'] = latest['frame'].copy()
                axes[:] = [0., 0., 0., 0.]
                await asyncio.sleep(.15)
                if os.environ.get('FOUNDATION_SMOKE_CORE_ONLY') != '1':
                    await action('asap_loco')
                    await state('asap_loco')
                    stage('legacy_loco_confirmed')
                    await action('asap_cr7')
                    await state('asap_cr7')
                    stage('cr7_confirmed')
                    await state('foundationloco', 10)
                    await asyncio.sleep(.2)
                    SUMMARY['cr7_return_frame'] = latest['frame'].copy()
                    stage('cr7_foundation_return_confirmed')
                children = Path(f'/proc/{process.pid}/task/{process.pid}/children').read_text().split()
                candidates = []
                for child in children:
                    with contextlib.suppress(FileNotFoundError):
                        if Path(f'/proc/{child}/exe').resolve() == ROOT / 'unitree_mujoco/simulate/build/unitree_mujoco':
                            candidates.append(int(child))
                if len(candidates) != 1:
                    raise RuntimeError('Expected exactly one launcher-owned simulator')
                stopped = candidates[0]
                os.kill(stopped, signal.SIGSTOP)
                stage('owned_simulator_source_paused', pid=stopped)
                await state('fault', 3)
                SUMMARY['source_loss_fault_frame'] = latest['frame'].copy()
                stage('foundation_source_loss_fault_confirmed')
                os.kill(stopped, signal.SIGCONT)
                stopped = None
                await asyncio.sleep(.15)
                if latest['control'].get('state') != 'fault':
                    raise RuntimeError('Source return must not auto-clear fault')
                await action('clear_fault')
                await state('disarmed')
                await send({'kind': 'control', 'operation': 'release'})
                SUMMARY['result'] = 'passed_live_control_and_transport'
        finally:
            if stopped is not None:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(stopped, signal.SIGCONT)
            for task in tasks:
                task.cancel()
            for task in tasks:
                with contextlib.suppress(asyncio.CancelledError, Exception):
                    await task
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
                try:
                    process.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=6)
            SUMMARY['launcher_exit_after_cleanup'] = process.returncode


try:
    asyncio.run(main())
except Exception as error:
    SUMMARY['result'] = 'failed'
    SUMMARY['error'] = repr(error)
    raise
finally:
    (OUT / 'driver-summary.json').write_text(json.dumps(SUMMARY, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
