from __future__ import annotations

from typing import Optional

import message_filters
import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, Image


class HalfRealGraspNetInferNode(Node):
    def __init__(self) -> None:
        super().__init__("graspnet_infer")

        self.declare_parameter("rgb_topic", "/perception/rgb/image_raw")
        self.declare_parameter("depth_topic", "/perception/depth/image_raw")
        self.declare_parameter("camera_info_topic", "/perception/camera_info")
        self.declare_parameter("output_topic", "/grasp_candidates")

        self.declare_parameter("output_frame_id", "panda_link0")
        self.declare_parameter("position", [0.40, 0.00, 0.40])
        self.declare_parameter("orientation", [0.0, 0.0, 0.0, 1.0])

        self.declare_parameter("queue_size", 10)
        self.declare_parameter("slop", 0.1)
        self.declare_parameter("publish_once", True)

        rgb_topic = self.get_parameter("rgb_topic").value
        depth_topic = self.get_parameter("depth_topic").value
        camera_info_topic = self.get_parameter("camera_info_topic").value
        output_topic = self.get_parameter("output_topic").value

        queue_size = int(self.get_parameter("queue_size").value)
        slop = float(self.get_parameter("slop").value)
        self._publish_once = bool(self.get_parameter("publish_once").value)

        self._output_frame_id = self.get_parameter("output_frame_id").value
        self._position = list(self.get_parameter("position").value)
        self._orientation = list(self.get_parameter("orientation").value)

        self._pub = self.create_publisher(PoseStamped, output_topic, 10)

        self._sent = False
        self._first_sync_logged = False

        self._rgb_sub = message_filters.Subscriber(self, Image, rgb_topic)
        self._depth_sub = message_filters.Subscriber(self, Image, depth_topic)
        self._info_sub = message_filters.Subscriber(self, CameraInfo, camera_info_topic)

        self._sync = message_filters.ApproximateTimeSynchronizer(
            [self._rgb_sub, self._depth_sub, self._info_sub],
            queue_size=queue_size,
            slop=slop,
        )
        self._sync.registerCallback(self._sync_callback)

        self.get_logger().info(
            f"graspnet_infer started. rgb={rgb_topic}, depth={depth_topic}, "
            f"camera_info={camera_info_topic}, output={output_topic}"
        )

    def _sync_callback(
        self,
        rgb_msg: Image,
        depth_msg: Image,
        info_msg: CameraInfo,
    ) -> None:
        if not self._first_sync_logged:
            self._first_sync_logged = True
            self.get_logger().info(
                "Received synchronized inputs: "
                f"rgb={rgb_msg.width}x{rgb_msg.height}({rgb_msg.encoding}), "
                f"depth={depth_msg.width}x{depth_msg.height}({depth_msg.encoding}), "
                f"camera_info_frame={info_msg.header.frame_id}"
            )

        if self._publish_once and self._sent:
            return

        pose = PoseStamped()
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.header.frame_id = self._output_frame_id
        pose.pose.position.x = float(self._position[0])
        pose.pose.position.y = float(self._position[1])
        pose.pose.position.z = float(self._position[2])
        pose.pose.orientation.x = float(self._orientation[0])
        pose.pose.orientation.y = float(self._orientation[1])
        pose.pose.orientation.z = float(self._orientation[2])
        pose.pose.orientation.w = float(self._orientation[3])

        self._pub.publish(pose)
        self._sent = True

        self.get_logger().info(
            f"Published fixed grasp candidate: frame={pose.header.frame_id}, "
            f"pos=({pose.pose.position.x:.3f}, {pose.pose.position.y:.3f}, {pose.pose.position.z:.3f})"
        )


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = HalfRealGraspNetInferNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()