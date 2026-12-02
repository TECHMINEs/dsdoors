"""Local preview of Website/ with caching turned off, so every page always loads its latest
HTML, CSS and scripts while the site is being edited. Usage: python3 serve.py [port]"""
import functools, http.server, sys
from pathlib import Path


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        self.send_header('Expires', '0')
        super().end_headers()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 5700
handler = functools.partial(NoCache, directory=str(Path(__file__).parent / 'Website'))
http.server.ThreadingHTTPServer(('127.0.0.1', port), handler).serve_forever()
