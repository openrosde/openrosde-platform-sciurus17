# Sciurus17 on ROS 2

Platform-specific documentation for the [RT Sciurus17](https://rt-net.jp/products/sciurus17/) on ROS 2 Lyrical Luth within OpenRoSDE, beside the platform `sciurus17-ros1` of the same robot on ROS 1 Noetic, which [sciurus17-ros1.md](sciurus17-ros1.md) describes.
The robot itself is the same on both, so that page describes its hardware once.

> [!WARNING]
> **On ROS 2, this platform is experimental: it has run in Gazebo, on a mock hardware, and on simulated motors only, and never on a real Sciurus17, since its maintainers have no access to the robot.**

## 🔗 External Resources

- GitHub repository (sciurus17_ros, branch `ros2`): [https://github.com/rt-net/sciurus17_ros/tree/ros2](https://github.com/rt-net/sciurus17_ros/tree/ros2)
- GitHub repository (sciurus17_description, branch `ros2`): [https://github.com/rt-net/sciurus17_description/tree/ros2](https://github.com/rt-net/sciurus17_description/tree/ros2)
- GitHub repository (rt_manipulators_cpp, branch `ros2`): [https://github.com/rt-net/rt_manipulators_cpp/tree/ros2](https://github.com/rt-net/rt_manipulators_cpp/tree/ros2)
- ROS 2 in OpenRoSDE: [https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)

## ⚙️ Platform Configuration

Clone this platform into `extensions/` of the core of OpenRoSDE, then switch to the platform on ROS 2:

```shell
git clone https://github.com/openrosde/openrosde-platform-sciurus17.git extensions/openrosde-platform-sciurus17
bash ./SWITCH-ROBOT-PLATFORM.bash sciurus17-ros2
```

| Item      | Value                                                                                                                          |
| --------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Image     | `sciurus17-ros2-devel`, built from `docker/sciurus17-ros2-devel/Dockerfile` on `openrosde-base-ros2`                           |
| Workspace | `ros2/sciurus17_colcon_ws/`, with `openrosde_sciurus17_launch`, `openrosde_sciurus17_behaviors`, and the packages of the maker |
| Panes     | `tmux/sciurus17-ros2.panes`, in the layouts `default-gazebo` and `default-realworld`                                           |
| Domain    | `OPENROSDE_ROS2_DOMAIN_ID=0`, which every machine of the session must share                                                    |

RT Corporation releases its ROS 2 packages for Jazzy, so the workspace builds them from the Git submodules `sciurus17_ros`, `sciurus17_description`, and `rt_manipulators_cpp`, each pinned at one commit.
In `patches/ros2/sciurus17_colcon_ws/src/sciurus17_ros/`, `0001-build-on-lyrical.patch` makes them build and run on Lyrical, `0002-refuse-unread-joint-positions.patch` refuses to start the driver when a motor does not give its position, and `0003-add-forward-poses.patch` adds the two poses of the example behavior that the SRDF lacks.
No launch file of this platform starts a camera of the real robot: the driver of its chest camera, `usb_cam`, is not released for Lyrical, and the image holds no driver of its head camera, a RealSense.

## 🔀 Name Changes

Both platforms start the same parts of the robot.
These names change on ROS 2, so an application that uses one of them needs the new one:

| Name                        | ROS 1                                                                                                             | ROS 2                                                                                 |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Launch files of MoveIt      | `sciurus17_moveit_default_gazebo.launch` and `sciurus17_moveit_default_realworld.launch`                          | `sciurus17_moveit_default.launch.xml environment:=<environment>`                      |
| Launch file of RViz         | `sciurus17_rviz_default.launch`                                                                                   | `sciurus17_rviz_default.launch.xml environment:=<environment>`                        |
| Groups of the grippers      | `r_hand_group` and `l_hand_group`                                                                                 | `r_gripper_group` and `l_gripper_group`                                               |
| Joints of the grippers      | `r_hand_joint` and `l_hand_joint`                                                                                 | `r_gripper_joint` and `l_gripper_joint`                                               |
| Controllers                 | Under `/sciurus17/controller1` to `/sciurus17/controller3`, such as `/sciurus17/controller1/right_arm_controller` | At the root, such as `/right_arm_controller`                                          |
| Controllers of the grippers | `right_hand_controller` and `left_hand_controller`                                                                | `right_gripper_controller` and `left_gripper_controller`                              |
| Topics of the cameras       | `/sciurus17/camera/color/image_raw` and `/sciurus17/chest_camera_node/image`                                      | `/head_camera/color/image_raw` and `/chest_camera/image_raw`, in the simulation alone |
| Action of the grippers      | `control_msgs/GripperCommand`                                                                                     | `control_msgs/action/ParallelGripperCommand`                                          |
| Robot description           | Parameter `/robot_description`                                                                                    | Topic `/robot_description`, a latched `std_msgs/msg/String`                           |
| SRDF                        | Parameter `/robot_description_semantic`                                                                           | Topic `/robot_description_semantic`, a latched `std_msgs/msg/String`                  |
| Action of MoveIt            | `/move_group`                                                                                                     | `/move_group`, which upstream names `/move_action`                                    |

## 🎮 Gazebo Simulation

Open the `tmux` session of the simulation, whose panes start the bringup, RViz, and MoveIt, each after a key press:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-gazebo
```

Press `l` in each pane, which keeps the simulation on this machine, away from a real robot on the network.

Plan and execute a motion with the panel `MotionPlanning` of RViz, or send a goal to the action `/move_group`.
The cameras of the head and of the chest publish on `/head_camera/color/image_raw` and `/chest_camera/image_raw`.

The [examples of RT Corporation](https://github.com/rt-net/sciurus17_ros/tree/ros2/sciurus17_examples) run once the bringup and MoveIt do, by their name, such as `gripper_control`, `pose_groupstate`, `neck_control`, `waist_control`, or `pick_and_place_right_arm_waist`:

```shell
ros2 launch openrosde_sciurus17_launch sciurus17_example_default.launch.xml environment:=gazebo example:=pose_groupstate
```

> [!WARNING]
> An example moves the robot as soon as it starts, so start one with `environment:=realworld` only with a person standing by the robot.
> `Ctrl+C` on an example does not stop the robot, since MoveIt finishes the motion that it was given.

Stop a motion of MoveIt with this command, or with the button `Stop` of the panel `MotionPlanning` of RViz when the same panel started the motion, since the button stays disabled for any other:

```shell
ros2 topic pub --once /trajectory_execution_event std_msgs/msg/String "{data: stop}"
```

The arms then hold their position, unless an example still runs, since it ignores the stop and sends its next motion.

## 🧰 Mock Hardware

The launch file of the real robot also runs with no robot and no simulation, on joints that follow their commands, which suits a test of an application:

```shell
ros2 launch openrosde_sciurus17_launch sciurus17_bringup_default_realworld.launch.xml use_mock_hardware:=true
```

## 🤖 Real Robot

> [!CAUTION]
> Nobody has run these steps on a real Sciurus17, since the maintainers of this platform have no access to the robot.
> The driver turns the torque of every motor on as soon as it starts, and the arms fall once it stops, so support them and keep everyone out of their reach.
> The driver holds each joint where it is, but a joint that rests beyond its limit moves back to it at once.

The driver talks to the motors over the USB cable of the robot, so it runs on the machine that the cable is plugged into.
The container shares the folder `/dev` of that machine, so it sees the port of the robot under the same name, also when the cable is plugged in later.

1. Install the udev rule of the package `sciurus17_tools` of RT Corporation on that machine, outside the container, and restart the machine, which creates the port `/dev/sciurus17spine`:

    ```shell
    sudo cp ./extensions/openrosde-platform-sciurus17/ros2/sciurus17_colcon_ws/src/sciurus17_ros/sciurus17_tools/rules/91-sciurus17.rules /etc/udev/rules.d/
    ```

2. Open the `tmux` session of the real robot, and start the bringup:

    ```shell
    bash ./RUN-TMUX-SESSION.bash "${USER}" default-realworld
    ```

    Press `l` in each pane, since the driver, RViz, and MoveIt all run on this machine.

3. Start RViz and MoveIt from their panes, then plan a first motion at a low speed, with `Velocity Scaling` and `Accel. Scaling` of the panel `MotionPlanning` at `0.1`.

## 📋 Launch Files Reference

The following launch files are available for the platform (package: `openrosde_sciurus17_launch`):

| Launch File                                      | Description                                                                                 |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| `sciurus17_bringup_default_gazebo.launch.xml`    | RT Sciurus17 Gazebo simulation, with `gui:=false` for the server alone                      |
| `sciurus17_bringup_default_realworld.launch.xml` | RT Sciurus17 driver on the port `port_name`, with `use_mock_hardware:=true` for no robot    |
| `sciurus17_example_default.launch.xml`           | Example `example` of RT Corporation, with `environment:=gazebo` or `environment:=realworld` |
| `sciurus17_moveit_default.launch.xml`            | MoveIt motion planning, with `environment:=gazebo` or `environment:=realworld`              |
| `sciurus17_rviz_default.launch.xml`              | RViz visualization, with `environment:=gazebo` or `environment:=realworld`                  |

## 🧪 FlexBE Behavior

The `openrosde_sciurus17_flexbe_behaviors` package provides an example behavior that moves the right arm, then the left arm, to their initial pose, then each of them forward, in a loop, using `SrdfStateToMoveit` of `openrosde_flexbe_states` of the core and `WaitState`.
Its parameter `speed_scaling` is the part of the top speed and acceleration of the joints that MoveIt uses, `0.1` by default, as in the arm examples of RT Corporation.

To start the FlexBE behavior engine and WebUI:

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

Start the bringup and MoveIt, then load the `Sciurus17 Example Behavior` behavior in the WebUI and start it.

> [!WARNING]
> The behavior moves the arms as soon as it starts, at a tenth of the top speed of their joints, so start it on the real robot only with a person standing by the robot.

## 🧪 Continuous Integration

- The CI of the core builds `sciurus17-ros2-devel` on the base image of ROS 2 and tests the setup `sciurus17-ros2`: it builds the colcon workspace, checks the robot model through `rosbridge`, and resolves every launch entry point of the panes, with the files that it includes and the programs that it runs.
- `ci/check-in-container.bash` then runs `ci/check-ros2-arms.bash` in the container with no network, which starts `ci/sciurus17_ros2_check.launch.xml` with the robot in Gazebo without a window, then with the launch file of the real robot on a mock hardware, then with the same file and the real driver on simulated motors.
- `ci/simulate-motor-bus.py` answers as the 19 motors of the robot on a pseudo terminal, and fails when a motor would have jumped as the driver turned its torque on.
- `ci/check-ros2-arms.py` checks in each the controllers, plans and executes motions of both arms, the neck, and the waist through `/move_group`, and opens and closes both grippers, and it checks the images of both cameras in Gazebo.
- It then runs `ci/check-example-behavior.bash`, which drives the robot for three laps of the example behavior in Gazebo, with MoveIt, and fails unless every motion moves it and a stop leaves it still.

## 📜 Third-Party Software and Licensing

This platform is distributed under the [Apache License 2.0](../../LICENSE).
Its colcon workspace builds three Git submodules of RT Corporation, and its image holds three models of Gazebo Fuel, each under its own license:

| Component                                 | Source                                                                                                                               | License                                                                  |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| `sciurus17_ros`                           | Git submodule from [https://github.com/rt-net/sciurus17_ros](https://github.com/rt-net/sciurus17_ros), branch `ros2`                 | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) (RT Corporation) |
| `rt_manipulators_cpp`                     | Git submodule from [https://github.com/rt-net/rt_manipulators_cpp](https://github.com/rt-net/rt_manipulators_cpp), branch `ros2`     | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) (RT Corporation) |
| `sciurus17_description`                   | Git submodule from [https://github.com/rt-net/sciurus17_description](https://github.com/rt-net/sciurus17_description), branch `ros2` | Non-commercial license of RT Corporation (非商用使用許諾規約)            |
| Models `Ground Plane`, `Sun`, and `Table` | Gazebo Fuel, from [https://app.gazebosim.org/OpenRobotics](https://app.gazebosim.org/OpenRobotics)                                   | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) (OpenRobotics)         |

> [!WARNING]
> `sciurus17_description` holds the description and the meshes of the robot under the non-commercial license of RT Corporation, which allows research and education only.
> Any commercial use needs a prior agreement with RT Corporation, as its license says: [https://github.com/rt-net/sciurus17_description/blob/ros2/LICENSE](https://github.com/rt-net/sciurus17_description/blob/ros2/LICENSE).
> This repository only pins it as a Git submodule and never redistributes it.
