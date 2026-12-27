# ROS 2 winter project: turtle goals

English | [繁體中文](README.zh-TW.md)

Write a node that drives turtlesim's turtle to 3 goals in order. You will use what the course taught: topics, services, parameters, launch files, TF and bags.

## Getting started

1. Fork this repo on GitHub, then download your own copy:

    ```bash
    git clone https://github.com/<your-account>/ros2-winter-project.git
    cd ros2-winter-project/docker
    docker compose up -d --build
    docker compose exec ros2 bash
    ```

2. You are now in `~/project_ws` inside the container. Build, then start the programs we provide:

    ```bash
    colcon build
    source install/setup.bash
    ros2 launch turtle_goals bringup.launch.py
    ```

    The turtle's window should open, and the terminal prints the 3 goals.

3. Create your own package in `~/project_ws/src` (C++ or Python). All your code goes there.

## What we provide (do not edit)

| Name | What it is |
|---|---|
| `turtlesim_node` | The turtle. Subscribes to `/turtle1/cmd_vel`, publishes `/turtle1/pose` |
| `goal_server` | Offers the service `/turtle_goals`, which returns the goals. Its type is `turtle_goals_interfaces/srv/GetGoals` |
| `goal_checker` | Watches whether the turtle reaches each goal, and prints `PASS` or `FAIL` with the error |
| `bringup.launch.py` | Starts all three |

- Each goal has `x` and `y` (meters) and `theta` (radians, the direction the turtle must face when it arrives).
- The goals are different every time. To get the same ones again, add a `seed`: `ros2 launch turtle_goals bringup.launch.py seed:=7`

## What to do

### 1. Drive to one point

- Read where the turtle is from `/turtle1/pose`, and publish to `/turtle1/cmd_vel` to drive it to a point. Write the point directly in your code for now.
- Use proportional control: the farther the goal, the faster the turtle; the closer, the slower.
- Speed up gently at the start instead of jumping to the maximum speed.
- The maximum speed and the tolerances are parameters, stored in a yaml file.

### 2. Visit 3 goals in order

- Ask `/turtle_goals` for the goals, and visit them in order.
- At each goal, turn to `theta`, then **stand still for at least 1 second** before going to the next one. `goal_checker` only checks a turtle that has stopped.
- Tolerance: within 0.1 m for `x` and for `y`, and within 0.15 rad for the angle.
- Write one launch file that starts every node (include `bringup.launch.py` in it).

**Hint: split the motion into states.** Keep what the turtle is doing now in a variable. Each time the timer runs, do only what that state needs:

```mermaid
flowchart LR
    A[Turn to the goal] -->|facing it| B[Drive]
    B -->|arrived| C[Turn to theta]
    C -->|angle is right| D[Stop for 1 s]
    D -->|more goals| A
    D -->|no more goals| E[Done]
```

- Don't move until you have the goals.
- Keep correcting the direction while driving, or the turtle drifts off course.
- The difference of two angles can be larger than π, and then the turtle turns the long way round. Use `atan2(sin(diff), cos(diff))` to bring it back between -π and π.

When the turtle has visited every goal, the output looks like this:

```text
[goal_checker]: goal 1: PASS  dx=-0.034 m  dy=+0.036 m  dtheta=+0.044 rad
[goal_checker]: goal 2: PASS  dx=+0.048 m  dy=+0.010 m  dtheta=+0.049 rad
[goal_checker]: goal 3: PASS  dx=-0.047 m  dy=+0.010 m  dtheta=-0.046 rad
[goal_checker]: done: 3/3 goals passed in 20.5 s
```

### 3. See where the turtle has been

- Use `/turtle1/pose` to broadcast the TF `world` → `turtle1`.
- Publish the positions it has passed as a `nav_msgs/msg/Path`, and show both the TF and the path in rviz (set Fixed Frame to `world`).
- Record a bag of the turtle visiting the 3 goals, with at least `/turtle1/pose` and `/turtle1/cmd_vel`.

## Checklist

- [ ] One `ros2 launch` command starts everything
- [ ] Different `seed` values all give `3/3 goals passed`
- [ ] The maximum speed can be changed in the yaml file, without editing code
- [ ] rviz shows the TF and the path
- [ ] You recorded a bag, and can say which topics are in it
- [ ] `turtle_goals` and `turtle_goals_interfaces` are unchanged
