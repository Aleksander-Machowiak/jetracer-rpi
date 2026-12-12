import math, sys, time
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener

def pts(m):
    r = np.array(m.ranges, dtype=float)
    a = m.angle_min + np.arange(len(r)) * m.angle_increment
    ok = np.isfinite(r) & (r >= m.range_min) & (r <= m.range_max)
    return np.stack([r[ok] * np.cos(a[ok]), r[ok] * np.sin(a[ok])], 1)

def tfm(buf, frame, p):
    t = buf.lookup_transform('base_link', frame, rclpy.time.Time())
    q = t.transform.rotation
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    c, s = math.cos(yaw), math.sin(yaw)
    return np.stack([c * p[:, 0] - s * p[:, 1] + t.transform.translation.x,
                     s * p[:, 0] + c * p[:, 1] + t.transform.translation.y], 1)

rclpy.init()
n = Node('porownaj')
buf = Buffer(); TransformListener(buf, n)
st = {}
n.create_subscription(LaserScan, '/camera_scan', lambda m: st.__setitem__('c', m), qos_profile_sensor_data)
n.create_subscription(LaserScan, '/scan', lambda m: st.__setitem__('l', m), qos_profile_sensor_data)
end = time.time() + 4
while time.time() < end:
    rclpy.spin_once(n, timeout_sec=0.1)
t = buf.lookup_transform('map', 'base_link', rclpy.time.Time())
print('map->base_link x %.3f y %.3f' % (t.transform.translation.x, t.transform.translation.y))
c = tfm(buf, st['c'].header.frame_id, pts(st['c']))
l = tfm(buf, st['l'].header.frame_id, pts(st['l']))
print('kamera: %d punktow' % len(c))
lf = l[(l[:, 0] > 0) & (np.abs(np.arctan2(l[:, 1], l[:, 0] - 0.2)) < 0.8) & (np.hypot(l[:, 0] - 0.2, l[:, 1]) < 1.3)]
print('lidar przed autem (<1.1 m od kamery): %d' % len(lf))
for p in c[:: max(1, len(c) // 12)]:
    d = np.hypot(*(l - p).T).min() if len(l) else float('nan')
    print('  kam x %.2f y %.2f  -> najblizszy lidar %.2f m' % (p[0], p[1], d))
for p in lf[:: max(1, len(lf) // 8)]:
    print('  lid x %.2f y %.2f' % (p[0], p[1]))
