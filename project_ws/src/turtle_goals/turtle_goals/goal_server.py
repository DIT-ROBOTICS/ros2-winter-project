# Offers the service /turtle_goals (turtle_goals_interfaces/srv/GetGoals).
# It picks the goals once at startup and returns the same goals on every call.
#   seed:  pick the same goals every time (-1 = new random goals each start)
#   count: how many goals
import math
import random

import rclpy
from geometry_msgs.msg import Pose2D
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from turtle_goals_interfaces.srv import GetGoals


class GoalServer(Node):
    def __init__(self):
        super().__init__('goal_server')
        seed = self.declare_parameter('seed', -1).value
        count = self.declare_parameter('count', 3).value
        rng = random.Random(None if seed < 0 else seed)
        self.goals = []
        for _ in range(count):
            goal = Pose2D()
            # Whole meters inside turtlesim's window (0 to 11), away from the walls.
            goal.x = float(rng.randint(2, 9))
            goal.y = float(rng.randint(2, 9))
            # A multiple of 45 degrees, between -pi and pi.
            angle = rng.randint(0, 7) * math.pi / 4
            goal.theta = math.atan2(math.sin(angle), math.cos(angle))
            self.goals.append(goal)
        self.service_ = self.create_service(GetGoals, 'turtle_goals', self.callback)
        for i, g in enumerate(self.goals, 1):
            self.get_logger().info(f'goal {i}: x={g.x:.1f} y={g.y:.1f} theta={g.theta:.2f}')

    def callback(self, request, response):
        response.goals = self.goals
        return response


def main():
    rclpy.init()
    node = GoalServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
