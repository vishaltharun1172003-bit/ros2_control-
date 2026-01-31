from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    package_name = "half_robot_description"

    # package share for the robot description package
    pkg_share = get_package_share_directory(package_name)

    # xacro and controller config paths
    xacro_file = os.path.join(pkg_share, "urdf", "half_robot_description.urdf.xacro")
    controller_params_path = os.path.join(pkg_share, "config", "gz_controllers.yaml")

    # Convert xacro to robot_description string at launch time
    robot_description = ParameterValue(
        Command(["xacro ", xacro_file]),
        value_type=str,
    )

    params = {
        "robot_description": robot_description,
        "use_sim_time": True,
    }

    node_robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[params],
        output="screen",
    )

    # package share for ros_gz_sim (used to include gz_sim.launch.py)
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={
            "gz_args": "-r empty.sdf",
            # IMPORTANT: this is where your gz_controllers.yaml is used
            "ros_args": f"--params-file {controller_params_path}",
        }.items(),
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-name",
            "half_robot",
            "-topic",
            "robot_description",
            "-x",
            "0.0",
            "-y",
            "0.0",
            "-z",
            "0.1",
            "-R",
            "0.0",
            "-P",
            "0.0",
            "-Y",
            "0.0",
        ],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist",
            "/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V",
            # Bridge for the arm controller trajectory topic
            "/arm_controller/joint_trajectory@trajectory_msgs/msg/JointTrajectory@gz.msgs.JointTrajectory",
        ],
        output="screen",
    )

    # DELAYED CONTROLLER SPAWNERS (start controllers after a short delay)
    delayed_controller_spawners = TimerAction(
        period=10.0,
        actions=[
            # Joint State Broadcaster
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[
                    "joint_state_broadcaster",
                    "--controller-manager-timeout",
                    "50",
                ],
                output="screen",
            ),
            # Diff Drive Controller (wheels)
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[
                    "diff_drive_controller",
                    "--controller-manager-timeout",
                    "50",
                ],
                output="screen",
            ),
            # Arm Controller (arm joints)
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[
                    "arm_controller",
                    "--controller-manager-timeout",
                    "50",
                ],
                output="screen",
            ),
        ],
    )

    return LaunchDescription(
        [
            node_robot_state_publisher,
            gazebo,
            spawn_robot,
            bridge,
            delayed_controller_spawners,
        ]
    )
