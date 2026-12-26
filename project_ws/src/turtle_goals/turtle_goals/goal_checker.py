# Watches turtle1 and reports each goal: when the turtle stops near the next goal, it prints
# how far off the turtle is and whether that is inside the tolerance.
#   tolerance_xy:    meters, for x and for y      tolerance_theta: radians
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from turtlesim.msg import Pose
from turtle_goals_interfaces.srv import GetGoals

NEAR = 0.5         # only check stops closer than this to the goal (meters)
STOPPED_FOR = 0.5  # the turtle must stay still this long (seconds)


class GoalChecker(Node):
    def __init__(self):
        super().__init__('goal_checker')
        self.tol_xy = self.declare_parameter('tolerance_xy', 0.1).value
        self.tol_theta = self.declare_parameter('tolerance_theta', 0.15).value
        self.goals = None
        self.index = 0
        self.passed = 0
        self.still_since = None
        self.start_time = None
        self.client_ = self.create_client(GetGoals, 'turtle_goals')
        self.timer_ = self.create_timer(0.5, self.ask_for_goals)
        self.subscription_ = self.create_subscription(Pose, 'turtle1/pose', self.pose_callback, 10)

    def ask_for_goals(self):
        if self.goals is not None or not self.client_.service_is_ready():
            return
        self.timer_.cancel()
        self.client_.call_async(GetGoals.Request()).add_done_callback(self.got_goals)

    def got_goals(self, future):
        self.goals = future.result().goals
        self.get_logger().info(f'checking {len(self.goals)} goals')

    def pose_callback(self, pose):
        if self.goals is None or self.index >= len(self.goals):
            return
        now = self.get_clock().now().nanoseconds / 1e9
        moving = abs(pose.linear_velocity) > 1e-3 or abs(pose.angular_velocity) > 1e-3
        if moving:
            if self.start_time is None:
                self.start_time = now
            self.still_since = None
            return
        if self.start_time is None:
            return
        if self.still_since is None:
            self.still_since = now
        goal = self.goals[self.index]
        if now - self.still_since < STOPPED_FOR or math.hypot(pose.x - goal.x, pose.y - goal.y) > NEAR:
            return
        dx, dy = pose.x - goal.x, pose.y - goal.y
        dtheta = math.atan2(math.sin(pose.theta - goal.theta), math.cos(pose.theta - goal.theta))
        ok = abs(dx) <= self.tol_xy and abs(dy) <= self.tol_xy and abs(dtheta) <= self.tol_theta
        self.passed += ok
        self.index += 1
        self.get_logger().info(
            f'goal {self.index}: {"PASS" if ok else "FAIL"}  '
            f'dx={dx:+.3f} m  dy={dy:+.3f} m  dtheta={dtheta:+.3f} rad')
        if self.index == len(self.goals):
            self.get_logger().info(
                f'done: {self.passed}/{len(self.goals)} goals passed in {now - self.start_time:.1f} s')


def main():
    rclpy.init()
    node = GoalChecker()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
