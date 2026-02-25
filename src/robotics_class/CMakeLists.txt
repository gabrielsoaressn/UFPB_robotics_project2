cmake_minimum_required(VERSION 3.8)
project(robotics_class)

# Compilação com warnings
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Dependências
find_package(ament_cmake REQUIRED)
find_package(nav2_common REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)

# Instalar diretórios
install(DIRECTORY
  behavior_trees
  launch
  params
  rviz
  DESTINATION share/${PROJECT_NAME}/
)

# Instalar scripts Python
install(PROGRAMS
  send_nav_goal.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
