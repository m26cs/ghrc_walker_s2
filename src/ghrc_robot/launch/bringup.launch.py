import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    urdf = os.path.join(get_package_share_directory('ghrc_robot'), 'urdf', 's2_kinematic.urdf')
    with open(urdf, 'r') as infp:
        robot_desc = infp.read()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_desc}]
        ),
        Node( # هذا هو الكود الخاص بنا!
            package='ghrc_control',
            executable='robot_dancer',
            name='robot_dancer',
            output='screen'
        )
    ])
