from __future__ import annotations

from typing import Optional

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node

from .moveit_client import PandaMoveItClient


class GraspExecutorNode(Node):
    def __init__(self) -> None:
        super().__init__("grasp_executor")

        self.declare_parameter("target_topic", "/selected_grasp")
        self.declare_parameter("use_test_goal", True)
        self.declare_parameter("test_position", [0.35, 0.0, 0.45])
        self.declare_parameter("test_quat_xyzw", [1.0, 0.0, 0.0, 0.0])
        self.declare_parameter("cartesian", False)

        self._busy = False
        self._client = PandaMoveItClient(self)

        target_topic = (
            self.get_parameter("target_topic").get_parameter_value().string_value
        )
        self._cartesian = (
            self.get_parameter("cartesian").get_parameter_value().bool_value
        )

        self._sub = self.create_subscription(
            PoseStamped,
            target_topic,
            self._target_callback,
            10,
        )

        use_test_goal = (
            self.get_parameter("use_test_goal").get_parameter_value().bool_value
        )
        if use_test_goal:
            self.create_timer(2.0, self._send_test_goal_once)

        self._test_goal_sent = False
        self.get_logger().info(f"Subscribed to target topic: {target_topic}")

    def _send_test_goal_once(self) -> None:
        if self._test_goal_sent or self._busy:
            return

        self._test_goal_sent = True
        position = list(
            self.get_parameter("test_position").get_parameter_value().double_array_value
        )
        quat_xyzw = list(
            self.get_parameter("test_quat_xyzw")
            .get_parameter_value()
            .double_array_value
        )

        self.get_logger().info("Sending internal test goal.")
        self._execute(position=position, quat_xyzw=quat_xyzw)

    def _target_callback(self, msg: PoseStamped) -> None:
        if self._busy:
            self.get_logger().warn("Executor is busy. Ignoring new goal.")
            return

        position = [
            msg.pose.position.x,
            msg.pose.position.y,
            msg.pose.position.z,
        ]
        quat_xyzw = [
            msg.pose.orientation.x,
            msg.pose.orientation.y,
            msg.pose.orientation.z,
            msg.pose.orientation.w,
        ]

        self.get_logger().info(
            f"Received PoseStamped goal in frame: {msg.header.frame_id}"
        )
        self._execute(position=position, quat_xyzw=quat_xyzw)

    def _execute(self, position: list[float], quat_xyzw: list[float]) -> None:
        self._busy = True
        ok = self._client.move_to_pose(
            position=position,
            quat_xyzw=quat_xyzw,
            cartesian=self._cartesian,
        )
        if ok:
            self.get_logger().info("Goal request finished. Check MoveIt warnings/errors above.")
        else:
            self.get_logger().error("Goal execution failed.")
        self._busy = False


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = GraspExecutorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()