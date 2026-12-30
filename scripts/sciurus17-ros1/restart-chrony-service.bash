#!/bin/bash

# This script restarts the Chrony service on the Sciurus17 robot by SSH, as 'RESTART-CHRONY-SERVICE.bash' calls it when 'sciurus17-ros1' is the active platform.
# It runs with every 'OPENROSDE_*' variable exported by 'scripts/load-openrosde-env.bash'.
#
# Usage: bash ./scripts/sciurus17-ros1/restart-chrony-service.bash

################################################################################

# Restart the Chrony service on the robot machine.
OPENROSDE_ROBOT_USER="sciurus"
OPENROSDE_ROBOT_PASSWORD="sciurus"

echo "Connecting to the robot machine at ${OPENROSDE_ROBOT_USER}@${OPENROSDE_ROBOT_HOSTNAME} via SSH (password required: ${OPENROSDE_ROBOT_PASSWORD})..."

if ! ssh -t -l ${OPENROSDE_ROBOT_USER} ${OPENROSDE_ROBOT_HOSTNAME} 'bash -l -c "
echo \"Restarting the Chrony service on the robot machine (password required: '${OPENROSDE_ROBOT_PASSWORD}')...\";
sudo service chrony restart || exit 1;
echo \"Waiting for 5 seconds to ensure the Chrony service restarts...\";
sleep 5;
echo \"Checking Chrony service status...\";
sudo systemctl status --no-pager chrony;
chronyc sources;
"'; then
  echo "Error: The Chrony service did not restart on the robot machine, or its state could not be read." >&2
  exit 1
fi

echo "Chrony service restarted on the robot machine."
