from __future__ import annotations

from typing import Sequence

from rclpy.node import Node

from pymoveit2 import MoveIt2
from pymoveit2.robots import panda as robot


class PandaMoveItClient:
    """Thin wrapper around pymoveit2 for Panda pose execution."""

    def __init__(self, node: Node) -> None:
        self._node = node

        self._moveit2 = MoveIt2(
            node=node,
            joint_names=robot.joint_names(),
            base_link_name=robot.base_link_name(),
            end_effector_name=robot.end_effector_name(),
            group_name=robot.MOVE_GROUP_ARM,
        )

        self._moveit2.max_velocity = 0.3
        self._moveit2.max_acceleration = 0.3
        self._moveit2.planner_id = "RRTConnectkConfigDefault"

        node.get_logger().info("PandaMoveItClient initialized.")

    def move_to_pose(
        self,
        position: Sequence[float],
        quat_xyzw: Sequence[float],
        cartesian: bool = False,
    ) -> bool:
        if len(position) != 3:
            self._node.get_logger().error("Position must contain 3 values.")
            return False

        if len(quat_xyzw) != 4:
            self._node.get_logger().error("Quaternion must contain 4 values.")
            return False

        self._node.get_logger().info(
            f"Executing pose goal: position={list(position)}, quat_xyzw={list(quat_xyzw)}, cartesian={cartesian}"
        )

        try:
            self._moveit2.move_to_pose(
                position=position,
                quat_xyzw=quat_xyzw,
                cartesian=cartesian,
                cartesian_max_step=0.005,
                cartesian_fraction_threshold=0.0,
            )
            self._moveit2.wait_until_executed()
            return True
        except Exception as exc:
            self._node.get_logger().error(f"MoveIt execution failed: {exc}")
            return False