#!/usr/bin/env bash

# ==========================================
# ROS 2 Humble
# ==========================================

source /opt/ros/humble/setup.bash

# ==========================================
# Required workspace overlays
# Source only workspaces required by this project
# ==========================================

# Source the current workspace
if [ -f "$HOME/ctrlart/install/setup.bash" ]; then
    source "$HOME/ctrlart/install/setup.bash"
fi

# ==========================================
# Helper: Add unique paths
# ==========================================

add_unique_path() {
    case ":$1:" in
        *":$2:"*) echo "$1" ;;
        *) echo "$2:$1" ;;
    esac
}

# ==========================================
# Gazebo Fortress system plugins
# ==========================================

export GZ_SIM_SYSTEM_PLUGIN_PATH=$(
    add_unique_path "$GZ_SIM_SYSTEM_PLUGIN_PATH" \
    "$HOME/trial_ws/install/gz_ros2_control/lib"
)

export GZ_SIM_SYSTEM_PLUGIN_PATH=$(
    add_unique_path "$GZ_SIM_SYSTEM_PLUGIN_PATH" \
    "/usr/lib/x86_64-linux-gnu/ignition/sensors6"
)

export IGN_PLUGIN_PATH="$GZ_SIM_SYSTEM_PLUGIN_PATH"

export LD_LIBRARY_PATH=$(
    add_unique_path "$LD_LIBRARY_PATH" \
    "$GZ_SIM_SYSTEM_PLUGIN_PATH"
)

# ==========================================
# Gazebo resource paths
# ==========================================

export GZ_SIM_RESOURCE_PATH=$(
    add_unique_path "$GZ_SIM_RESOURCE_PATH" \
    "$HOME/ctrlart/src/simpkg"
)

export GZ_SIM_RESOURCE_PATH=$(
    add_unique_path "$GZ_SIM_RESOURCE_PATH" \
    "$HOME/ctrlart/install/simpkg/share"
)

# ==========================================
# Gazebo mesh paths
# ==========================================

export GZ_FILE_PATH=$(
    add_unique_path "$GZ_FILE_PATH" \
    "$HOME/ctrlart/src/simpkg/meshes"
)

echo "simpkg environment loaded."