#!/usr/bin/env python3
import json, os, subprocess, base64, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('LICENSE_REPO', 'AlanGamingOfficial/subway-surf-license')
PATH = os.environ.get('LICENSE_PATH', 'devices.json')
BRANCH = os.environ.get('LICENSE_BRANCH', 'main')
PORT = int(os.environ.get('PORT', '8787'))

def gh_api(args, input_bytes=None):
    r = subprocess.run(['gh','api'] + args, input=input_bytes, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode('utf-8', 'ignore') or r.stdout.decode('utf-8','ignore'))
    return r.stdout

def get_devices():
    out = gh_api([f'repos/{REPO}/contents/{PATH}', '-f', f'ref={BRANCH}'])
    j = json.loads(out.decode('utf-8'))
    content = base64.b64decode((j.get('content') or '').replace('\n','')).decode('utf-8')
    data = json.loads(content)
    if not isinstance(data.get('devices'), list):
        data['devices'] = []
    return {'sha': j.get('sha'), 'data': data}

def put_devices(data, message):
    # refresh sha
    latest = get_devices()
    sha = latest['sha']
    data = dict(data)
    from datetime import datetime, timezone
    data['updated'] = datetime.now().strftime('%Y-%m-%d')
    payload = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    b64 = base64.b64encode(payload.encode('utf-8')).decode('ascii')
    body = {'message': message or 'Update devices.json', 'content': b64, 'branch': BRANCH, 'sha': sha}
    out = gh_api([f'repos/{REPO}/contents/{PATH}', '--method', 'PUT', '--input', '-'], input_bytes=json.dumps(body).encode('utf-8'))
    j = json.loads(out.decode('utf-8'))
    return {'sha': (j.get('content') or {}).get('sha') or sha, 'ok': True}

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype='application/json; charset=utf-8'):
        b = body if isinstance(body, (bytes, bytearray)) else body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = urlparse(self.path).path
        if p == '/api/devices':
            try:
                self._send(200, json.dumps(get_devices(), ensure_ascii=False))
            except Exception as e:
                self._send(500, json.dumps({'error': str(e)}, ensure_ascii=False))
            return
        if p == '/' or p == '/index.html':
            p = '/index.html'
        # static
        local = os.path.join(ROOT, p.lstrip('/'))
        if os.path.isfile(local):
            ctype = 'text/html; charset=utf-8'
            if local.endswith('.json'): ctype='application/json; charset=utf-8'
            if local.endswith('.js'): ctype='application/javascript; charset=utf-8'
            if local.endswith('.css'): ctype='text/css; charset=utf-8'
            with open(local,'rb') as f: data=f.read()
            self._send(200, data, ctype)
            return
        self._send(404, 'not found', 'text/plain; charset=utf-8')

    def do_POST(self):
        p = urlparse(self.path).path
        if p == '/api/devices':
            try:
                n = int(self.headers.get('Content-Length') or '0')
                raw = self.rfile.read(n) if n>0 else b'{}'
                body = json.loads(raw.decode('utf-8') or '{}')
                res = put_devices(body.get('data') or {}, body.get('message') or 'Update devices.json')
                self._send(200, json.dumps(res, ensure_ascii=False))
            except Exception as e:
                self._send(500, json.dumps({'error': str(e)}, ensure_ascii=False))
            return
        self._send(404, 'not found', 'text/plain; charset=utf-8')

    def log_message(self, fmt, *args):
        sys.stderr.write(fmt % args + "\n")

if __name__ == '__main__':
    # ensure gh works
    try:
        who = subprocess.run(['gh','api','user','--jq','.login'], capture_output=True, text=True)
        if who.returncode != 0:
            print('WARNING: gh belum login. Jalankan: gh auth login', file=sys.stderr)
        else:
            print('gh account:', who.stdout.strip())
    except Exception as e:
        print('WARNING: gh check failed:', e, file=sys.stderr)
    print(f'License server jalan di http://127.0.0.1:{PORT}')
    print('Buka URL itu, lalu tombol Simpan/Aktifkan/Hapus akan otomatis pakai server lokal (tanpa PAT di browser).')
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
