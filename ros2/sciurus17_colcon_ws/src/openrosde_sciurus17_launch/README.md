# openrosde_sciurus17_launch

The `openrosde_sciurus17_launch` package provides the launch files of the RT Sciurus17 platform on ROS 2, `sciurus17-ros2`, beside the package of the same name in `ros1/sciurus17_catkin_ws/` for the platform on ROS 1.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Gazebo Simulation

Recommended startup order:

```shell
ros2 launch openrosde_sciurus17_launch sciurus17_bringup_default_gazebo.launch.xml
ros2 launch openrosde_sciurus17_launch sciurus17_moveit_default.launch.xml environment:=gazebo
ros2 launch openrosde_sciurus17_launch sciurus17_rviz_default.launch.xml environment:=gazebo
```

To start the same Gazebo stack in the `tmux` session of the platform:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-gazebo
```

## Real Robot

The launch files have never run on a real Sciurus17, as the [guide of the platform](../../../../docs/robot-platforms/sciurus17-ros2.md#-real-robot) says.

> [!CAUTION]
> The driver turns the torque of every motor on as soon as it starts, and the arms fall once it stops, so support them and keep everyone out of their reach.
> The driver holds each joint where it is, but a joint that rests beyond its limit moves back to it at once.

Recommended startup order:

```shell
ros2 launch openrosde_sciurus17_launch sciurus17_bringup_default_realworld.launch.xml
ros2 launch openrosde_sciurus17_launch sciurus17_moveit_default.launch.xml environment:=realworld
ros2 launch openrosde_sciurus17_launch sciurus17_rviz_default.launch.xml environment:=realworld
```

`use_mock_hardware:=true` runs the bringup of the real robot with no robot, on joints that follow their commands.

> [!WARNING]
> An example moves the robot as soon as it starts, both arms and then the grippers with the default `gripper_control`, so start one on the real robot only with a person standing by the robot.

## Launch Files

| Launch File                                      | Description                                                                                 |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| `sciurus17_bringup_default_gazebo.launch.xml`    | RT Sciurus17 Gazebo simulation, with `gui:=false` for the server alone                      |
| `sciurus17_bringup_default_realworld.launch.xml` | RT Sciurus17 driver on the port `port_name`, with `use_mock_hardware:=true` for no robot    |
| `sciurus17_example_default.launch.xml`           | Example `example` of RT Corporation, with `environment:=gazebo` or `environment:=realworld` |
| `sciurus17_moveit_default.launch.xml`            | MoveIt motion planning, with `environment:=gazebo` or `environment:=realworld`              |
| `sciurus17_rviz_default.launch.xml`              | RViz visualization, with `environment:=gazebo` or `environment:=realworld`                  |
