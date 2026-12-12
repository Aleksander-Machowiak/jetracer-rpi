import json
import math
import os
import re
import signal
import subprocess
import sys
import time

import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped, Twist
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import Log
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

PIDF = '/tmp/panel_czytnik.pid'
USL = ['jetracer-bringup', 'jetracer-odomtf', 'jetracer-most']
PROC = ['sllidar_node', 'robot_state_publisher', 'pose_to_tf.py', 'cmd_vel_udp.py', 't265_most.py', 'map_server',
        'amcl', 'controller_server', 'owal_jazda.py', 'nav2_costmap_2d', 'podglad.py', 'realsense2_camera_node']


def read(path, default=None):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def run(*a):
    try:
        return subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=2).stdout.decode('utf-8', 'replace')
    except (OSError, subprocess.TimeoutExpired):
        return ''


def single():
    old = read(PIDF)
    if old and old.isdigit() and int(old) != os.getpid():
        if 'panel_czytnik' in (read('/proc/%s/cmdline' % old) or ''):
            os.kill(int(old), signal.SIGTERM)
    with open(PIDF, 'w') as f:
        f.write(str(os.getpid()))


def yaw(q):
    return round(math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))), 1)


class Reader:
    def __init__(self, node):
        self.node = node
        self.cnt = {}
        self.val = {}
        self.seen = {}
        self.ros = []
        self.names = {}
        self.last = {}
        self.t = self.tp = time.time()
        self.c = self.cpu()
        self.n = 0
        self.slow = {}
        sub = node.create_subscription
        sub(LaserScan, '/scan', lambda m: self.on('/scan', self.scan(m)), qos_profile_sensor_data)
        sub(LaserScan, '/camera_scan', lambda m: self.on('/camera_scan', self.scan(m)), qos_profile_sensor_data)
        sub(Twist, '/cmd_vel', lambda m: self.on('/cmd_vel', [round(m.linear.x, 3), round(m.angular.z, 3)]), 10)
        sub(Odometry, '/odom_20hz', self.odom, 10)
        sub(PoseWithCovarianceStamped, '/amcl_pose', self.amcl,
            QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        sub(Log, '/rosout', self.rosout, 50)
        node.create_timer(1.0, self.tick)

    def on(self, k, v):
        self.cnt[k] = self.cnt.get(k, 0) + 1
        self.val[k] = v
        self.seen[k] = time.time()

    def scan(self, m):
        r = [x for x in m.ranges if m.range_min < x < m.range_max]
        return {'n': len(r), 'min': round(min(r), 2) if r else None}

    def odom(self, m):
        t = m.twist.twist.linear
        s = math.sqrt(t.x * t.x + t.y * t.y + t.z * t.z)
        self.on('/odom_20hz', round(s, 3) if math.isfinite(s) else None)

    def amcl(self, m):
        p = m.pose.pose
        c = m.pose.covariance
        self.on('/amcl_pose', [round(p.position.x, 3), round(p.position.y, 3), yaw(p.orientation),
                               round(100 * math.sqrt(max(0.0, c[0], c[7])), 1)])

    def rosout(self, m):
        if m.level >= 30:
            self.ros = (self.ros + [[time.strftime('%H:%M:%S'), 'błąd' if m.level >= 40 else 'ostrzeżenie',
                                     m.name, m.msg[:200]]])[-30:]

    def cpu(self):
        v = [int(x) for x in read('/proc/stat').split('\n')[0].split()[1:8]]
        return sum(v), v[3] + v[4]

    def name(self, pid):
        c = (read('/proc/%s/cmdline' % pid) or '').split('\0')
        if 'panel_czytnik' in c and c[0] == 'python3':
            return 'panel'
        for a in c[:2]:
            b = os.path.basename(a)
            if b in PROC:
                return b
        return None

    def procs(self):
        now = time.time()
        self.names = {p: self.names.get(p) or self.name(p) if p not in self.names else self.names[p]
                      for p in os.listdir('/proc') if p.isdigit()}
        out, cur = {}, {}
        for p, n in self.names.items():
            s = read('/proc/%s/stat' % p) if n else None
            if not s:
                continue
            f = s.rsplit(')', 1)[1].split()
            cur[p] = int(f[11]) + int(f[12])
            d = cur[p] - self.last.get(p, cur[p])
            out[n] = round(out.get(n, 0.0) + (d / (now - self.tp) if now > self.tp else 0.0), 1)
        self.last, self.tp = cur, now
        return out

    def slow_read(self):
        ping = re.search(r'time=([\d.]+)', run('ping', '-c1', '-W1', '10.0.0.2'))
        st = run('systemctl', 'is-active', *USL).split()
        wl = (read('/proc/net/wireless') or '').split('\n')
        uv = [read('/sys/class/hwmon/%s/in0_lcrit_alarm' % h) for h in os.listdir('/sys/class/hwmon')]
        tail = ''
        out = '/tmp/jazda.out'
        if os.path.exists(out):
            with open(out, 'rb') as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 1500))
                tail = f.read().decode('utf-8', 'replace')
        self.slow = {'ping': float(ping.group(1)) if ping else None, 'usl': dict(zip(USL, st)),
                     'tmux': run('tmux', 'ls', '-F', '#S').split(), 'proc': self.procs(),
                     'wifi': int(float(wl[2].split()[3])) if len(wl) > 2 else None,
                     'uv': '1' in uv, 'up': int(float(read('/proc/uptime').split()[0])),
                     'jazda': [a for a in tail.split('\n')[1:] if a.strip()][-12:],
                     'jazda_wiek': round(time.time() - os.path.getmtime(out)) if tail else None}

    def tick(self):
        now = time.time()
        if self.n % 5 == 0:
            self.slow_read()
        self.n += 1
        dt = max(0.1, now - self.t)
        hz = {k: round(v / dt, 1) for k, v in self.cnt.items()}
        self.cnt = {k: 0 for k in self.cnt}
        self.t = now
        c = self.cpu()
        mi = dict((a.split(':')[0], int(a.split()[1])) for a in read('/proc/meminfo').split('\n') if len(a.split()) > 1)
        d = {'cpu': round(100.0 * (1 - (c[1] - self.c[1]) / max(1, c[0] - self.c[0])), 1),
             'ram': round(100.0 * (1 - mi['MemAvailable'] / mi['MemTotal']), 1),
             'load': float(read('/proc/loadavg').split()[0]),
             't_cpu': int(read('/sys/class/thermal/thermal_zone0/temp', '0')) / 1000.0,
             'hz': hz, 'val': self.val, 'wiek': {k: round(now - v, 1) for k, v in self.seen.items()},
             'ros': self.ros}
        self.c = c
        try:
            p = os.path.expanduser('~/logi/live.json')
            if now - os.path.getmtime(p) < 3:
                with open(p) as f:
                    lv = json.load(f)
                d['live'] = {k: lv.get(k) for k in ('lap', 'cte', 'n_obs')}
        except (OSError, ValueError):
            pass
        d.update(self.slow)
        try:
            sys.stdout.write(json.dumps(d) + '\n')
            sys.stdout.flush()
        except BrokenPipeError:
            os._exit(0)


def main():
    single()
    signal.signal(signal.SIGTERM, lambda *a: os._exit(0))
    rclpy.init(signal_handler_options=rclpy.signals.SignalHandlerOptions.NO)
    node = rclpy.create_node('panel_czytnik')
    Reader(node)
    rclpy.spin(node)


main()
