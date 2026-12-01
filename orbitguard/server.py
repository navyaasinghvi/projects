import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from monitor import generate, classify

class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/events":
            body = json.dumps(classify(generate())).encode()
            mime = "application/json"
        elif self.path == "/":
            body = Path(__file__).with_name("index.html").read_bytes()
            mime = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8004), Dashboard).serve_forever()
