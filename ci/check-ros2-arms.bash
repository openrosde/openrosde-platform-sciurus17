#!/bin/bash

# This script checks that the Sciurus17 runs on ROS 2 with its controllers and MoveIt, as part of the CI of OpenRoSDE.
# It starts 'ci/sciurus17_ros2_check.launch.xml' three times: with the robot in Gazebo without a window, then with the launch file of the real robot on a mock hardware, whose joints follow their commands and which reaches no robot, then with the same file and the real driver on the motors that 'ci/simulate-motor-bus.py' simulates.
# The ROS client 'ci/check-ros2-arms.py' then checks the controllers and the cameras, plans and executes motions of both arms, the neck, and the waist through '/move_group', and opens and closes both grippers.
# It starts nothing in a container with a network interface other than the loopback that is up, so that only the simulated robot can move, as in the container of the CI, which is disconnected from every network before any check runs.
# 'ci/check-no-motion.bash' of the core allows its launch file, since 'ci/allowed-simulation-launches.txt' names it.
#
# Usage: bash ./ci/check-ros2-arms.bash [timeout]
#
# [timeout]: Seconds that each step of the check may wait for the nodes.
#            Default value is '120'.

################################################################################

# Resolve the folder of the checks, and name the timeout.
OPENROSDE_SCIURUS17_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENROSDE_SCIURUS17_CHECK_TIMEOUT="$1"
if [ -z "${OPENROSDE_SCIURUS17_CHECK_TIMEOUT}" ]; then
  OPENROSDE_SCIURUS17_CHECK_TIMEOUT=120
fi

# Refuse to start any node while a network interface other than the loopback is up, whose flags carry 'IFF_UP' (0x1).
# An entry of '/sys/class/net/' without flags, such as 'bonding_masters', is no interface.
for OPENROSDE_SCIURUS17_NETWORK_INTERFACE_DIR in /sys/class/net/*; do
  OPENROSDE_SCIURUS17_NETWORK_INTERFACE="$(basename "${OPENROSDE_SCIURUS17_NETWORK_INTERFACE_DIR}")"
  if [ "${OPENROSDE_SCIURUS17_NETWORK_INTERFACE}" = "lo" ] || [ ! -f "${OPENROSDE_SCIURUS17_NETWORK_INTERFACE_DIR}/flags" ]; then
    continue
  fi
  if (( $(cat "${OPENROSDE_SCIURUS17_NETWORK_INTERFACE_DIR}/flags") & 0x1 )); then
    echo "Error: The network interface '${OPENROSDE_SCIURUS17_NETWORK_INTERFACE}' is up, so this check starts no node: run it in a container without network, as the CI does."
    exit 1
  fi
done

################################################################################

# Keep the discovery of ROS 2 on the loopback, in a domain of its own, apart from the nodes that an earlier check of the job left.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID=77
unset ROS_STATIC_PEERS

# Start the robot of the given environment in a process group of its own, run the client against it, print the end of its log when the check failed, before the shutdown fills it, and stop every node of the launch file by stopping the group.
function openrosde-sciurus17-check-environment () {
  local OPENROSDE_SCIURUS17_ENVIRONMENT="$1"
  local OPENROSDE_SCIURUS17_LAUNCH_LOG_FILE OPENROSDE_SCIURUS17_LAUNCH_PID OPENROSDE_SCIURUS17_WAITED_SECONDS
  local OPENROSDE_SCIURUS17_CHECK_EXIT_CODE=0
  OPENROSDE_SCIURUS17_LAUNCH_LOG_FILE="$(mktemp "/tmp/openrosde-sciurus17-${OPENROSDE_SCIURUS17_ENVIRONMENT}-XXXXXX.log")"
  shift
  setsid ros2 launch "${OPENROSDE_SCIURUS17_CI_DIR}/sciurus17_ros2_check.launch.xml" "environment:=${OPENROSDE_SCIURUS17_ENVIRONMENT}" < /dev/null > "${OPENROSDE_SCIURUS17_LAUNCH_LOG_FILE}" 2>&1 &
  OPENROSDE_SCIURUS17_LAUNCH_PID=$!
  timeout "$((OPENROSDE_SCIURUS17_CHECK_TIMEOUT * 3))" python3 "${OPENROSDE_SCIURUS17_CI_DIR}/check-ros2-arms.py" --timeout "${OPENROSDE_SCIURUS17_CHECK_TIMEOUT}" "$@" || OPENROSDE_SCIURUS17_CHECK_EXIT_CODE=1
  if [ "${OPENROSDE_SCIURUS17_CHECK_EXIT_CODE}" -ne 0 ]; then
    echo "End of the log of 'ci/sciurus17_ros2_check.launch.xml' in '${OPENROSDE_SCIURUS17_ENVIRONMENT}':"
    tail -n 80 "${OPENROSDE_SCIURUS17_LAUNCH_LOG_FILE}"
  fi
  kill -INT -- "-${OPENROSDE_SCIURUS17_LAUNCH_PID}" > /dev/null 2>&1
  for OPENROSDE_SCIURUS17_WAITED_SECONDS in $(seq 1 30); do
    kill -0 -- "-${OPENROSDE_SCIURUS17_LAUNCH_PID}" > /dev/null 2>&1 || break
    sleep 1
  done
  kill -KILL -- "-${OPENROSDE_SCIURUS17_LAUNCH_PID}" > /dev/null 2>&1
  rm -f "${OPENROSDE_SCIURUS17_LAUNCH_LOG_FILE}"
  return "${OPENROSDE_SCIURUS17_CHECK_EXIT_CODE}"
}

################################################################################

# Check the environments one after the other, since their controllers take the same names, and fail if any failed.
OPENROSDE_SCIURUS17_EXIT_CODE=0
echo "Starting the Sciurus17 on ROS 2 in Gazebo, with no network..."
openrosde-sciurus17-check-environment gazebo --use-sim-time --cameras || OPENROSDE_SCIURUS17_EXIT_CODE=1
echo "Starting the launch file of the real Sciurus17 on ROS 2 on a mock hardware, with no network..."
openrosde-sciurus17-check-environment realworld || OPENROSDE_SCIURUS17_EXIT_CODE=1

# Start the simulated motors before the driver, whose port is the link that they create, and stop them after it, which tells whether a motor would have jumped.
echo "Starting the real driver of the Sciurus17 on ROS 2 on simulated motors, with no network..."
python3 "${OPENROSDE_SCIURUS17_CI_DIR}/simulate-motor-bus.py" /tmp/openrosde-sciurus17-motors < /dev/null &
OPENROSDE_SCIURUS17_MOTORS_PID=$!
for _ in $(seq 1 10); do
  [ ! -L /tmp/openrosde-sciurus17-motors ] || break
  sleep 1
done
openrosde-sciurus17-check-environment motors || OPENROSDE_SCIURUS17_EXIT_CODE=1
kill -TERM "${OPENROSDE_SCIURUS17_MOTORS_PID}" > /dev/null 2>&1
wait "${OPENROSDE_SCIURUS17_MOTORS_PID}" || OPENROSDE_SCIURUS17_EXIT_CODE=1
exit "${OPENROSDE_SCIURUS17_EXIT_CODE}"
