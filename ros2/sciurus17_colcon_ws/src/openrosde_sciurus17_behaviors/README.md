# openrosde_sciurus17_behaviors

The `openrosde_sciurus17_behaviors` directory contains the FlexBE behavior package for the RT Sciurus17 platform on ROS 2.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Usage

Start the FlexBE behavior engine and WebUI:

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

The behavior moves the arm with MoveIt, so start the bringup and MoveIt first.

> [!WARNING]
> The behavior moves the arms as soon as it starts, at a tenth of the top speed of their joints, so start it on the real robot only with a person standing by the robot.

## Behaviors

| Behavior | Description |
| --- | --- |
| `Sciurus17 Example Behavior` | Example looping dance, where the right arm, then the left arm, move to their initial pose, then forward |

## External Resources

- FlexBE Behavior Engine: [https://github.com/FlexBE/flexbe_behavior_engine](https://github.com/FlexBE/flexbe_behavior_engine)
- FlexBE WebUI: [https://github.com/FlexBE/flexbe_webui](https://github.com/FlexBE/flexbe_webui)
