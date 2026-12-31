# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

[Unreleased]: https://github.com/openrosde/openrosde-platform-sciurus17/compare/v3.1.0...dev
[3.1.0]: https://github.com/openrosde/openrosde-platform-sciurus17/releases/tag/v3.1.0
