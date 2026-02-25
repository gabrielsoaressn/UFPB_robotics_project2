#!/usr/bin/env python3
"""
Launcher completo: Nav2 + RViz para visualização

Este launcher inicia o Nav2 e o RViz2 configurado para visualizar:
- Costmaps (local e global)
- Caminho planejado
- Pose do robô
- LaserScan
- TF tree

Uso:
    ros2 launch robotics_class navigation_with_rviz_launch.py
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Diretórios
    pkg_dir = get_package_share_directory('robotics_class')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    params_file = LaunchConfiguration('params_file')
    rviz_config = LaunchConfiguration('rviz_config')

    # Arquivos padrão
    default_params_file = os.path.join(pkg_dir, 'params', 'nav2_params.yaml')
    # Tentar usar config customizada, caso contrário usar padrão do Nav2
    custom_rviz_config = os.path.join(pkg_dir, 'rviz', 'navigation_view.rviz')
    if os.path.exists(custom_rviz_config):
        default_rviz_config = custom_rviz_config
    else:
        default_rviz_config = os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')

    # Declarar launch arguments
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='True',
        description='Use simulation clock')

    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=default_params_file,
        description='Full path to param file')

    declare_rviz_config_cmd = DeclareLaunchArgument(
        'rviz_config',
        default_value=default_rviz_config,
        description='Full path to RViz config file')

    # Include do launcher de navegação
    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_dir, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': params_file,
        }.items()
    )

    # RViz2 Node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}]
    )

    # Launch Description
    ld = LaunchDescription()

    # Argumentos
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_rviz_config_cmd)

    # Launchers e nós
    ld.add_action(navigation_launch)
    ld.add_action(rviz_node)

    return ld
