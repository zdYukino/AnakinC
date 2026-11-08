import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT = Path('/home/zdyukino/workspace/AnakinC')
OUT = ROOT / 'anakin_mc/log/foundation-live-20261108-3'
TASK = ROOT / '.trellis/tasks/11-08-foundationloco-anakin-handoff/research'
TASK.mkdir(exist_ok=True)


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def distance(a, b):
    assert len(a) == len(b) == 29
    return max(abs(x-y) for x, y in zip(a, b))


mc = [r for r in read_rows(OUT / 'mc-trace.jsonl') if r['model'] == 'foundationloco']
sim = [r for r in read_rows(OUT / 'sim-receipt.jsonl') if r.get('event') == 'sim_lowcmd_applied']
web = read_rows(OUT / 'web-telemetry.jsonl')
driver = json.loads((OUT / 'driver-summary.json').read_text())
contract = json.loads((ROOT / 'anakin_mc/assets/models/g1/foundationloco/policy.observations.json').read_text())
assert driver['result'] == 'passed_live_control_and_transport'
assert mc and sim
for r in mc:
    assert len(r['observation']) == 666 and len(r['raw_action']) == 29 and len(r['fk_position_pelvis']) == 15
    for key in ('observation', 'raw_action', 'published_q_ref', 'policy_q_ref', 'fk_position_pelvis'):
        assert all(math.isfinite(v) for v in r[key]), key
    assert r['torso_imu_source'] == 'rt/secondary_imu' and r['torso_imu_parent'] == 'torso_link'
    assert r['torso_imu_receive_age_ns'] + r['torso_imu_local_hold_ns'] <= r['torso_imu_max_age_ns']
    assert r['torso_joint_receive_skew_ns'] <= r['torso_joint_max_skew_ns']

matches = []
for r in mc:
    native_q = [f32(x) for x in r['published_q_ref']]
    candidates = [s for s in sim if -5_000_000 <= s['steady_ns']-r['steady_ns'] <= 80_000_000]
    if not candidates:
        continue
    best = min(candidates, key=lambda s: distance(native_q, s['q']))
    error = distance(native_q, best['q'])
    if error <= 1e-6 and all(mode == 1 for mode in best['motor_mode']):
        kp_error = distance([f32(x) for x in contract['joint_stiffness']], best['kp'])
        kd_error = distance([f32(x) for x in contract['joint_damping']], best['kd'])
        assert kp_error == 0 and kd_error == 0
        formula = [tau + kp*(q-measured) + kd*(dq-velocity) for tau, kp, q, measured, kd, dq, velocity in
                   zip(best['tau'],best['kp'],best['q'],best['measured_q'],best['kd'],best['dq'],best['measured_dq'])]
        formula_error = distance(formula, best['applied_ctrl'])
        assert formula_error < 1e-10
        matches.append((r, best, error, formula_error))
assert matches and any(r['phase'] == 4 for r, *_ in matches)

snapshots = [(packet['receive_steady_ns'], s['topic'], s['data']) for packet in web if packet['kind']=='batch'
             for s in packet.get('snapshots', [])]
sdk_frames = [data for _, topic, data in snapshots if topic == '/anakin/state']
targets = [data for _, topic, data in snapshots if topic == '/anakin/control_target' and data['model_id']=='foundationloco']
assert sdk_frames and targets
representative = None
for r, s, error, formula_error in matches:
    if r['phase'] != 4:
        continue
    target = next((t for t in targets if t['seq']==r['target_seq'] and t['epoch']==r['epoch']), None)
    if not target:
        continue
    assert distance(target['target']['points'][0]['positions'],r['published_q_ref']) < 1e-6
    receipt = next((f for f in sdk_frames if f['sdk_published_epoch']==r['epoch'] and
                    f['sdk_published_target_seq']>=r['target_seq'] and f['sdk_published_phase_mask']&4 and
                    f['sdk_published_mc_instance_id']==target['mc_instance_id'] and
                    f['sdk_published_request_id']==target['request_id']), None)
    if receipt:
        representative = {'mc':r, 'control_target':target, 'env_sdk_publication_frame':receipt, 'simulator_receipt':s}
        break
assert representative, 'No cross-layer target / SDK publication / simulator receipt association'

