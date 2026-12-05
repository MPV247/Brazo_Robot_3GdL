import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    # Obtener el directorio del paquete
    pkg_name = 'robotic_arm'
    pkg_share = get_package_share_directory(pkg_name)

    # Ruta a tu archivo URDF (ajusta el nombre si es distinto)
    urdf_file_name = 'robot.urdf'
    urdf_path = os.path.join(pkg_share, 'urdf', urdf_file_name)

    # Leer el archivo URDF
    with open(urdf_path, 'r') as infp:
        robot_description_content = infp.read()

    # Nodo robot_state_publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_content}]
    )

    # Nodo joint_state_publisher_gui (permite mover las articulaciones con deslizadores)
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        output='screen'
    )

    # Nodo RViz2
    rviz_config_file = os.path.join(pkg_share, 'rviz', 'urdf_viz.rviz')
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file] if os.path.exists(rviz_config_file) else []
    )

    return LaunchDescription([
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node
    ])
