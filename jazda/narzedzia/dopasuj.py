import math, sys, time, os
sys.path.insert(0, '/home/rb_jetracer')
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener
import przeszkody as P
m = P.read_map(os.path.expanduser('~/mapy/pokoj_2026-12-11.yaml'))
rclpy.init(); n = Node('dopasuj'); buf = Buffer(); TransformListener(buf, n)
st = {}
n.create_subscription(LaserScan, '/scan', lambda s: st.__setitem__('s', s), qos_profile_sensor_data)
end = time.time() + 3
while time.time() < end:
    rclpy.spin_once(n, timeout_sec=0.1)
s = st['s']
r = np.array(s.ranges); a = s.angle_min + np.arange(len(r)) * s.angle_increment
ok = np.isfinite(r) & (r > 0.15) & (r < 6)
lx, ly = r[ok] * np.cos(a[ok]), r[ok] * np.sin(a[ok])
t = buf.lookup_transform('map', 'laser', rclpy.time.Time())
q = t.transform.rotation
yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
x0, y0 = t.transform.translation.x, t.transform.translation.y
def score(dx, dyaw):
    yy = yaw + math.radians(dyaw)
    X = x0 + dx * math.cos(yaw) + np.cos(yy) * lx - np.sin(yy) * ly
    Y = y0 + dx * math.sin(yaw) + np.sin(yy) * lx + np.cos(yy) * ly
    return np.mean([P.occupied(m, X[i], Y[i], 1) for i in range(len(X))])
print('punktow %d' % len(lx))
for dyaw in (-5, 0, 5):
    print('dyaw %+d: ' % dyaw + '  '.join('%+.2f:%.2f' % (dx, score(dx, dyaw)) for dx in (-0.4, -0.3, -0.2, -0.1, 0, 0.1)))
