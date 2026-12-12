import math, time, rclpy
from rclpy.qos import qos_profile_sensor_data
from nav_msgs.msg import Odometry
from geometry_msgs.msg import PoseWithCovarianceStamped
rclpy.init(); n = rclpy.create_node('skoki')
st = {'last': None, 'max': 0.0, 'n': 0, 'big': 0, 'dt': 0.0, 'tl': None}
am = []
def on_p(m):
    p = m.pose.pose.position
    now = time.monotonic()
    if st['last'] is not None:
        d = math.hypot(p.x - st['last'][0], p.y - st['last'][1])
        st['max'] = max(st['max'], d)
        if d > 0.005: st['big'] += 1
        st['dt'] = max(st['dt'], now - st['tl'])
    st['last'] = (p.x, p.y); st['tl'] = now; st['n'] += 1
def on_a(m):
    p = m.pose.pose; q = p.orientation
    am.append((round(time.monotonic(), 1), round(p.position.x, 3), round(p.position.y, 3), round(math.degrees(math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))), 1)))
n.create_subscription(Odometry, '/camera/pose/sample', on_p, qos_profile_sensor_data)
n.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', on_a, 10)
t0 = time.time()
while time.time() - t0 < 25:
    rclpy.spin_once(n, timeout_sec=0.05)
print('poza: %d wiadomosci, max skok %.4f m, skokow >5 mm %d, max przerwa %.3f s' % (st['n'], st['max'], st['big'], st['dt']))
print('amcl_pose:', am[-6:], 'razem', len(am))
