export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
source /opt/ros/jazzy/setup.bash
sleep 25
timeout 30 python3 ~/t265_most.py --ros-args -r /camera/pose/sample:=/test/pose -r /camera_scan:=/test/scan -p scan_frame:=test_skan > /tmp/most_test.log 2>&1 &
sleep 4
timeout 8 ros2 topic echo --once /test/scan > /tmp/sc.txt 2>&1
grep -E "frame_id|angle_min|angle_max|range_m" /tmp/sc.txt
grep -o "0.42[0-9]*" /tmp/sc.txt | head -1
timeout 6 ros2 topic hz /test/pose 2>/dev/null | head -2
timeout 6 ros2 topic hz /test/scan 2>/dev/null | head -2
timeout 4 ros2 run tf2_ros tf2_echo camera_pose_frame test_skan 2>/dev/null | grep -m1 Translation
tail -2 /tmp/most_test.log
