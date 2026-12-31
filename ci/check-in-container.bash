#!/bin/bash

# This script runs the checks of the Sciurus17 platform inside the container of a setup, as part of the CI of OpenRoSDE.
# 'ci/run-extension-checks.bash' of the core runs it once the workspaces of the setup are built and sourced, in the container that 'ci/test-ros-workspaces.bash' disconnected from every network.
#
# Usage: bash ./ci/check-in-container.bash <robot-setup>
#
# <robot-setup>: The setup that the CI tests, which activates this platform, such as 'sciurus17-ros1' or 'sciurus17-ros2'.

################################################################################

# Resolve the folder of the checks.
OPENROSDE_SCIURUS17_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check the plain Sciurus17 on ROS 2 only, since the platform has no check of its own on ROS 1.
case "$1" in
  sciurus17-ros2)
    bash "${OPENROSDE_SCIURUS17_CI_DIR}/check-ros2-arms.bash"
    ;;
  *)
    echo "Skipping the check of the Sciurus17 on ROS 2, since the setup is '$1'."
    ;;
esac
