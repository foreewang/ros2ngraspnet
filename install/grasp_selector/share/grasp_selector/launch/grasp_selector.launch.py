from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package="grasp_selector",
            executable="selector_node",
            name="grasp_selector",
            output="screen",
            parameters=[
                {
                    "input_topic": "/grasp_candidates",
                    "output_topic": "/selected_grasp",
                }
            ],
        )
    ])