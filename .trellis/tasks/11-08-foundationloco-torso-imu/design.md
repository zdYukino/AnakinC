# Dual-IMU transport design

Move secondary_imu from waist_roll_link into torso_link, with recorded mount pose and torso-aligned axes
matching the training attitude convention. Retain existing sensor names/order, especially the bridge's first
87 motor scalars. The bridge already publishes the secondary topic. Preserve the primary site/odometry origin
and current downstream masses, contacts, limits and dynamics. Explicitly document noise/cutoff settings used
for representative checks; do not mistake the old waist-roll sensor for a chest measurement.

Add a validated secondary sample/cache in NativeTransport and assemble it with lowstate under a consistent
receive-time pairing policy. Official HG IMUState lacks source tick/stamp. Record receive time, receive seq,
monotonic age and receive skew honestly. Do not re-stamp a cached sample every time a ROS state is assembled.
Keep paired-sample acquisition/copy under the transport's synchronization; torso arrival alone does not create
a new lowstate generation or advance policy history. Clear inappropriate cached data on transport reset.

Preserve RobotStateFrame.imu and append torso_imu, its validity bit and required timing/provenance information.
Upgrade the coordinated SDK schema (planned v4) and applicable message constants/validation, then rebuild ENV/MC.
New binaries preserve legacy model behavior; wire compatibility with old compiled ROS messages is not promised.
Reuse outer session/env instance/epoch/state_seq and identify the torso frame/mount explicitly.

MC adds Foundation-specific torso admission on top of its current state/session/epoch/authorization gate.
Retain the original sample age and also account for time since the assembled frame was received; a fresh outer
header must not make an old torso sample fresh. Reusing a valid torso sample in multiple new lowstate frames is
allowed; do not confuse torso receive seq with the lowstate/history sequence.
Explicit preparation timeout and Active failure reporting apply in sim even when strict_deadlines=false.
