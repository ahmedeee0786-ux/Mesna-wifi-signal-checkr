"""
WiFi Radar Scanner - Scans all nearby WiFi networks
and displays them on a real-time radar visualization.
"""
import subprocess, re, time, threading, json
from datetime import datetime
from flask import Flask, render_template, jsonify, make_response
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wifiradar2024'
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

scanning = False
scan_data = {}

def get_connected_ssid():
    try:
        r = subprocess.run(['netsh','wlan','show','interfaces'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW)
        m = re.search(r'^\s*SSID\s*:\s*(.+)$', r.stdout, re.MULTILINE)
        if m:
            s = m.group(1).strip()
            if not s.startswith('BSSID'):
                return s
    except: pass
    return None

def scan_networks():
    try:
        r = subprocess.run(['netsh','wlan','show','networks','mode=bssid'],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW)
        nets = []
        blocks = re.split(r'SSID \d+ :', r.stdout)
        for block in blocks[1:]:
            lines = block.strip().split('\n')
            ssid = lines[0].strip() if lines else ''
            if not ssid: ssid = '[Hidden]'
            auth = ''
            am = re.search(r'Authentication\s*:\s*(.+)', block)
            if am: auth = am.group(1).strip()
            bssid_parts = re.split(r'BSSID \d+\s*:', block)
            for bp in bssid_parts[1:]:
                sig = re.search(r'Signal\s*:\s*(\d+)%', bp)
                ch = re.search(r'Channel\s*:\s*(\d+)', bp)
                radio = re.search(r'Radio type\s*:\s*(.+)', bp)
                bssid = re.search(r'([0-9a-fA-F:]{17})', bp)
                if sig:
                    signal = int(sig.group(1))
                    nets.append({
                        'ssid': ssid,
                        'bssid': bssid.group(1) if bssid else '??',
                        'signal': signal,
                        'dbm': round((signal/100)*70 - 100, 1),
                        'channel': int(ch.group(1)) if ch else 0,
                        'radio': radio.group(1).strip() if radio else '',
                        'auth': auth,
                        'quality': 'strong' if signal>=70 else ('normal' if signal>=40 else 'weak')
                    })
        nets.sort(key=lambda x: x['signal'], reverse=True)
        return nets
    except Exception as e:
        print(f"Scan error: {e}")
        return []

def scan_loop():
    global scanning
    scanning = True
    count = 0
    while scanning:
        count += 1
        connected = get_connected_ssid()
        nets = scan_networks()
        for n in nets:
            n['is_connected'] = (n['ssid'] == connected) if connected else False
            bid = n['bssid']
            if bid not in scan_data: scan_data[bid] = []
            scan_data[bid].append(n['signal'])
            if len(scan_data[bid]) > 20: scan_data[bid] = scan_data[bid][-20:]
            n['history'] = scan_data[bid]
        socketio.emit('scan_result', {
            'networks': nets,
            'count': count,
            'time': datetime.now().strftime('%H:%M:%S'),
            'connected': connected,
            'total': len(nets)
        })
        time.sleep(2)

@app.route('/')
def index():
    resp = make_response(render_template('index.html'))
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp

@app.after_request
def add_no_cache(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    return response

@socketio.on('connect')
def on_connect():
    print('[+] Client connected')

@socketio.on('start_scan')
def on_start():
    global scanning, scan_data
    if not scanning:
        scan_data = {}
        socketio.start_background_task(scan_loop)
        emit('scan_started')

@socketio.on('stop_scan')
def on_stop():
    global scanning
    scanning = False
    emit('scan_stopped')

if __name__ == '__main__':
    print("=" * 50)
    print("  WiFi Radar Scanner")
    print("  http://localhost:8081")
    print("=" * 50)
    socketio.run(app, host='0.0.0.0', port=8081,
                 debug=False, allow_unsafe_werkzeug=True)
