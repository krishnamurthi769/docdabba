"""
A local stand-in for the OpenAI Responses endpoint, for tests only. The app has no demo mode: point the real SDK here
with OPENAI_BASE_URL to exercise the full path without a key or a patient document.

    python tests/mock_openai.py            (listens on 127.0.0.1:8099)
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TYPHOID = {
    "lines": [
        {"text": "Dx: Enteric fever, K/C/O DM, HTN", "clear": True},
        {"text": "Tab Cifran 500 1-0-1", "clear": True},
        {"text": "Tab Glycomet 500 1-0-1", "clear": True},
        {"text": "Tab Dolo 650 SOS", "clear": True},
    ],
    "rotate_clockwise": 0,
    "photo_problems": [],
    "document_types": ["discharge_summary"],
    "handwritten": False,
    "newborn": False,
    "instructions_found": False,
    "diagnoses": [
        {"as_written": "Enteric fever", "condition": "typhoid", "certainty": "confirmed", "main_reason": True, "clear": True},
        {"as_written": "K/C/O DM", "condition": "diabetes", "certainty": "confirmed", "main_reason": False, "clear": True},
    ],
    "medicines": [
        {"name": "Cifran 500", "drug_class_guess": "fluoroquinolone", "clear": True},
        {"name": "Glycomet 500", "drug_class_guess": "antidiabetic", "clear": True},
        {"name": "Dolo 650", "drug_class_guess": "antipyretic", "clear": True},
    ],
    "comorbidities": ["diabetes", "hypertension"],
    "tests": [
        {"name": "Widal TO", "result": "1:160", "unit": None, "reference": None, "flag": "positive", "clear": True},
        {"name": "HbA1c", "result": "7.8", "unit": "%", "reference": "4.0 - 5.6", "flag": "high", "clear": True},
    ],
    "imaging_findings": [],
    "allergies_written": [],
    "age_as_written": "45 Y",
    "fever_status": "recovering",
    "doctor_diet_notes": "Soft bland diet, plenty of oral fluids",
    "legibility_score": 0.93,
    "uncertainty_notes": [],
}


class Handler(BaseHTTPRequestHandler):
    reply = TYPHOID
    status = 200
    choose = None  # a function of the request, when a test needs different answers
    seen: list[dict] = []

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        type(self).seen.append(body)
        if self.status != 200:
            return self._send(self.status, {"error": {"message": "unavailable", "type": "server_error"}})
        reply = type(self).choose(body) if type(self).choose else self.reply
        content = (
            {"type": "refusal", "refusal": "no"}
            if reply is None
            else {
                "type": "output_text",
                "text": reply if isinstance(reply, str) else json.dumps(reply),
                "annotations": [],
            }
        )
        self._send(
            200,
            {
                "id": "resp_test", "object": "response", "created_at": 0, "status": "completed", "model": body["model"],
                "output": [
                    {"id": "msg_test", "type": "message", "role": "assistant", "status": "completed", "content": [content]}
                ],
                "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
            },
        )

    def _send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def serve(port: int = 0) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    server = serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8099)
    print(f"mock OpenAI on http://127.0.0.1:{server.server_port}/v1", flush=True)
    server.serve_forever()
