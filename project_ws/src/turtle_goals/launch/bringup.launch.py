# Starts turtlesim, the goal server and the goal checker. Include this from your own launch file.
#   ros2 launch turtle_goals bringup.launch.py seed:=7
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    seed = LaunchConfiguration('seed')
    return LaunchDescription([
        DeclareLaunchArgument('seed', default_value='-1',
                              description='Same seed = same goals. -1 = new random goals'),
        Node(package='turtlesim', executable='turtlesim_node', name='turtlesim'),
        Node(package='turtle_goals', executable='goal_server', name='goal_server',
             parameters=[{'seed': seed}], output='screen'),
        Node(package='turtle_goals', executable='goal_checker', name='goal_checker',
             output='screen'),
    ])
