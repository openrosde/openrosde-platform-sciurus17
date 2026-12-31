#!/usr/bin/env python3

"""Answer as the 19 Dynamixel motors of a Sciurus17 on a pseudo terminal, so that its real driver runs with no robot, as 'ci/check-ros2-arms.bash' starts it.

Each motor turns towards its goal at a limited speed once its torque is on, and speaks the part of the Dynamixel protocol 2.0 that the driver uses: https://emanual.robotis.com/docs/en/dxl/protocol2/
It stops at 'SIGTERM', and fails when no torque was turned on, when a motor would have jumped as its torque came on, or when a goal left the range of a motor.

Usage: simulate-motor-bus.py <link>

<link>: Path of the symbolic link to create to the pseudo terminal, which the driver opens as its port.
"""

import os
import pty
import select
import signal
import struct
import sys
import time
import tty

# Identifiers of the motors: the right arm with its gripper, the left arm with its gripper, the waist, and the neck.
RIGHT_ARM, LEFT_ARM, WAIST_AND_NECK = range(2, 10), range(10, 18), range(18, 21)

# Position of a joint at 0 rad and largest position of a motor, in ticks of 0.088 degrees, and speed of a motor in ticks per second, about 6 rad/s.
CENTER, LARGEST_POSITION, SPEED = 2048, 4095, 3900.0

# Position of each motor at the start, away from 0 rad, so that a driver that sends 0 rad first shows as a jump, and within the limits of its joint, back to which the driver moves a joint that rests beyond them.
# The second joint of the right arm turns towards negative angles alone, and that of the left arm towards positive ones, while the elbow and the gripper of each arm turn the other way.
START_OFFSET = 50
START_POSITIONS = {
    **{identifier: CENTER + START_OFFSET for identifier in (*RIGHT_ARM, *WAIST_AND_NECK)},
    **{identifier: CENTER - START_OFFSET for identifier in LEFT_ARM},
    RIGHT_ARM[1]: CENTER - START_OFFSET,
    LEFT_ARM[1]: CENTER + START_OFFSET,
}

# Largest difference between the goal and the position of a motor as its torque comes on, in ticks.
LARGEST_JUMP = 5

# Registers of the X series, and the area in which the driver maps the registers that it reads together, with the addresses that it maps.
TORQUE_ENABLE, GOAL_POSITION, PRESENT_POSITION, INPUT_VOLTAGE, TEMPERATURE = 64, 116, 132, 144, 146
MAXIMUM_POSITION = 48
INDIRECT_ADDRESS, INDIRECT_DATA, INDIRECT_COUNT = 578, 634, 28

PING, READ, WRITE, STATUS, SYNC_READ, SYNC_WRITE = 0x01, 0x02, 0x03, 0x55, 0x82, 0x83
HEADER = b"\xff\xff\xfd\x00"


def compute_crc(data):
    crc = 0
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x8005) & 0xFFFF if crc & 0x8000 else crc << 1
    return crc


def build_status(identifier, parameters):
    packet = HEADER + bytes([identifier]) + struct.pack("<HBB", len(parameters) + 4, STATUS, 0) + parameters
    return packet + struct.pack("<H", compute_crc(packet))


