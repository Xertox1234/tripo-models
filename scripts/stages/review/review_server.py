"""Static server for the review page that also takes its result.
  python3 review_server.py PORT OUT.png
GET serves the repo root (cwd). POST /result writes OUT.png, POST /error writes OUT.png.error,
POST /log prints the line (progress)."""
import http.server, sys
from pathlib import Path
port, out = int(sys.argv[1]), Path(sys.argv[2])

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path == "/result":
            out.write_bytes(body)
        elif self.path == "/error":
            Path(str(out) + ".error").write_bytes(body)
        else:
            print("[page]", body.decode(errors="replace"), flush=True)
        self.send_response(204); self.end_headers()

http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
