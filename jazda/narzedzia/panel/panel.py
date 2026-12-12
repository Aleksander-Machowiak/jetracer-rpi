import collections
import http.server
import json
import os
import subprocess
import threading
import time
import webbrowser

D = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(D, '..', '..', '..', 'notatki', 'podejscie2', 'architektura.html')
PORT = 8090
ROS = "bash -c 'export FASTDDS_BUILTIN_TRANSPORTS=UDPv4; source /opt/ros/jazzy/setup.bash; exec python3 -u - panel_czytnik'"
USTAWIENIA = dict(w.strip().split('=', 1) for w in open(os.path.join(D, '..', '..', 'laptop', 'ustawienia.env'), encoding='utf-8') if '=' in w)
HOSTS = {'jetson': (USTAWIENIA['JETSON'], 'python3 -u - panel_czytnik', 'czytnik_jetson.py'),
         'rp4': (USTAWIENIA['RP4'], ROS, 'czytnik_rp4.py')}
NAMES = {'jetson': 'Jetson', 'rp4': 'RP4'}

lock = threading.Lock()
now = {k: {'d': None, 't': 0.0, 'err': 'łączenie'} for k in HOSTS}
hist = collections.deque(maxlen=600)
events = collections.deque(maxlen=200)
state = {}
procs = {}


def event(level, text):
    events.appendleft([time.strftime('%H:%M:%S'), level, text])


def change(key, value, level, text):
    old = state.get(key)
    state[key] = value
    if old is not None and old != value:
        event(level, text)


def watch(k, d):
    if k == 'jetson':
        oc = state.get('oc')
        state['oc'] = d['oc']
        if oc is not None and d['oc'] > oc:
            event('uwaga', 'Jetson: przeciążenie zasilania, nowych alarmów: %d' % (d['oc'] - oc))
        b = d.get('bat')
        if b:
            change('bat', b < 10.5, 'błąd' if b < 10.5 else 'info', 'Bateria silników %.2f V' % b)
        change('ruch', bool(d.get('pwm')), 'info', 'Silnik dostaje napięcie' if d.get('pwm') else 'Silnik bez napięcia')
        for line in d['rx_log']:
            if line not in state.setdefault('rxl', []):
                state['rxl'] = (state['rxl'] + [line])[-40:]
                event('uwaga' if 'WATCHDOG' in line else 'info', 'cmd_receiver: ' + line)
        cam = 't265_jetson' in d['proc']
        change('cam', cam, 'info' if cam else 'uwaga', 'Program kamery ' + ('działa' if cam else 'zatrzymany'))
    else:
        change('uv', d['uv'], 'błąd' if d['uv'] else 'info', 'RP4: ' + ('za niskie napięcie zasilania' if d['uv'] else 'napięcie w normie'))
        change('ping', d['ping'] is None, 'błąd' if d['ping'] is None else 'info',
               'Kabel RP4–Jetson: ' + ('brak odpowiedzi' if d['ping'] is None else 'odpowiada'))
        old = state.get('tmux')
        state['tmux'] = d['tmux']
        if old is not None:
            for s in set(d['tmux']) - set(old):
                event('info', 'RP4: uruchomiono sesję ' + s)
            for s in set(old) - set(d['tmux']):
                event('uwaga', 'RP4: zakończona sesja ' + s)
    for s, v in d['usl'].items():
        change('usl_' + s, v, 'info' if v == 'active' else 'błąd', '%s: usługa %s %s' % (NAMES[k], s, 'działa' if v == 'active' else v))


def follow(k):
    host, cmd, src = HOSTS[k]
    with open(os.path.join(D, src), 'rb') as f:
        code = f.read().replace(b'\r\n', b'\n')
    while True:
        err = 'brak połączenia'
        try:
            p = subprocess.Popen(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=6', '-o', 'ServerAliveInterval=3',
                                  '-o', 'ServerAliveCountMax=2', host, cmd],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            procs[k] = p
            tail = collections.deque(maxlen=3)
            threading.Thread(target=lambda: [tail.append(a.decode('utf-8', 'replace').strip()) for a in p.stderr
                                             if not a.startswith(b'**')], daemon=True).start()
            p.stdin.write(code)
            p.stdin.close()
            for raw in p.stdout:
                try:
                    d = json.loads(raw.decode('utf-8'))
                except ValueError:
                    continue
                with lock:
                    if now[k]['err']:
                        event('info', NAMES[k] + ': połączono')
                    now[k] = {'d': d, 't': time.time(), 'err': None}
                    watch(k, d)
            p.wait()
            err = ' '.join(tail)[-200:] or err
        except OSError as e:
            err = str(e)
        with lock:
            if not now[k]['err']:
                event('błąd', NAMES[k] + ': utracono połączenie')
            now[k]['err'] = err
        time.sleep(3)


def record():
    while True:
        time.sleep(1)
        with lock:
            j, r = [now[k]['d'] if not now[k]['err'] and time.time() - now[k]['t'] < 4 else None for k in ('jetson', 'rp4')]
            rx = (j or {}).get('rx')
            if rx and (j.get('rx_wiek') or 0) > 3:
                rx = None
            od = r and r['wiek'].get('/odom_20hz', 99) < 2
            hist.append([int(time.time()), j and j.get('bat'), rx and rx[1], r['val']['/odom_20hz'] if od else None,
                         j and round(100 * j.get('pwm', 0)), j and j['cpu'], r and r['cpu']])


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/dane':
            with lock:
                body = json.dumps({'t': time.time(), 'now': now, 'hist': list(hist), 'ev': list(events)[:60]}).encode()
            ct = 'application/json'
        elif path in ('/', '/plan'):
            with open(os.path.join(D, 'panel.html') if path == '/' else PLAN, 'rb') as f:
                body = f.read().replace(b'__RP4__', USTAWIENIA['RP4'].split('@')[-1].encode())
            ct = 'text/html; charset=utf-8'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', ct)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def log_message(self, *a):
        pass


class S(http.server.ThreadingHTTPServer):
    allow_reuse_address = False


if __name__ == '__main__':
    srv = S(('127.0.0.1', PORT), H)
    for k in HOSTS:
        threading.Thread(target=follow, args=(k,), daemon=True).start()
    threading.Thread(target=record, daemon=True).start()
    print('panel: http://localhost:%d  (Ctrl+C kończy)' % PORT, flush=True)
    if not os.environ.get('PANEL_BEZ_PRZEGLADARKI'):
        webbrowser.open('http://localhost:%d' % PORT)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs.values():
            p.terminate()
