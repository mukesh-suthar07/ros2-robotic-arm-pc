#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, String
from geometry_msgs.msg import Point
import json
import socket

class ArmControlNode(Node):

    def __init__(self):
        super().__init__('arm_control_node')
        self.get_logger().info('Arm Control PC Node Started!')

        #for manual joint angle sliders
        self.create_subscription(
            Float32MultiArray,
            '/arm_joint_targets',
            self.joint_targets_callback,
            10
        )

        #for action buttons (Home, Zero, E-Stop)
        self.create_subscription(
            String,
            '/arm_commands',
            self.commands_callback,
            10
        )

        #for target positions
        self.create_subscription(
            Point,
            '/arm_ik_target',
            self.ik_target_callback,
            10
        )

        self.bbb_ip = "192.168.1.100" 
        self.bbb_port = 5005
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def joint_targets_callback(self, msg):
        angles = list(msg.data)
        self.get_logger().info(f'Received Joint Targets: J1={angles[0]}°, J2={angles[1]}°, J3={angles[2]}°, J4={angles[3]}°')
        payload = {
            "type": "JOINTS",
            "data": angles
        }
        self.send_to_beaglebone(payload)

    def commands_callback(self, msg):
        cmd = msg.data
        self.get_logger().info(f'Received System Command: {cmd.upper()}')
        
        payload = {
            "type": "COMMAND",
            "cmd": cmd
        }
        self.send_to_beaglebone(payload)

    def ik_target_callback(self, msg):
        x = msg.x
        y = msg.y
        z = msg.z
        self.get_logger().info(f'Received IK Target Position: X={x}, Y={y}, Z={z}')
        payload = {
            "type": "IK_GOAL",
            "target": [x, y, z]
        }
        self.send_to_beaglebone(payload)

    def send_to_beaglebone(self, payload):
        try:
            json_data = json.dumps(payload)
            print(f"[OUTGOING TO BBB]: {json_data}")
        except Exception as e:
            self.get_logger().error(f"Failed to send network packet: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = ArmControlNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()