states = [p for p in web if p['kind']=='control_state']
assert any(p['state']=='fault' and p['requested_state']=='foundationloco' for p in states)
fault_index = next(i for i,p in enumerate(states) if p['state']=='fault')
fault_count = states[fault_index]['sdk_publish_count']
assert all(p['sdk_publish_count']==fault_count for p in states[fault_index:])
assert states[-1]['state']=='disarmed'
assert any(f['execution_mode']==5 for f in sdk_frames), 'Source resumed but no fresh explicit Fault frame captured'
small = driver['small_command_frame']['command']['twist']
assert abs(small['linear']['x']-.2)<1e-6 and abs(small['linear']['y']+.2)<1e-6 and abs(small['angular']['z']+.1)<1e-6

relative = str(OUT.relative_to(ROOT))
report = {
    'result':'passed_foundation_software_chain', 'manual_acceptance':'pending_user', 'hardware_started':False,
    'capture_directory':relative,
    'normal_launch_command':driver['command'],
    'display':{'isolated_virtual_display':':98', 'reason':'Existing X0 has no monitor; normal GLFW launch initially aborted',
               'system_display_changed':False, 'package_receipt':'/tmp/foundation-xvfb/receipt.json'},
    'sdk_schema_version':4, 'sdk_schema_id':'anakin.g1.canonical29.v4',
    'foundation_samples':len(mc), 'simulator_receipt_records':len(sim), 'native_receipt_matched_foundation_targets':len(matches),
    'dimensions':{'history':666,'frame':111,'history_length':6,'raw_action':29,'pd_reference':29,'fk_points':5},
    'worst_native_q_reference_error':max(x[2] for x in matches),
    'native_kp_and_kd_equal_exported_float32':True,
    'worst_simulator_pd_mapping_error':max(x[3] for x in matches),
    'direct_torso':{
        'topic':'rt/secondary_imu','frame':'imu_in_torso','parent':'torso_link',
        'max_receive_age_ns':max(r['torso_imu_receive_age_ns'] for r in mc),
        'max_age_including_consumer_hold_ns':max(r['torso_imu_receive_age_ns']+r['torso_imu_local_hold_ns'] for r in mc),
        'max_receive_skew_ns':max(r['torso_joint_receive_skew_ns'] for r in mc),
        'configured_age_budget_ns':20_000_000, 'configured_skew_budget_ns':10_000_000},
    'execution':{'initial_state':'disarmed','align_to_hold':True,'foundation_preparing_to_active':True,
                 'foundation_height_actions_disabled':True,'small_command_xyz':[small['linear']['x'],small['linear']['y'],small['angular']['z']],
                 'source_pause_causes_fault':True, 'fault_does_not_auto_clear':True,
                 'sdk_publish_count_at_fault':fault_count, 'sdk_publish_count_stops_in_fault':True,
                 'explicit_clear_returns_disarmed':True, 'sim_strict_deadlines':False},
    'limits':[
        'No stable standing or walking claimed: this Disarmed scene freely fell before Align/MC activation.',
        'Real CR7 natural completion/return not passed: previous three-mode capture -2 entered both legacy modes, then CR7 on fallen state produced Nonfinite model output after ~0.8s and correctly faulted. Offline return/rearming tests passed; physical switch quality remains manual.',
        'Source-pause live check pauses the owned simulator, so both lowstate and secondary stop. Independent task04 DDS fixture separately verifies secondary-only age expiration.',
        'Simulator trace proves received cached native command mapping to mj_data ctrl, not actuator execution or hardware behavior.',
        'Browser tool reported no enabled browser and iab unavailable; DOM checks and live gateway contract passed, visual/WebGL inspection remains manual.',
        'Captured SDK/ENV/MC sources are uncommitted on the same old HEAD revision locks. Final approved commits and SDK-lock rebuild remain pending.'
    ],
    'raw_evidence_sha256':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in
                           ('mc-trace.jsonl','sim-receipt.jsonl','web-telemetry.jsonl','driver-summary.json','launcher.log')},
    'base_revisions':{}
}
for name in ('anakin_sdk','anakin_env','anakin_mc','unitree_mujoco'):
    report['base_revisions'][name]={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT/name,text=True).strip(),
                                    'dirty_at_capture':True}
(TASK/'runtime-chain-validation.json').write_text(json.dumps(report,indent=2)+'\n')
(TASK/'runtime-chain-representative.json').write_text(json.dumps(representative,indent=2)+'\n')
print(json.dumps({key:report[key] for key in ('result','foundation_samples','simulator_receipt_records','native_receipt_matched_foundation_targets','worst_native_q_reference_error','worst_simulator_pd_mapping_error','direct_torso')},indent=2))
