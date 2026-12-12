import json, math, os, sys, time
sys.path.insert(0, '/home/rb_jetracer')
sys.argv = ['x']
import owal_jazda as J
import przeszkody as P
import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener
o = json.load(open(os.path.expanduser('~/kalib/owal.json')))
pts = J.stadium(o['CX'], o['CY'], math.radians(o['ANGLE_DEG']), o['R'], o['L'])
n = len(pts)
m = P.read_map(os.path.expanduser('~/mapy/pokoj_2026-12-11.yaml'))
rclpy.init(); node = rclpy.create_node('wykryj'); buf = Buffer(); TransformListener(buf, node)
st = {}
node.create_subscription(LaserScan, '/scan', lambda x: st.__setitem__('l', x), qos_profile_sensor_data)
node.create_subscription(LaserScan, '/camera_scan', lambda x: st.__setitem__('k', x), qos_profile_sensor_data)
def tf(a, b):
    t = buf.lookup_transform(a, b, rclpy.time.Time()); q = t.transform.rotation
    return t.transform.translation.x, t.transform.translation.y, math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
e = time.time() + 3
while time.time() < e or len(st) < 2:
    rclpy.spin_once(node, timeout_sec=0.05)
wyn = {'l': 0, 'k': 0, 'f': 0}; ost = {}
for it in range(30):
    e = time.time() + 0.3
    while time.time() < e:
        rclpy.spin_once(node, timeout_sec=0.05)
    p = tf('map', 'base_link'); lz = tf('base_link', 'laser'); lk = tf('base_link', 't265_skan')
    idx = min(range(n), key=lambda i: (pts[i][0] - p[0]) ** 2 + (pts[i][1] - p[1]) ** 2)
    d = 1 if abs(J.wrap(p[2] - pts[idx][2])) < math.pi / 2 else -1
    c, s = math.cos(p[2]), math.sin(p[2])
    def sp(msg, z, rmax):
        return P.scan_points(msg.ranges, msg.angle_min, msg.angle_increment, msg.range_min,
                             p[0] + c * z[0] - s * z[1], p[1] + s * z[0] + c * z[1], p[2] + z[2], rmax)
    pl = sp(st['l'], lz, 2.2); pc = sp(st['k'], lk, st['k'].range_max + 0.01)
    for key, P_ in (('l', pl), ('k', pc), ('f', pl + pc)):
        r = P.detect(P_, pts, idx, d, 100, 0.20, m)
        if r: wyn[key] += 1; ost[key] = r
        if r and key == 'k': print('  k', it, round(r[0]*0.02,2), round(r[1]*0.02,2), round(r[2],2), round(r[3],2))
print('poza %.2f %.2f, kierunek %+d' % (p[0], p[1], d))
for key, name in (('l', 'LiDAR'), ('k', 'kamera'), ('f', 'fuzja')):
    r = ost.get(key)
    print('%-7s wykrycia %2d/30  %s' % (name, wyn[key], ('%.2f..%.2f m przed, bok %+.2f..%+.2f' % (r[0] * 0.02, r[1] * 0.02, r[2], r[3])) if r else ''))
