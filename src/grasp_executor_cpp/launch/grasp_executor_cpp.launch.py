from launch import LaunchDescription
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    moveit_config = (
        MoveItConfigsBuilder(
            "moveit_resources_panda",
            package_name="moveit_resources_panda_moveit_config",
        )
        .robot_description(file_path="config/panda.urdf.xacro")
        .trajectory_execution(file_path="config/gripper_moveit_controllers.yaml")
        .planning_pipelines(pipelines=["ompl"])
        .to_moveit_configs()
    )

    return LaunchDescription([
        Node(
            package="grasp_executor_cpp",
            executable="executor_node",
            name="grasp_executor_cpp",
            output="screen",
            parameters=[
                moveit_config.to_dict(),
                {
                    "target_topic": "/selected_grasp",
                    "move_group_name": "panda_arm",
                    "end_effector_link": "panda_link8",
                    "pose_reference_frame": "panda_link0",
                },
            ],
        )
    ])