from __future__ import annotations

from typing import Optional

import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, Image


class MockPerceptionPublisher(Node):
    def __init__(self) -> None:
        super().__init__("mock_perception_publisher")

        self.declare_parameter("rgb_topic", "/perception/rgb/image_raw")
        self.declare_parameter("depth_topic", "/perception/depth/image_raw")
        self.declare_parameter("camera_info_topic", "/perception/camera_info")
        self.declare_parameter("frame_id", "camera_color_optical_frame")
        self.declare_parameter("width", 640)
        self.declare_parameter("height", 480)
        self.declare_parameter("period_sec", 1.0)

        rgb_topic = self.get_parameter("rgb_topic").value
        depth_topic = self.get_parameter("depth_topic").value
        camera_info_topic = self.get_parameter("camera_info_topic").value
        self._frame_id = self.get_parameter("frame_id").value
        self._width = int(self.get_parameter("width").value)
        self._height = int(self.get_parameter("height").value)
        period_sec = float(self.get_parameter("period_sec").value)

        self._bridge = CvBridge()

        self._rgb_pub = self.create_publisher(Image, rgb_topic, 10)
        self._depth_pub = self.create_publisher(Image, depth_topic, 10)
        self._info_pub = self.create_publisher(CameraInfo, camera_info_topic, 10)

        self._timer = self.create_timer(period_sec, self._publish_mock_data)
        self._count = 0

        self.get_logger().info(
            f"mock_perception_publisher started. rgb={rgb_topic}, depth={depth_topic}, camera_info={camera_info_topic}"
        )

    def _publish_mock_data(self) -> None:
        stamp = self.get_clock().now().to_msg()

        rgb = np.zeros((self._height, self._width, 3), dtype=np.uint8)
        rgb[:, :, 0] = 60
        rgb[:, :, 1] = 120
        rgb[:, :, 2] = 180

        depth = np.full((self._height, self._width), 1.0, dtype=np.float32)

        rgb_msg = self._bridge.cv2_to_imgmsg(rgb, encoding="bgr8")
        rgb_msg.header.stamp = stamp
        rgb_msg.header.frame_id = self._frame_id

        depth_msg = self._bridge.cv2_to_imgmsg(depth, encoding="32FC1")
        depth_msg.header.stamp = stamp
        depth_msg.header.frame_id = self._frame_id

        info_msg = CameraInfo()
        info_msg.header.stamp = stamp
        info_msg.header.frame_id = self._frame_id
        info_msg.width = self._width
        info_msg.height = self._height
        info_msg.distortion_model = "plumb_bob"
        info_msg.d = [0.0, 0.0, 0.0, 0.0, 0.0]

        fx = 600.0
        fy = 600.0
        cx = self._width / 2.0
        cy = self._height / 2.0

        info_msg.k = [
            fx, 0.0, cx,
            0.0, fy, cy,
            0.0, 0.0, 1.0,
        ]
        info_msg.r = [
            1.0, 0.0, 0.0,
            0.0, 1.0, 0.0,
            0.0, 0.0, 1.0,
        ]
        info_msg.p = [
            fx, 0.0, cx, 0.0,
            0.0, fy, cy, 0.0,
            0.0, 0.0, 1.0, 0.0,
        ]

        self._rgb_pub.publish(rgb_msg)
        self._depth_pub.publish(depth_msg)
        self._info_pub.publish(info_msg)

        self._count += 1
        if self._count <= 3:
            self.get_logger().info(
                f"Published mock perception data #{self._count}: size={self._width}x{self._height}, frame={self._frame_id}"
            )


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = MockPerceptionPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()