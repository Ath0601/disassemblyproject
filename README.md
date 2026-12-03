# Vision-Guided Robotic Disassembly

A ROS 2 workspace for developing a vision-guided robotic bolt detection and disassembly system. The repository brings together a bolt-image dataset, a UR5e MoveIt 2 configuration, and a simulation package containing robot description, meshes, configuration, launch files, and a Gazebo world.

> **Project scope:** The repository currently contains the components and resources listed below. The README does not assume that the complete perception-to-manipulation pipeline has been validated on physical hardware.

## Repository contents

```text
disassemblyproject/
├── src/
│   ├── bolt.v3i.yolov5pytorch/
│   │   ├── train/
│   │   ├── valid/
│   │   ├── test/
│   │   └── data.yaml
│   ├── electric-motor-ac-induction-1.snapshot.1/
│   │   └── ... CAD assembly parts
│   ├── moveit/
│   │   ├── config/
│   │   ├── launch/
│   │   ├── CMakeLists.txt
│   │   └── package.xml
│   └── simpkg/
│       ├── config/
│       ├── launch/
│       ├── meshes/
│       ├── urdf/
│       ├── world/
│       ├── simpkg/
│       ├── package.xml
│       └── setup.py
└── README.md
```

### Main components

| Component | Description |
|---|---|
| Bolt detection dataset | YOLO-format image dataset split into training, validation, and test sets, with a `data.yaml` configuration file. |
| `moveit` | MoveIt 2 configuration package for the UR5e, including planning configuration and launch files. |
| `simpkg` | ROS 2 Python package containing simulation resources, robot description files, meshes, worlds, configuration, launch files, and Python entry points. |
| Electric motor CAD assembly | CAD assembly snapshot and component parts intended as a model/resource for the disassembly application. |

The `simpkg` package declares these console-script entry points:

- `boltdetect`
- `home`
- `bolt`

Their implementation is in the `simpkg` Python module.

## Technology stack

- ROS 2 (workspace developed for ROS 2 Humble)
- MoveIt 2
- UR5e robot configuration
- Python / `ament_python`
- CMake / `ament_cmake`
- YOLO-format object-detection dataset
- URDF/Xacro and 3D mesh assets
- Gazebo simulation resources

## Requirements

The following is the intended development environment; check package compatibility with your installed ROS 2 distribution before building.

- Ubuntu 22.04
- ROS 2 Humble
- `colcon`
- `rosdep`
- MoveIt 2 for ROS 2 Humble
- Git

For ROS 2 installation instructions, see the [ROS 2 Humble documentation](https://docs.ros.org/en/humble/Installation.html). For MoveIt 2 installation and setup, see the [MoveIt 2 documentation](https://moveit.picknik.ai/humble/index.html).

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ath0601/disassemblyproject.git
cd disassemblyproject
```

### 2. Source ROS 2

```bash
source /opt/ros/humble/setup.bash
```

If ROS 2 Humble is installed in a different location or you use another distribution, adjust the path and verify package compatibility.

### 3. Install dependencies

From the workspace root:

```bash
sudo apt update
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

If `rosdep` reports unresolved dependencies, install the relevant ROS 2 / MoveIt 2 packages using the instructions for your ROS 2 distribution.

### 4. Build the workspace

```bash
colcon build --symlink-install
```

### 5. Source the workspace overlay

```bash
source install/setup.bash
```

For convenience, you can add the ROS 2 and workspace setup commands to your shell startup file after confirming the paths are correct.

## Running the ROS 2 packages

List the launch files available in the repository:

```bash
find src/moveit/launch src/simpkg/launch -maxdepth 1 -type f
```

Inspect the available launch files and their arguments, then launch the relevant configuration. For example, the general ROS 2 launch syntax is:

```bash
ros2 launch <package_name> <launch_file>
```

The MoveIt configuration package is named `moveit`; the simulation package is named `simpkg`.

The `simpkg` package also exposes the following ROS 2 executables after a successful build:

```bash
ros2 run simpkg boltdetect
ros2 run simpkg home
ros2 run simpkg bolt
```

These commands identify the registered entry points. Their runtime requirements (such as camera input, model files, simulation state, or other ROS nodes) depend on the implementation and configuration in the package.

## Bolt detection dataset

The dataset is stored at:

```text
src/bolt.v3i.yolov5pytorch/
```

It contains separate `train`, `valid`, and `test` directories, each with image and label data, plus the dataset configuration:

```text
src/bolt.v3i.yolov5pytorch/data.yaml
```

Review `data.yaml` before training to confirm that its paths and class names match the dataset layout. The dataset is provided as data; training instructions and trained model weights should be added once the exact training environment, command, and resulting checkpoint are established.

## Simulation and robot description assets

The `simpkg` package includes:

- `urdf/` — robot description resources
- `meshes/` — visual and/or collision geometry
- `world/` — simulation world resources
- `config/` — package configuration
- `launch/` — ROS 2 launch files

The `moveit` package contains the UR5e MoveIt 2 configuration, including its configuration and launch directories.

## Notes

- Generated workspace directories such as `build/`, `install/`, and `log/` are not source files and should not be committed.
- Do not commit access tokens, credentials, local machine configuration, or other secrets.
- Large datasets and CAD assets should be checked for redistribution and licensing requirements before publishing or reusing them.
- Confirm the licence terms for third-party datasets, CAD models, and assets independently of the licence declared by an individual ROS 2 package.

## Current development

This repository is intended as a development workspace for combining bolt detection, robot motion planning, and simulation resources in a robotic disassembly application. Update this section as individual components are tested and integrated; distinguish simulation results from physical robot validation.

## Author

**Atharva Kulkarni**

## Acknowledgements

- [ROS 2](https://www.ros.org/)
- [MoveIt 2](https://moveit.picknik.ai/)
- [Ultralytics YOLO](https://github.com/ultralytics/yolov5) (dataset format / detection workflow reference)
