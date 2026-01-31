cmake_minimum_required(VERSION 3.5)
project(half_robot_description)

find_package(ament_cmake REQUIRED)

# Default to c++14 if not set
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

# Find ament build system
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)

# Install all folders
install(DIRECTORY launch urdf meshes config textures
 DESTINATION share/${PROJECT_NAME}
)

# Install license file if exists 
if(EXISTS LICENSE)
 INSTALL(FILES LICENSE 
       DESTINATION share/${PROJECT_NAME})	
endif()

# Declare this as an ament package
ament_package()