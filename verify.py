"""Check dashboard syntax and exercise the local server."""
import re
import subprocess
import tempfile
import threading
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from server import Handler

root = Path(__file__).resolve().parent
html = (root / "index.html").read_text(encoding="utf-8")
script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
with tempfile.TemporaryDirectory() as tmp:
    js = Path(tmp) / "dashboard.js"
    js.write_text(script, encoding="utf-8")
    try:
        subprocess.run(["node", "--check", str(js)], check=True)
        print("Dashboard JavaScript syntax: OK")
    except FileNotFoundError:
        print("Node unavailable; skipped JavaScript syntax check.")
server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
try:
    conn = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    conn.request("GET", "/api/status")
    response = conn.getresponse()
    assert response.status == 200
    print("Server status:", response.read().decode())
    conn.request("GET", "/")
    response = conn.getresponse()
    assert response.status == 200 and b"Voltwise" in response.read()
    print("Dashboard served: OK")
    conn.close()
finally:
    server.shutdown()
    server.server_close()
