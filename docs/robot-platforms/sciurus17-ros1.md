# Sciurus17

Platform-specific documentation for the [RT Sciurus17](https://rt-net.jp/products/sciurus17/) within OpenRoSDE.

## 🔗 External Resources

- Product page: [https://rt-net.jp/products/sciurus17/](https://rt-net.jp/products/sciurus17/)
- ROS wiki: [http://wiki.ros.org/sciurus17](http://wiki.ros.org/sciurus17)
- GitHub repository (sciurus17_ros): [https://github.com/rt-net/sciurus17_ros](https://github.com/rt-net/sciurus17_ros)
- GitHub repository (sciurus17_description): [https://github.com/rt-net/sciurus17_description](https://github.com/rt-net/sciurus17_description)

## 🔩 Hardware Overview

The RT Sciurus17 platform consists of the following components:

- **Robot:** RT Sciurus17 upper-body humanoid robot with 17 axes: 7 in each arm, 1 at the waist, and 2 in the neck.
- **Robot computer:** Reached over SSH as `sciurus-host.local`.
- **Grippers:** One gripper with two fingers on each arm, with 1 axis each beside the 17.
- **Head camera:** Intel RealSense D435 depth sensor.

## ⚙️ Platform Configuration

Clone this platform into `extensions/` of the core of OpenRoSDE, then switch to the RT Sciurus17 platform:

```shell
git clone https://github.com/openrosde/openrosde-platform-sciurus17.git extensions/openrosde-platform-sciurus17
bash ./SWITCH-ROBOT-PLATFORM.bash sciurus17-ros1
```

> [!NOTE]
> The switch creates the `.env.custom` file of the core with the RT Sciurus17 configuration of `env/sciurus17-ros1.env`, then clones the Git submodules of every extension and applies their patches.

## 🌐 Network Configuration

The RT Sciurus17 robot uses mDNS host names for network discovery.

| Device | Host Name | Notes |
| --- | --- | --- |
| RT Sciurus17 | `sciurus-host.local` | Default mDNS hostname |

To connect to the real robot, update the ROS master hostname in `.env.custom`:

```shell
OPENROSDE_ROS_REMOTE_HOSTNAME=sciurus-host.local
```

## 🚀 Gazebo Simulation

Start the RT Sciurus17 Gazebo simulation using the `tmux` session of the platform:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-gazebo
```

Or start the launch files manually in the Docker container:

```shell
roslaunch openrosde_sciurus17_launch sciurus17_bringup_default_gazebo.launch
roslaunch openrosde_sciurus17_launch sciurus17_moveit_default_gazebo.launch
roslaunch openrosde_sciurus17_launch sciurus17_rviz_default.launch
```

## 🕐 Clock Synchronization

The RT Sciurus17 robot requires clock synchronization between the host machine and the robot via Chrony.
Run the following script to restart the Chrony service on both the host and the robot:

```shell
bash ./RESTART-CHRONY-SERVICE.bash
```

> [!NOTE]
> The script connects to the robot via SSH using the default credentials (`sciurus` / `sciurus`).
> The robot hostname comes from `OPENROSDE_ROBOT_HOSTNAME` in `.env.custom`, which the switch to the platform copies from `env/sciurus17-ros1.env` (default: `sciurus-host.local`).

## 🤖 Real Robot Operation

> [!CAUTION]
> The driver on the robot turns the motors on and **moves both arms, the neck, and the waist to their home position as soon as it starts**, and the arms fall once it stops.
> Clear the space around the robot, support the arms before you stop the driver, and stay beside the robot.

> [!IMPORTANT]
> Before operating the real robot, run `RESTART-CHRONY-SERVICE.bash` to synchronize the host and robot clocks.
> Set up the USB serial device by running `rosrun sciurus17_tools create_udev_rules` once on the computer of the robot, since the driver runs there, and rebooting it.

Bring up the RT Sciurus17 robot from the Ubuntu development machine, with the host name of the ROS master that `OPENROSDE_ROS_REMOTE_HOSTNAME` names:

```shell
bash ./BRINGUP-ROS-ROBOT.bash <rosmaster-hostname> #[docker-project]
```

Then start RViz and MoveIt using the `tmux` session of the platform:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-realworld
```

Or start the launch files manually in the Docker container:

```shell
roslaunch openrosde_sciurus17_launch sciurus17_moveit_default_realworld.launch
roslaunch openrosde_sciurus17_launch sciurus17_rviz_default.launch
```

## 📋 Launch Files Reference

The following launch files are available for the RT Sciurus17 platform (package: `openrosde_sciurus17_launch`):

| Launch File | Description |
| --- | --- |
| `sciurus17_bringup_default_gazebo.launch` | RT Sciurus17 Gazebo simulation (without MoveIt and RViz) |
| `sciurus17_moveit_default_gazebo.launch` | MoveIt motion planning (Gazebo) |
| `sciurus17_moveit_default_realworld.launch` | MoveIt motion planning (real robot) |
| `sciurus17_rviz_default.launch` | RViz visualization (both Gazebo and real robot) |

## 🧪 FlexBE Behavior

The `openrosde_sciurus17_flexbe_behaviors` package provides an example behavior that moves the right arm, then the left arm, to their initial pose, then each of them forward, in a loop, using `SrdfStateToMoveit` of `openrosde_flexbe_states` of the core and `WaitState`.
Its parameter `speed_scaling` is the part of the top speed and acceleration of the joints that MoveIt uses, `0.1` by default, as in the arm examples of RT Corporation.
The poses are `r_arm_init_pose`, `l_arm_init_pose`, `r_arm_push_forward_pose`, and `l_arm_push_forward_pose` of the SRDF, where a patch of `patches/ros1/` adds the last two, as halves of `two_arm_push_forward_pose` of RT Corporation on ROS 2.

To start the FlexBE behavior engine and app:

```shell
roslaunch openrosde_launch flexbe_app_default.launch
```

Load the `Sciurus17 Example Behavior` behavior in the FlexBE App and press **Start**.

> [!CAUTION]
> The behavior moves the arms as soon as it starts, at a tenth of the top speed of their joints, so start it on the real robot only with a person standing by the robot.
> This version of the behavior has only run in the Gazebo simulation.

## 📜 Third-Party Software and Licensing

This platform is distributed under the [Apache License 2.0](../../LICENSE).
Its Catkin workspace builds two Git submodules of RT Corporation, each under its own license:

| Component | Source | License |
| --- | --- | --- |
| `sciurus17_ros` | Git submodule from [https://github.com/rt-net/sciurus17_ros](https://github.com/rt-net/sciurus17_ros), branch `master` | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) (RT Corporation) |
| `sciurus17_description` | Git submodule from [https://github.com/rt-net/sciurus17_description](https://github.com/rt-net/sciurus17_description), branch `main` | Non-commercial license of RT Corporation (非商用使用許諾規約) |
| `openrosde_sciurus17_launch`, `openrosde_sciurus17_behaviors` (this repository) | [https://github.com/openrosde/openrosde-platform-sciurus17](https://github.com/openrosde/openrosde-platform-sciurus17) | [Apache-2.0](../../LICENSE) (Coarobo GK) |

> [!WARNING]
> `sciurus17_description` holds the description and the meshes of the robot under the non-commercial license of RT Corporation, which allows research and education only.
> Any commercial use needs a prior agreement with RT Corporation, as its license says: [https://github.com/rt-net/sciurus17_description/blob/main/LICENSE](https://github.com/rt-net/sciurus17_description/blob/main/LICENSE).
> This repository only pins it as a Git submodule and never redistributes it.
