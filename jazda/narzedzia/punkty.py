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
p = tf('map', 'base_link'); lz = tf('base_link', 'laser'); lk = tf('base_link', 't265_skan')
idx = min(range(n), key=lambda i: (pts[i][0] - p[0]) ** 2 + (pts[i][1] - p[1]) ** 2)
c, s_ = math.cos(p[2]), math.sin(p[2])
def sp(msg, z, rmax):
    return P.scan_points(msg.ranges, msg.angle_min, msg.angle_increment, msg.range_min,
                         p[0] + c * z[0] - s_ * z[1], p[1] + s_ * z[0] + c * z[1], p[2] + z[2], rmax)
print('auto %.2f %.2f %.0f st, najblizszy punkt owalu %d (%.2f %.2f)' % (p[0], p[1], math.degrees(p[2]), idx, pts[idx][0], pts[idx][1]))
for key, z, rm in (('k', lk, st['k'].range_max + 0.01), ('l', lz, 2.2)):
    h = P.hits_of(sp(st[key], z, rm), pts, idx, 1, 100, 0.20, m)
    pp = sp(st[key], z, rm)
    hh = P.hits_of(pp, pts, idx, 1, 100, 0.20, m)
    print(key, 'trafien', len(hh))
    for q in pp:
        r = P.hits_of([q], pts, idx, 1, 100, 0.20, m)
        if r:
            print('   %s x %.2f y %.2f  (k %d, bok %+.2f)' % (key, q[0], q[1], r[0][0], r[0][1]))
