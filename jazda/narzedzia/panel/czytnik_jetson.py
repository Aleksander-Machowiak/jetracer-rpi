import glob
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time

import smbus

PIDF = '/tmp/panel_czytnik.pid'
RX = re.compile(r'seq=(\d+) v=(\S+) w=(\S+) -> steer=(\S+) thr=(\S+)')
CAM = re.compile(r'poza (\d+) Hz \| skan ([\d.]+) Hz \((\d+) ms\) \| pewnosc (\d+) \| x (\S+) y (\S+)')
PROC = {'cmd_receiver.py': 'cmd_receiver', 't265_jetson.py': 't265_jetson', 'jupyter': 'jupyter', '-': 'panel'}


def read(path, default=None):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def single():
    old = read(PIDF)
    if old and old.isdigit() and int(old) != os.getpid():
        if 'panel_czytnik' in (read('/proc/%s/cmdline' % old) or ''):
            os.kill(int(old), signal.SIGTERM)
    with open(PIDF, 'w') as f:
        f.write(str(os.getpid()))


class Procs:
    def __init__(self):
        self.names = {}
        self.last = {}
        self.t = 0.0

    def name(self, pid):
        c = (read('/proc/%s/cmdline' % pid) or '').split('\0')
        if not c or not os.path.basename(c[0]).startswith('python3'):
            return None
        for a in c[1:]:
            b = os.path.basename(a)
            if b in PROC:
                return PROC[b] if b != '-' or 'panel_czytnik' in c else None
        return None

    def sample(self):
        now = time.time()
        pids = [p for p in os.listdir('/proc') if p.isdigit()]
        self.names = {p: self.names[p] if p in self.names else self.name(p) for p in pids}
        out = {}
        cur = {}
        for p, n in self.names.items():
            if not n:
                continue
            s = read('/proc/%s/stat' % p)
            if not s:
                continue
            f = s.rsplit(')', 1)[1].split()
            cur[p] = int(f[11]) + int(f[12])
            d = cur[p] - self.last.get(p, cur[p])
            out[n] = round(out.get(n, 0.0) + (d / (now - self.t) if self.t else 0.0), 1)
        self.last = cur
        self.t = now
        return out


def cpu():
    v = [int(x) for x in read('/proc/stat').split('\n')[0].split()[1:8]]
    return sum(v), v[3] + v[4]


def mem():
    d = dict((a.split(':')[0], int(a.split()[1])) for a in read('/proc/meminfo').split('\n') if len(a.split()) > 1)
    return round(100.0 * (1 - d['MemAvailable'] / float(d['MemTotal'])), 1)


def pwm(bus, adr, ch):
    b = bus.read_i2c_block_data(adr, 6 + 4 * ch, 4)
    on, off = b[0] | b[1] << 8, b[2] | b[3] << 8
    if off & 4096:
        return 0.0
    if on & 4096:
        return 1.0
    return ((off - on) % 4096) / 4096.0


def drive(bus):
    d = {}
    try:
        x = bus.read_word_data(0x41, 2)
        d['bat'] = round(((((x & 255) << 8) | (x >> 8)) >> 3) * 0.004, 2)
    except OSError as e:
        d['bat_err'] = str(e)
    try:
        duty = pwm(bus, 0x60, 0)
        fwd, rev = pwm(bus, 0x60, 2), pwm(bus, 0x60, 1)
        d['pwm'] = round(duty, 3)
        d['dir'] = '' if duty == 0 else 'przód' if fwd > rev else 'tył' if rev > fwd else '?'
        pre = bus.read_byte_data(0x40, 0xFE)
        s = pwm(bus, 0x40, 0)
        d['servo'] = round(s * 4096 * (pre + 1) / 25000.0, 3) if s else None
    except OSError as e:
        d['pwm_err'] = str(e)
    return d


def usb():
    for p in glob.glob('/sys/bus/usb/devices/*/idVendor'):
        v, i = read(p), read(os.path.join(os.path.dirname(p), 'idProduct'))
        if (v, i) == ('8087', '0b37'):
            return 'gotowa'
        if (v, i) == ('03e7', '2150'):
            return 'czeka na start programu'
    return 'nie widać na USB'


def camera():
    p = os.path.expanduser('~/t265_jetson.log')
    try:
        with open(p, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 600))
            t = f.read().decode('utf-8', 'replace').strip().split('\n')
        age = time.time() - os.path.getmtime(p)
    except OSError:
        return {}
    d = {'wiek': round(age, 1), 'linia': t[-1][:160]}
    m = CAM.search(t[-1])
    if m and age < 10:
        d.update(poza=int(m.group(1)), skan=float(m.group(2)), ms=int(m.group(3)), pewnosc=int(m.group(4)))
    return d


def main():
    single()
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    rx = {'t': 0.0, 'log': []}
    jr = subprocess.Popen(['journalctl', '-f', '-n', '1', '-o', 'cat', '-u', 'cmd-receiver'],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def follow():
        for raw in jr.stdout:
            line = raw.decode('utf-8', 'replace').strip()
            m = RX.match(line)
            if m:
                rx['d'] = [int(m.group(1))] + [float(m.group(i)) for i in range(2, 6)]
                rx['t'] = time.time()
            elif line:
                rx['log'] = (rx['log'] + [time.strftime('%H:%M:%S ') + line[:160]])[-8:]

    th = threading.Thread(target=follow)
    th.daemon = True
    th.start()
    bus = smbus.SMBus(1)
    procs = Procs()
    slow = {}
    last = cpu()
    n = 0
    try:
        while True:
            t0 = time.time()
            if n % 5 == 0:
                dm = subprocess.Popen(['dmesg'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                oc = [a for a in dm.communicate()[0].decode('utf-8', 'replace').split('\n') if 'OC ALARM' in a]
                up = float(read('/proc/uptime').split()[0])
                m = re.match(r'\[\s*([\d.]+)\]', oc[-1]) if oc else None
                st = subprocess.Popen(['systemctl', 'is-active', 'cmd-receiver'], stdout=subprocess.PIPE)
                slow = {'oc': len(oc), 'oc_temu': round(up - float(m.group(1))) if m else None,
                        'usl': {'cmd-receiver': st.communicate()[0].decode().strip()},
                        'proc': procs.sample(), 'usb': usb(), 'up': int(up)}
            c = cpu()
            dt = max(1, c[0] - last[0])
            d = {'cpu': round(100.0 * (1 - (c[1] - last[1]) / float(dt)), 1), 'ram': mem(),
                 'load': float(read('/proc/loadavg').split()[0]),
                 'gpu': int(read('/sys/devices/gpu.0/load', '0')) / 10.0,
                 'eth': read('/sys/class/net/eth0/carrier') == '1', 'kam': camera(),
                 'rx': rx.get('d'), 'rx_wiek': round(time.time() - rx['t'], 1) if rx['t'] else None,
                 'rx_log': rx['log']}
            last = c
            for z in glob.glob('/sys/class/thermal/thermal_zone*'):
                k = read(z + '/type')
                if k in ('CPU-therm', 'GPU-therm'):
                    d['t_' + k[:3].lower()] = int(read(z + '/temp', '0')) / 1000.0
            d.update(drive(bus))
            d.update(slow)
            sys.stdout.write(json.dumps(d) + '\n')
            sys.stdout.flush()
            n += 1
            time.sleep(max(0.05, 1.0 - (time.time() - t0)))
    except BrokenPipeError:
        pass
    finally:
        jr.terminate()
        os._exit(0)


main()
