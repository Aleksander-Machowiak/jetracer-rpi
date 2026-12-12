import math, time, rclpy
from tf2_ros import Buffer, TransformListener
rclpy.init(); n = rclpy.create_node('dryf'); b = Buffer(); TransformListener(b, n)
def g(a, c):
    t = b.lookup_transform(a, c, rclpy.time.Time()); q = t.transform.rotation
    return '%.3f %.3f %.1f' % (t.transform.translation.x, t.transform.translation.y, math.degrees(math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))))
t0 = time.time(); last = 0
while time.time() - t0 < 16:
    rclpy.spin_once(n, timeout_sec=0.05)
    if time.time() - last > 2 and time.time() - t0 > 1:
        last = time.time()
        try: print('%4.1f odom->base %s | map->odom %s | map->base %s' % (time.time() - t0, g('odom_frame', 'base_link'), g('map', 'odom_frame'), g('map', 'base_link')), flush=True)
        except Exception as e: print(e)
