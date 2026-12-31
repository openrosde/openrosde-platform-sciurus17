# General guidelines and recommendations for writing 'Dockerfile':
# https://docs.docker.com/engine/userguide/eng-image/dockerfile_best-practices/

################################################################################

# Inherit from the OpenRoSDE base image of ROS 2 which provides all common tools.
ARG OPENROSDE_BASE_IMAGE=ghcr.io/openrosde/openrosde-base-ros2:main
FROM ${OPENROSDE_BASE_IMAGE}

################################################################################

# Install the Sciurus17 robot ROS 2 dependencies.
# https://github.com/rt-net/sciurus17_ros/tree/ros2

# Gather the dependencies of the robot from the ROS 2 repositories: the controllers, the simulation in Gazebo, the motion planning, the driver library of its motors, and the point clouds of its examples.
# The point clouds need 'libjsoncpp-dev' too, since the VTK packages of Ubuntu 26.04 name its CMake target without depending on it.
# The packages of RT Corporation are not released for Lyrical, so the colcon workspace of the platform builds them from the Git submodules of 'ros2/sciurus17_colcon_ws/src/', pinned by commit.
RUN apt-get update && apt-get install -y --no-install-recommends \
  libjsoncpp-dev \
  ros-lyrical-dynamixel-sdk \
  ros-lyrical-eigen3-cmake-module \
  ros-lyrical-gz-ros2-control \
  ros-lyrical-moveit \
  ros-lyrical-moveit-configs-utils \
  ros-lyrical-pcl-ros \
  ros-lyrical-ros2-control \
  ros-lyrical-ros2-controllers \
  ros-lyrical-yaml-cpp-vendor \
  && apt-get clean && rm -rf /var/lib/apt/lists/*

# Cache the models of Gazebo Fuel that the world of the Sciurus17 includes, 'Ground Plane', 'Sun', and 'Table' of OpenRobotics, so that the simulation runs with no network, as in the CI.
# https://app.gazebosim.org/OpenRobotics/fuel/models/Ground%20Plane
# https://app.gazebosim.org/OpenRobotics/fuel/models/Sun
# https://app.gazebosim.org/OpenRobotics/fuel/models/Table
# Fuel serves the latest version of a model only, so the build checks the version and the SHA-256 of 'model.sdf' that it served on 2026-12-30, and fails on any other, which then needs a review.
ARG OPENROSDE_FUEL_MODELS_DIR=/root/.gz/fuel/fuel.gazebosim.org/openrobotics/models
RUN . /opt/ros/lyrical/setup.sh \
  && gz fuel download -u "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Ground Plane" \
  && gz fuel download -u "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Sun" \
  && gz fuel download -u "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Table" \
  && echo "73be59778d84e631dd0996a0adc461af5e4c8717b93da7ee9151b9ae43e3ca25  ${OPENROSDE_FUEL_MODELS_DIR}/ground plane/5/model.sdf" | sha256sum --check \
  && echo "b10a6631cfac7340ad09c2fdfeb6d950afd3ec4daf1e7d0262c14adcf612d15a  ${OPENROSDE_FUEL_MODELS_DIR}/sun/3/model.sdf" | sha256sum --check \
  && echo "99fb1778308e10e4c28bf66238e17fc6feef78bc6898c3ab40adfaea6613c2e6  ${OPENROSDE_FUEL_MODELS_DIR}/table/4/model.sdf" | sha256sum --check

# Set the platform identifier as an environment variable.
ARG OPENROSDE_ROBOT_PLATFORM=sciurus17-ros2
ENV OPENROSDE_ROBOT_PLATFORM=${OPENROSDE_ROBOT_PLATFORM}

# Pass variables for version traceability.
ARG OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA
ENV OPENROSDE_DOCKER_IMAGE_VERSION=${OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA}
