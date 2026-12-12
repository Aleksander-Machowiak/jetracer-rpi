source /opt/ros/jazzy/setup.bash
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
timeout 8 ros2 topic list 2>/dev/null | grep -i -E "fish|camera|t265|odom|image"
python3 -c "import cv2;print('cv2',cv2.__version__)" 2>&1 | tail -1
python3 -c "import pyrealsense2 as rs;print('rs',rs.__version__)" 2>&1 | tail -1
nproc; uptime; free -m | head -2
ps aux --sort=-%cpu | head -8 | awk '{print $3,$4,$11,$12,$13}'
grep -rn -i "fisheye\|enable_" ~/jetracer_ws/src/*/launch/*.py ~/*.yaml 2>/dev/null | head; ls ~/
