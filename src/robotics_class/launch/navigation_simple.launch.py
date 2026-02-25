import os

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessStart

from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Get the launch directory
    pkg_share = get_package_share_directory('robotics_class')

    default_params = os.path.join(pkg_share, 'params', 'nav2_params.yaml')
    bt_xml_file = os.path.join(pkg_share, 'behavior_trees', 'my_nav_to_pose_bt.xml')

    use_sim_time = LaunchConfiguration('use_sim_time')

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Gazebo simulation time if true'
    )

    # Define the nodes to be launched
    bt_navigator_node = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[
            default_params,
            {'use_sim_time': use_sim_time,
             'default_bt_xml_filename': bt_xml_file
            }
        ],
        remappings=[
            ('/navigate_to_pose', 'navigate_to_pose')
        ]
    )

    controllers_node = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[default_params, {'use_sim_time': use_sim_time}],
        remappings=[
            ('/cmd_vel', 'jetauto/cmd_vel')]
    )

    behaviour_node = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[default_params, {'use_sim_time': use_sim_time}]
    )

    planner_node = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[default_params, {'use_sim_time': use_sim_time}]
    )

    lifecycle_manager_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'autostart': True,
            'node_names': [
                'controller_server', 'behavior_server',
                'planner_server', 'bt_navigator'
            ]
        }]
    )

    delayed_lifecycle_manager_node = RegisterEventHandler(
        OnProcessStart(
            target_action=planner_node,
            on_start=[
                TimerAction(
                    period=2.5,
                    actions=[lifecycle_manager_node]
                )
            ]
        )
    )

    return LaunchDescription([
        declare_use_sim_time_cmd,
        bt_navigator_node,
        controllers_node,
        behaviour_node,
        planner_node,
        delayed_lifecycle_manager_node
    ])
