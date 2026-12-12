import math, sys, time
import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener

def get(buf, a, b):
    t = buf.lookup_transform(a, b, rclpy.time.Time())
    q = t.transform.rotation
    yaw = math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)))
    return t.transform.translation.x, t.transform.translation.y, yaw

rclpy.init()
n = Node('pchanie')
buf = Buffer(); TransformListener(buf, n)
dur = float(sys.argv[1])
rows = []
t0 = time.time(); last = 0
while time.time() - t0 < dur:
    rclpy.spin_once(n, timeout_sec=0.05)
    if time.time() - last >= 0.2:
        last = time.time()
        try:
            rows.append((last - t0, get(buf, 'odom_frame', 'base_link'), get(buf, 'map', 'base_link')))
        except Exception:
            pass
with open('/tmp/pchanie.csv', 'w') as f:
    for t, o, m in rows:
        f.write('%.2f,%.4f,%.4f,%.2f,%.4f,%.4f,%.2f\n' % ((t,) + o + m))

def stats(i):
    p = [r[i] for r in rows]
    L = sum(math.hypot(p[k + 1][0] - p[k][0], p[k + 1][1] - p[k][1]) for k in range(len(p) - 1))
    d = math.hypot(p[-1][0] - p[0][0], p[-1][1] - p[0][1])
    dy = (p[-1][2] - p[0][2] + 180) % 360 - 180
    return L, d, dy
o = stats(1); m = stats(2)
print('probek %d' % len(rows))
print('T265 (x0.88): droga %.3f m, przesuniecie %.3f m, obrot %.1f st' % o)
print('AMCL        : droga %.3f m, przesuniecie %.3f m, obrot %.1f st' % m)
if m[1] > 0.05:
    print('stosunek T265/AMCL przesuniecia %.3f -> skala T265 do ustawienia %.3f' % (o[1] / m[1], 0.88 * m[1] / o[1]))
