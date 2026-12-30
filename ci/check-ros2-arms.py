#!/usr/bin/env python3

"""Check the Sciurus17 on ROS 2, as 'ci/check-ros2-arms.bash' starts it, in Gazebo, on a mock hardware, or on simulated motors, with no network.

It checks, with a timeout:
- that the controller manager runs the controllers of the arms, the grippers, the neck, and the waist,
- that MoveIt plans and executes motions of both arms at once, of the neck, and of the waist through the action '/move_group', to named poses of the SRDF, after a turn of the neck and of the waist, which start in theirs,
- that both grippers open and close,
- and, with '--cameras', that the cameras of the head and of the chest publish images.

Usage: check-ros2-arms.py [--timeout <seconds>] [--use-sim-time] [--cameras]
"""

import argparse
import os
import sys
import time
import xml.etree.ElementTree as ElementTree

import rclpy
from ament_index_python.packages import get_package_share_directory
from control_msgs.action import ParallelGripperCommand
from controller_manager_msgs.msg import ControllerManagerActivity
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints
from moveit_msgs.msg import JointConstraint
from moveit_msgs.msg import MoveItErrorCodes
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy
from rclpy.qos import QoSProfile
from sensor_msgs.msg import Image
from sensor_msgs.msg import JointState

CONTROLLERS = {
    "joint_state_broadcaster",
    "left_arm_controller",
    "left_gripper_controller",
    "neck_controller",
    "right_arm_controller",
    "right_gripper_controller",
    "waist_yaw_controller",
}

# Named poses of the SRDF, or angles of joints in radians, with their planning group, in the order of the motions, which end where the robot started.
# The neck and the waist turn away first, since MoveIt answers a goal that is already reached without any motion.
POSES = (
    ("two_arm_init_pose", "two_arm_group"),
    ("two_arm_push_forward_pose", "two_arm_group"),
    ("two_arm_init_pose", "two_arm_group"),
    ({"neck_yaw_joint": 0.3, "neck_pitch_joint": 0.3}, "neck_group"),
    ("neck_init_pose", "neck_group"),
    ({"waist_yaw_joint": 0.3}, "waist_group"),
    ("waist_init_pose", "waist_group"),
)

# Angle of each gripper once open, in radians, since the left one opens towards negative angles.
OPEN_GRIPPERS = {"right": 0.8, "left": -0.8}

CAMERA_TOPICS = ("/head_camera/color/image_raw", "/chest_camera/image_raw")

# Largest error of a joint of an arm after a motion, and of a finger, which its controller stops within 0.1, in radians.
JOINT_TOLERANCE = 0.05
GRIPPER_TOLERANCE = 0.15


