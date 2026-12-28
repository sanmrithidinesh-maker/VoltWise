"""Local Voltwise dashboard server. Run with python server.py."""
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parent

def generate_reply(question, context):
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key:
        raise ValueError("AI is not configured")
    payload = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
        "instructions": (
            "You are an EV battery analytics assistant. Explain only the supplied "
            "vehicle data. Clearly distinguish estimates from measurements. "
            "Avoid definitive diagnoses. Recommend manufacturer guidance or a "
            "qualified technician for suspected battery faults. Be concise."
        ),
        "input": json.dumps({"vehicle_data": context, "question": question}),
        "max_output_tokens": 450
    }
    req = Request("https://api.openai.com/v1/responses",
                  data=json.dumps(payload).encode(),
                  headers={"Authorization": "Bearer " + key,
                           "Content-Type": "application/json"}, method="POST")
    with urlopen(req, timeout=45) as response:
        result = json.load(response)
    parts = [part.get("text", "") for item in result.get("output", [])
             for part in item.get("content", []) if part.get("type") == "output_text"]
    return "\n".join(parts) or "No response was returned."

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            return self.send_json(200, {"ai_enabled": bool(os.environ.get("OPENAI_API_KEY"))})
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/ask":
            return self.send_json(404, {"error": "Unknown endpoint"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 24000:
                return self.send_json(400, {"error": "Invalid request size"})
            data = json.loads(self.rfile.read(size))
            question = str(data.get("question", "")).strip()[:1000]
            context = data.get("context", {})
            if not question or not isinstance(context, dict):
                return self.send_json(400, {"error": "Question and vehicle data required"})
            if not os.environ.get("OPENAI_API_KEY"):
                return self.send_json(503, {"error": "AI is not configured"})
            reply = generate_reply(question, context)
            return self.send_json(200, {"reply": reply})
        except (ValueError, TypeError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Invalid request"})
        except (HTTPError, URLError, TimeoutError, OSError):
            return self.send_json(502, {"error": "AI service unavailable"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Voltwise is available at http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
