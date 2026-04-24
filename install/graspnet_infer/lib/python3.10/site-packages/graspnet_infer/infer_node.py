from __future__ import annotations

from typing import Optional

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node


class FakeGraspNetInferNode(Node):
    def __init__(self) -> None:
        super().__init__("graspnet_infer")

        self.declare_parameter("output_topic", "/grasp_candidates")
        self.declare_parameter("frame_id", "panda_link0")
        self.declare_parameter("position", [0.40, 0.00, 0.40])
        self.declare_parameter("orientation", [0.0, 0.0, 0.0, 1.0])
        self.declare_parameter("publish_once", True)
        self.declare_parameter("delay_sec", 2.0)

        output_topic = self.get_parameter("output_topic").value
        self._frame_id = self.get_parameter("frame_id").value
        self._position = list(self.get_parameter("position").value)
        self._orientation = list(self.get_parameter("orientation").value)
        self._publish_once = bool(self.get_parameter("publish_once").value)

        self._pub = self.create_publisher(PoseStamped, output_topic, 10)
        self._sent = False

        delay_sec = float(self.get_parameter("delay_sec").value)
        self._timer = self.create_timer(delay_sec, self._publish_candidate)

        self.get_logger().info(f"Fake graspnet infer started. output_topic={output_topic}")

    def _publish_candidate(self) -> None:
        if self._publish_once and self._sent:
            return

        msg = PoseStamped()
        msg.header.frame_id = self._frame_id
        msg.pose.position.x = float(self._position[0])
        msg.pose.position.y = float(self._position[1])
        msg.pose.position.z = float(self._position[2])
        msg.pose.orientation.x = float(self._orientation[0])
        msg.pose.orientation.y = float(self._orientation[1])
        msg.pose.orientation.z = float(self._orientation[2])
        msg.pose.orientation.w = float(self._orientation[3])

        self._pub.publish(msg)
        self._sent = True

        self.get_logger().info(
            f"Published grasp candidate: frame={msg.header.frame_id}, "
            f"pos=({msg.pose.position.x:.3f}, {msg.pose.position.y:.3f}, {msg.pose.position.z:.3f})"
        )


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = FakeGraspNetInferNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()