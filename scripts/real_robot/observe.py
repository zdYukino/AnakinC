"""Local ROS graph and passive feedback monitor for the real launcher."""
import json
from pathlib import Path
import sys
import time

import rclpy
from rclpy.qos import qos_profile_sensor_data
from anakin_sdk.msg import RobotStateFrame


def main(path):
    rclpy.init()
    node = rclpy.create_node("anakin_real_observer")
    last = None
    seen = 0.0
    ready = False

    def sample(frame):
        nonlocal last, seen, ready
        current = (bytes(frame.env_instance_id.uuid), frame.state_seq, frame.sdk_tick)
        if current == last:
            return
        ready = bool(last and current[0] == last[0] and current[1] > last[1]
                     and current[2] > last[2] and frame.execution_mode == 0
                     and not frame.execution_authorized and frame.sdk_publish_count == 0
                     and len(frame.joints.position) == 29 and (frame.validity & 3) == 3)
        last, seen = current, time.monotonic()

    node.create_subscription(RobotStateFrame, "/anakin/state", sample, qos_profile_sensor_data)
    tmp = path.with_suffix(".new")
    while rclpy.ok():
        end = time.monotonic() + .02
        while time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=.01)
        info = dict(seen=seen, ready=ready and node.count_publishers("/anakin/state") == 1,
                    mc=node.count_publishers("/anakin/inference_status") > 0)
        tmp.write_text(json.dumps(info))
        tmp.replace(path)


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]))
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
