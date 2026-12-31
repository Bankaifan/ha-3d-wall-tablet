"""Testserver: python3 server.py [port]  – /local/ zeigt auf ha/config/www/ wie in Home Assistant"""
import sys, os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
W = os.path.dirname(os.path.abspath(__file__))
class S(SimpleHTTPRequestHandler):
    def __init__(s, *a): super().__init__(*a, directory=W)
    def translate_path(s, p): return super().translate_path(p.replace('/local/', '/ha/config/www/', 1) if p.startswith('/local/') else p)
    def log_message(s, *a): pass
if __name__ == '__main__': ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8123), S).serve_forever()
