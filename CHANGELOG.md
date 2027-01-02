# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- The poses `l_arm_push_forward_pose` and `r_arm_push_forward_pose` give each arm a second pose in MoveIt (#11).
- The tests run the example behavior on ROS 1 and ROS 2 in Gazebo and check that the robot follows each move, and that it stops when the behavior stops (#11).
- The robot takes part in the benchmark of OpenRoSDE on ROS 1 and ROS 2, which gives every robot the same missions in simulation, and the CI runs each mission once (#11).

### Changed

- The parameter `speed_scaling` of the example behavior sets the speed of the arms, 0.1 by default, as in the examples of RT Corporation (#11).

### Fixed

- The example behavior moves both arms in every lap, which stood still after the first one (#11).

## [4.0.0-beta.1] - 2026-12-31

Version 4 of the Sciurus17 runs on ROS 2 beside ROS 1.
It goes with the core 4.0 of OpenRoSDE.
It is a beta, since this version has never run on a real Sciurus17, so keep a person beside the robot, with its emergency stop at hand, for its first motions.
On ROS 2 it is experimental, and has run in simulation only.
On ROS 1, the launch file of MoveIt for the real robot starts the drivers of the motors a second time beside the bringup (#4).

### Added

- The platform `sciurus17-ros2` runs the Sciurus17 on ROS 2 Lyrical, with the driver, a mock hardware, Gazebo, MoveIt, and a behavior of FlexBE, from the packages that RT Corporation publishes, and stays experimental, since no real robot has run it (#5).
- On ROS 2, the simulation runs without a screen, such as over SSH (#5).

### Changed

- **Breaking:** The platform on ROS 1 is now `sciurus17-ros1`, and its workspace moves from `ros/` to `ros1/` (#5).
  Migration: update the core and this repository together, then run `bash ./SWITCH-ROBOT-PLATFORM.bash sciurus17-ros1`, while the core still accepts the old name `sciurus17` with a warning.
- Every command that moves the real robot has a warning beside it, and `README.md` says what has run on real hardware so far (#5).

### Removed

- **Breaking:** The Terminator layouts are gone, since `RUN-TMUX-SESSION.bash` opens the same terminals (#5).

### Fixed

- The bringup reports a restart of the Chrony service that failed (#5).

## [3.1.0] - 2026-12-31

The first version of the Sciurus17 in its own repository.
It goes with the core 3.1 of OpenRoSDE.

### Added

- The platform `sciurus17` runs the RT Sciurus17 on ROS 1 Noetic, with MoveIt and Gazebo.

[Unreleased]: https://github.com/openrosde/openrosde-platform-sciurus17/compare/v4.0.0-beta.1...dev
[4.0.0-beta.1]: https://github.com/openrosde/openrosde-platform-sciurus17/compare/v3.1.0...v4.0.0-beta.1
[3.1.0]: https://github.com/openrosde/openrosde-platform-sciurus17/releases/tag/v3.1.0
