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
                    "output_topic": "/grasp_candidates",
                    "frame_id": "panda_link0",
                    "position": [0.40, 0.00, 0.40],
                    "orientation": [0.0, 0.0, 0.0, 1.0],
                    "publish_once": True,
                    "delay_sec": 2.0,
                }
            ],
        )
    ])