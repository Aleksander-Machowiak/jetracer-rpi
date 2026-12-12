import math, time
import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener
def get(buf, a, b):
    t = buf.lookup_transform(a, b, rclpy.time.Time())
    q = t.transform.rotation
    return t.transform.translation.x, t.transform.translation.y, math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)))
rclpy.init(); n = Node('teraz'); buf = Buffer(); TransformListener(buf, n)
end = time.time() + 3
while time.time() < end:
    rclpy.spin_once(n, timeout_sec=0.1)
o = get(buf, 'odom_frame', 'base_link'); m = get(buf, 'map', 'base_link'); c = get(buf, 'odom_frame', 'camera_pose_frame')
print('odom->base_link %.3f %.3f %.1f' % o); print('odom->camera %.3f %.3f %.1f' % c); print('map->base_link %.3f %.3f %.1f' % m)