class Motor:
    def __init__(self, identifier, position):
        self.identifier = identifier
        self.position = float(position)
        self.registers = bytearray(1024)
        self.set(MAXIMUM_POSITION, LARGEST_POSITION, 4)
        self.set(PRESENT_POSITION, position, 4)
        self.set(INPUT_VOLTAGE, 120, 2)
        self.set(TEMPERATURE, 30, 1)
        self.errors = []

    def set(self, address, value, size):
        self.registers[address:address + size] = value.to_bytes(size, "little")

    def resolve(self, address):
        if INDIRECT_DATA <= address < INDIRECT_DATA + INDIRECT_COUNT:
            pointer = INDIRECT_ADDRESS + 2 * (address - INDIRECT_DATA)
            return int.from_bytes(self.registers[pointer:pointer + 2], "little")
        return address

    def read(self, address, size):
        return bytes(self.registers[self.resolve(address + index)] for index in range(size))

    def write(self, address, data):
        torque_was_on = self.registers[TORQUE_ENABLE]
        for index, byte in enumerate(data):
            self.registers[self.resolve(address + index)] = byte
        if self.registers[TORQUE_ENABLE] and not 0 <= self.goal <= LARGEST_POSITION:
            self.errors.append(f"got the goal {self.goal}, out of its range")
        if self.registers[TORQUE_ENABLE] and not torque_was_on and abs(self.goal - self.position) > LARGEST_JUMP:
            self.errors.append(f"got its torque at {self.position:.0f} with the goal {self.goal}")

    @property
    def goal(self):
        return struct.unpack("<i", self.registers[GOAL_POSITION:GOAL_POSITION + 4])[0]

    def turn(self, seconds):
        if self.registers[TORQUE_ENABLE]:
            step = SPEED * seconds
            self.position += max(-step, min(step, self.goal - self.position))
            self.set(PRESENT_POSITION, max(0, int(self.position)), 4)


def answer(motors, identifier, instruction, parameters):
    """Run one instruction, and return the packets of the motors that answer it."""
    if instruction == SYNC_READ:
        address, size = struct.unpack("<HH", parameters[:4])
        return b"".join(build_status(each, motors[each].read(address, size)) for each in parameters[4:] if each in motors)
    if instruction == SYNC_WRITE:
        address, size = struct.unpack("<HH", parameters[:4])
        for start in range(4, len(parameters), size + 1):
            if parameters[start] in motors:
                motors[parameters[start]].write(address, parameters[start + 1:start + 1 + size])
        return b""
    if identifier not in motors:
        return b""
    if instruction == PING:
        return build_status(identifier, struct.pack("<HB", 1020, 45))
    if instruction == READ:
        return build_status(identifier, motors[identifier].read(*struct.unpack("<HH", parameters)))
    if instruction == WRITE:
        motors[identifier].write(struct.unpack("<H", parameters[:2])[0], parameters[2:])
        return build_status(identifier, b"")
    return b""


def main():
    link = sys.argv[1]
    motors = {identifier: Motor(identifier, position) for identifier, position in START_POSITIONS.items()}
    controller, port = pty.openpty()
    tty.setraw(controller)
    tty.setraw(port)
    if os.path.islink(link):
        os.unlink(link)
    os.symlink(os.ttyname(port), link)
    stopped = []
    signal.signal(signal.SIGTERM, lambda *_: stopped.append(True))
    torque_seen = set()
    received = bytearray()
    last = time.monotonic()
    while not stopped:
        ready = select.select([controller], [], [], 0.005)[0]
        now = time.monotonic()
        for motor in motors.values():
            motor.turn(now - last)
        last = now
        if not ready:
            continue
        received += os.read(controller, 4096)
        while True:
            start = received.find(HEADER)
            if start < 0 or len(received) < start + 7:
                break
            end = start + 7 + struct.unpack("<H", received[start + 5:start + 7])[0]
            if len(received) < end:
                break
            packet = bytes(received[start:end])
            del received[:end]
            os.write(controller, answer(motors, packet[4], packet[7], packet[8:-2]))
        torque_seen.update(motor.identifier for motor in motors.values() if motor.registers[TORQUE_ENABLE])
    os.unlink(link)
    errors = [f"The motor {motor.identifier} {error}." for motor in motors.values() for error in motor.errors[:3]]
    if torque_seen != set(motors):
        errors.append(f"The driver turned the torque of {len(torque_seen)} of {len(motors)} motors on.")
    print("\n".join(f"Error: {error}" for error in errors) or f"The driver turned the torque of the {len(motors)} simulated motors on with no jump.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
