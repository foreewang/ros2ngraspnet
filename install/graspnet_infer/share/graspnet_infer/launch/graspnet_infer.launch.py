from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package="graspnet_infer",
            executable="infer_node",
            name="graspnet_infer",
            output="screen",
            parameters=[
                {
                    "rgb_topic": "/perception/rgb/image_raw",
                    "depth_topic": "/perception/depth/image_raw",
                    "camera_info_topic": "/perception/camera_info",
                    "output_topic": "/grasp_candidates",
                    "output_frame_id": "panda_link0",
                    "position": [0.40, 0.00, 0.40],
                    "orientation": [0.0, 0.0, 0.0, 1.0],
                    "queue_size": 10,
                    "slop": 0.1,
                    "publish_once": True,
                }
            ],
        )
    ])