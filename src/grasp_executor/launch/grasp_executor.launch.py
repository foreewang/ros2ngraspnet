from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription(
        [
            Node(
                package="grasp_executor",
                executable="executor_node",
                name="grasp_executor",
                output="screen",
                parameters=[
                    {
                        "target_topic": "/selected_grasp",
                        "use_test_goal": True,
                        "test_position": [0.35, 0.0, 0.45],
                        "test_quat_xyzw": [1.0, 0.0, 0.0, 0.0],
                        "cartesian": False,
                    }
                ],
            )
        ]
    )