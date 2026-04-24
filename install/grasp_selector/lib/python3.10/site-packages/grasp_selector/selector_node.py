from __future__ import annotations

from typing import Optional

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node


class GraspSelectorNode(Node):
    def __init__(self) -> None:
        super().__init__("grasp_selector")

        self.declare_parameter("input_topic", "/grasp_candidates")
        self.declare_parameter("output_topic", "/selected_grasp")

        input_topic = self.get_parameter("input_topic").value
        output_topic = self.get_parameter("output_topic").value

        self._pub = self.create_publisher(PoseStamped, output_topic, 10)
        self._sub = self.create_subscription(
            PoseStamped,
            input_topic,
            self._candidate_callback,
            10,
        )

        self.get_logger().info(
            f"Grasp selector started. input_topic={input_topic}, output_topic={output_topic}"
        )

    def _candidate_callback(self, msg: PoseStamped) -> None:
        self.get_logger().info(
            f"Received grasp candidate: frame={msg.header.frame_id}, "
            f"pos=({msg.pose.position.x:.3f}, {msg.pose.position.y:.3f}, {msg.pose.position.z:.3f})"
        )

        self._pub.publish(msg)

        self.get_logger().info(
            f"Published selected grasp: frame={msg.header.frame_id}, "
            f"pos=({msg.pose.position.x:.3f}, {msg.pose.position.y:.3f}, {msg.pose.position.z:.3f})"
        )


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = GraspSelectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()