class RobotCheck:
    def __init__(self, timeout, use_sim_time):
        self.timeout = timeout
        self.node = rclpy.create_node("sciurus17_ros2_check", parameter_overrides=[Parameter("use_sim_time", value=use_sim_time)])
        self.joints = {}
        self.images = set()
        self.node.create_subscription(JointState, "/joint_states", lambda message: self.joints.update(zip(message.name, message.position)), 10)
        # The controllers are read from this topic, since every client of the service '/controller_manager/list_controllers' receives the answers to all of them, and a flood of answers pushes those of the spawners out of their queues.
        self.active_controllers = set()
        self.node.create_subscription(ControllerManagerActivity, "/controller_manager/activity", self.read_activity, QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.move_group = ActionClient(self.node, MoveGroup, "/move_group")

    def wait_for(self, condition, what):
        end = time.monotonic() + self.timeout
        while not condition():
            if time.monotonic() > end:
                raise RuntimeError(f"Waited {self.timeout} s in vain for {what}.")
            rclpy.spin_once(self.node, timeout_sec=0.1)

    def wait_for_result(self, future, what):
        self.wait_for(future.done, what)
        return future.result()

    def read_activity(self, message):
        self.active_controllers = {controller.name for controller in message.controllers if controller.state.label == "active"}

    def check_controllers(self):
        self.wait_for(lambda: CONTROLLERS <= self.active_controllers, "the controllers " + ", ".join(sorted(CONTROLLERS)))
        print("Every controller of the arms, the grippers, the neck, and the waist runs.")

    @staticmethod
    def read_pose(pose):
        srdf = os.path.join(get_package_share_directory("sciurus17_moveit_config"), "config", "sciurus17.srdf")
        states = [state for state in ElementTree.parse(srdf).getroot().iter("group_state") if state.get("name") == pose]
        return {joint.get("name"): float(joint.get("value")) for joint in states[0].iter("joint")}

    def move_to(self, pose, group):
        target = pose if isinstance(pose, dict) else self.read_pose(pose)
        goal = MoveGroup.Goal()
        goal.request.group_name = group
        goal.request.allowed_planning_time = 10.0
        goal.request.num_planning_attempts = 5
        goal.request.max_velocity_scaling_factor = 0.5
        goal.request.max_acceleration_scaling_factor = 0.5
        constraints = [JointConstraint(joint_name=name, position=position, tolerance_above=0.01, tolerance_below=0.01, weight=1.0) for name, position in target.items()]
        goal.request.goal_constraints = [Constraints(joint_constraints=constraints)]
        self.wait_for(self.move_group.server_is_ready, "the action '/move_group'")
        handle = self.wait_for_result(self.move_group.send_goal_async(goal), f"the answer to the goal '{pose}'")
        if not handle.accepted:
            raise RuntimeError(f"MoveIt refused the goal '{pose}'.")
        code = self.wait_for_result(handle.get_result_async(), f"the end of the motion to '{pose}'").result.error_code.val
        if code != MoveItErrorCodes.SUCCESS:
            raise RuntimeError(f"The motion to '{pose}' failed with the MoveIt error code {code}.")
        self.wait_for(lambda: all(abs(self.joints.get(name, 1e9) - position) < JOINT_TOLERANCE for name, position in target.items()), f"the joints to reach '{pose}'")
        print(f"The group '{group}' reached '{pose}'.")

    def check_gripper(self, side):
        joint = f"{side[0]}_gripper_joint"
        client = ActionClient(self.node, ParallelGripperCommand, f"/{side}_gripper_controller/gripper_cmd")
        self.wait_for(client.server_is_ready, f"the action of the {side} gripper")
        for position in (OPEN_GRIPPERS[side], 0.0):
            goal = ParallelGripperCommand.Goal()
            goal.command.name = [joint]
            goal.command.position = [position]
            handle = self.wait_for_result(client.send_goal_async(goal), f"the answer of the {side} gripper")
            if not handle.accepted:
                raise RuntimeError(f"The {side} gripper refused to move to {position}.")
            self.wait_for_result(handle.get_result_async(), f"the end of the motion of the {side} gripper")
            self.wait_for(lambda target=position: abs(self.joints.get(joint, 1e9) - target) < GRIPPER_TOLERANCE, f"the {side} gripper to reach {position}")
        print(f"The {side} gripper opened and closed.")

    def check_cameras(self):
        for topic in CAMERA_TOPICS:
            self.node.create_subscription(Image, topic, lambda message, topic=topic: self.images.add(topic) if message.data else None, 10)
        self.wait_for(lambda: self.images == set(CAMERA_TOPICS), "the images of both cameras")
        print("The cameras of the head and of the chest publish images.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--use-sim-time", action="store_true")
    parser.add_argument("--cameras", action="store_true")
    arguments = parser.parse_args()
    rclpy.init()
    check = RobotCheck(arguments.timeout, arguments.use_sim_time)
    try:
        check.check_controllers()
        if arguments.cameras:
            check.check_cameras()
        for pose, group in POSES:
            check.move_to(pose, group)
        for side in OPEN_GRIPPERS:
            check.check_gripper(side)
    except RuntimeError as error:
        print(f"Error: {error}")
        return 1
    print("The Sciurus17 runs on ROS 2 with its controllers and MoveIt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
