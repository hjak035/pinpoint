#!/usr/bin/env python3
"""Serve this folder for local play.

Plain `python3 -m http.server` sends no cache headers, so browsers are free to
reuse an old index.html without ever asking the server — which is how you end up
staring at yesterday's build. This adds `Cache-Control: no-cache`, meaning the
browser must revalidate every file; unchanged ones still come back as a cheap
304, so the satellite tiles are not re-downloaded on every visit.

    python3 serve.py [port]
"""
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class FreshHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, must-revalidate')
        super().end_headers()

    def log_message(self, fmt, *args):      # keep the window quiet
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8777
    here = os.path.dirname(os.path.abspath(__file__))   # serve the folder this script is in
    handler = partial(FreshHandler, directory=here)
    with ThreadingHTTPServer(('127.0.0.1', port), handler) as httpd:
        print(f'Pinpoint is at http://localhost:{port}/')
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nStopped.')


if __name__ == '__main__':
    main()
