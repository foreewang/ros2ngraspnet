from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package="graspnet_infer",
            executable="mock_perception_publisher",
            name="mock_perception_publisher",
            output="screen",
            parameters=[
                {
                    "rgb_topic": "/perception/rgb/image_raw",
                    "depth_topic": "/perception/depth/image_raw",
                    "camera_info_topic": "/perception/camera_info",
                    "frame_id": "camera_color_optical_frame",
                    "width": 640,
                    "height": 480,
                    "period_sec": 1.0,
                }
            ],
        )
    ])