"""Local preview of Website/, the way GitHub Pages serves it: under /dsdoors/ as well as at the top, and with 404.html for a
bad address. Nothing is cached, so a page always shows its latest version. Usage: python3 serve.py [port]"""
import functools, http.server, sys
from pathlib import Path

SITE = Path(__file__).parent / 'Website'


class Preview(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(path.removeprefix('/dsdoors') or '/')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        if code != 404:
            return super().send_error(code, message, explain)
        page = (SITE / '404.html').read_bytes()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(page)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(page)


port = int(sys.argv[1]) if len(sys.argv) > 1 else 5700
handler = functools.partial(Preview, directory=str(SITE))
http.server.ThreadingHTTPServer.request_queue_size = 256
http.server.ThreadingHTTPServer(('127.0.0.1', port), handler).serve_forever()
