# Integrated deployment and handoff design

Retain root build.sh and scripts/run.py as the supported composition path. Build SDK before consumers and
check installed SDK identities plus ENV/MC revision files. The default locomotion destination is Foundation;
initial execution remains Disarmed. Keep the current downstream scene/plant, with the corrected torso sensor.

Carry each changed child repository as an explicit reviewed commit in the final parent gitlinks. For this work,
unitree_mujoco changes the sensor attachment and any strictly necessary publishing support, not robot dynamics.
Include the upstream export source revision/artifact hashes even though the training repo is not a submodule.
Keep SDK locks synchronized with the final SDK commit after both torso and mode/profile changes.

Chain evidence distinguishes MC output, ENV acceptance, actual SDK publication and simulator command reception.
A successful SDK Write alone is not proof of simulator receipt or actuator behavior. Use a short capture,
existing telemetry or a minimal temporary diagnostic to establish the requested software chain.

Human handoff explains build/launch, Align/Hold, R1+Down Foundation, R1+Up CR7, CR7 return/rearming,
explicit old Loco selection, velocities/configuration, disabled height controls and torso failure behavior.
Clearly separate software-chain readiness from the user's later walking/switch-quality acceptance.
Provide bounded collection commands and relevant logs without an unsolicited full benchmarking framework.
