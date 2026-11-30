from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from checker import check

ROOT = Path(__file__).parent
MAX_BODY = 2_000_000

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/', '/index.html'):
            self.send_error(404)
            return
        body = (ROOT / 'index.html').read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/check':
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > MAX_BODY:
                raise ValueError('Upload must be under 2 MB.')
            payload = json.loads(self.rfile.read(length))
            reference, answer = payload.get('reference', ''), payload.get('answer', '')
            if not reference.strip() or not answer.strip():
                raise ValueError('Both files must contain text.')
            result = [item.__dict__ for item in check(reference, answer)]
            body = json.dumps({'results': result}, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
        except (ValueError, json.JSONDecodeError) as exc:
            body = json.dumps({'error': str(exc)}).encode('utf-8')
            self.send_response(400)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print('%s - %s' % (self.address_string(), fmt % args))

if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 8000), Handler)
    print('Open http://127.0.0.1:8000 in your browser. Stop with Ctrl+C.')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
    finally:
        server.server_close()
