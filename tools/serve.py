"""Dev server for the web folder: python3 tools/serve.py 8130   (/dev/ serves tools/dev, which never ships)"""
import http.server, os, sys, functools
here = os.path.dirname(os.path.abspath(__file__)); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8130
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".bin": "application/octet-stream", ".woff2": "font/woff2"}
    def translate_path(self, path):
        if path.startswith("/dev/"): keep = self.directory; self.directory = os.path.join(here, "dev"); r = super().translate_path(path[4:]); self.directory = keep; return r
        return super().translate_path(path)
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(H, directory=os.path.join(here, "..", "web"))).serve_forever()
