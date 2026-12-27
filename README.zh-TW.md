# ROS 2 寒假專題：烏龜跑點

[English](README.md) | 繁體中文

寫一個 node，讓 turtlesim 的烏龜依序走到 3 個目標點。會用到課程裡的 topic、service、parameter、launch、TF 和 bag。

## 開始

1. 在 GitHub 上 fork 這個 repo，再下載你自己的那一份：

    ```bash
    git clone https://github.com/<你的帳號>/ros2-winter-project.git
    cd ros2-winter-project/docker
    docker compose up -d --build
    docker compose exec ros2 bash
    ```

2. 進到 container 之後，會在 `~/project_ws`。編譯，然後開啟我們給的程式：

    ```bash
    colcon build
    source install/setup.bash
    ros2 launch turtle_goals bringup.launch.py
    ```

    應該會看到烏龜的視窗，terminal 也會印出 3 個目標點。

3. 在 `~/project_ws/src` 建立你自己的 package（C++ 或 Python 都可以），程式都寫在裡面。

## 我們給的東西（不要修改）

| 名稱 | 是什麼 |
|---|---|
| `turtlesim_node` | 烏龜。訂閱 `/turtle1/cmd_vel`，發布 `/turtle1/pose` |
| `goal_server` | 提供 service `/turtle_goals`，回傳目標點。型別是 `turtle_goals_interfaces/srv/GetGoals` |
| `goal_checker` | 看烏龜有沒有走到目標點，印出 `PASS` 或 `FAIL` 和誤差 |
| `bringup.launch.py` | 一次開啟上面三個 |

- 每個目標點有 `x`、`y`（公尺）和 `theta`（弧度，烏龜到點後要面向的角度）。
- 目標點每次開啟都不一樣。想要每次都一樣，加上 `seed`：`ros2 launch turtle_goals bringup.launch.py seed:=7`

## 要做的事

### 1. 走到一個點

- 從 `/turtle1/pose` 知道烏龜在哪裡，發 `/turtle1/cmd_vel` 讓牠走到一個點。先把點寫死在程式裡就好。
- 用比例控制：離目標越遠走越快，越近走越慢。
- 開始時慢慢加速，不要一下子衝到最大速度。
- 最大速度、誤差範圍是 parameter，放在 yaml 檔。

### 2. 依序走 3 個點

- 向 `/turtle_goals` 要目標點，照順序走完。
- 到點後轉到 `theta`，然後**停住至少 1 秒**，再去下一個點。`goal_checker` 要等烏龜停下來才會檢查。
- 誤差：`x`、`y` 各在 0.1 公尺內，角度在 0.15 弧度內。
- 寫一個 launch 檔，一次開啟全部的 node（用 include 把 `bringup.launch.py` 加進來）。

**提示：把動作拆成幾個狀態（state）。** 用一個變數記住烏龜現在在做什麼，timer 每次執行時，只做那個狀態該做的事：

```mermaid
flowchart LR
    A[轉向目標點] -->|對準了| B[往前走]
    B -->|到點了| C[轉到 theta]
    C -->|角度對了| D[停 1 秒]
    D -->|還有目標點| A
    D -->|走完了| E[結束]
```

- 拿到目標點之前，烏龜先不要動。
- 往前走的時候也要繼續修正方向，不然會越走越偏。
- 兩個角度相減，結果可能超過 π，烏龜就會繞遠路轉一大圈。用 `atan2(sin(差), cos(差))` 把它轉回 -π 到 π 之間。

走完會看到像這樣的輸出：

```text
[goal_checker]: goal 1: PASS  dx=-0.034 m  dy=+0.036 m  dtheta=+0.044 rad
[goal_checker]: goal 2: PASS  dx=+0.048 m  dy=+0.010 m  dtheta=+0.049 rad
[goal_checker]: goal 3: PASS  dx=-0.047 m  dy=+0.010 m  dtheta=-0.046 rad
[goal_checker]: done: 3/3 goals passed in 20.5 s
```

### 3. 看見烏龜走過的路

- 用 `/turtle1/pose` 發 `world` → `turtle1` 的 TF。
- 把走過的位置發成 `nav_msgs/msg/Path`，在 rviz 裡同時看到 TF 和路徑（Fixed Frame 設成 `world`）。
- 錄一個 bag，把走完 3 個點的過程錄下來，至少要有 `/turtle1/pose` 和 `/turtle1/cmd_vel`。

## 完成的檢查表

- [ ] 用一個 `ros2 launch` 指令就能開啟全部
- [ ] 換不同的 `seed`，都是 `3/3 goals passed`
- [ ] 改 yaml 就能改最大速度，不用改程式
- [ ] rviz 看得到 TF 和路徑
- [ ] 錄了一個 bag，說得出裡面有哪些 topic
- [ ] 沒有修改 `turtle_goals` 和 `turtle_goals_interfaces`
