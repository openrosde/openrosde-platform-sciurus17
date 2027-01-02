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

# Check the plain Sciurus17 in its default setups only, and run every check even when an earlier one fails.
OPENROSDE_SCIURUS17_EXIT_CODE=0
case "$1" in
  sciurus17-ros1)
    bash "${OPENROSDE_SCIURUS17_CI_DIR}/check-example-behavior.bash" || OPENROSDE_SCIURUS17_EXIT_CODE=1
    ;;
  sciurus17-ros2)
    bash "${OPENROSDE_SCIURUS17_CI_DIR}/check-ros2-arms.bash" || OPENROSDE_SCIURUS17_EXIT_CODE=1
    bash "${OPENROSDE_SCIURUS17_CI_DIR}/check-example-behavior.bash" || OPENROSDE_SCIURUS17_EXIT_CODE=1
    ;;
  *)
    echo "Skipping the checks of the Sciurus17, since the setup is '$1'."
    ;;
esac
exit "${OPENROSDE_SCIURUS17_EXIT_CODE}"
