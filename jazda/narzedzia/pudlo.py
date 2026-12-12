import math, time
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
    tr = t.transform.translation
    return np.stack([c * p[:, 0] - s * p[:, 1] + tr.x, s * p[:, 0] + c * p[:, 1] + tr.y], 1), (tr.x, tr.y)

rclpy.init()
n = Node('pudlo')
buf = Buffer(); TransformListener(buf, n)
acc = {'c': [], 'l': []}
n.create_subscription(LaserScan, '/camera_scan', lambda m: acc['c'].append(m), qos_profile_sensor_data)
n.create_subscription(LaserScan, '/scan', lambda m: acc['l'].append(m), qos_profile_sensor_data)
end = time.time() + 6
while time.time() < end:
    rclpy.spin_once(n, timeout_sec=0.1)
_, cam0 = tfm(buf, 't265_skan', np.zeros((1, 2)))
_, las0 = tfm(buf, 'laser', np.zeros((1, 2)))
print('w base_link: kamera(soczewka) x %.3f y %.3f, lidar x %.3f y %.3f' % (cam0 + las0))
for k, name in (('c', 'kamera'), ('l', 'lidar')):
    near = []
    ys = []
    for m in acc[k][-40:]:
        p, _ = tfm(buf, m.header.frame_id, pts(m))
        sel = p[(np.abs(p[:, 1]) < 0.15) & (p[:, 0] > cam0[0] + 0.05) & (p[:, 0] < cam0[0] + 0.9)]
        if len(sel):
            near.append(sel[:, 0].min()); ys.append((sel[:, 1].min(), sel[:, 1].max()))
    if near:
        print('%s: %d/%d skanow, najblizszy x w base_link %.3f (std %.3f) -> %.3f od soczewki, szerokosc y %.2f..%.2f'
              % (name, len(near), len(acc[k][-40:]), np.median(near), np.std(near), np.median(near) - cam0[0],
                 np.median([a for a, b in ys]), np.median([b for a, b in ys])))
    else:
        print('%s: brak punktow przed autem' % name)
