"""A practice web service for Chapter 55. Standard library only.

Run it in one terminal and leave it running:  python practice_api.py
"""

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

TASKS = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Pay electricity bill", "done": True},
    {"id": 3, "title": "Book train tickets", "done": False},
]
API_KEY = "practice-key-123"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/tasks":
            tasks = TASKS
            if "done" in query:
                wanted = query["done"][0] == "true"
                tasks = [task for task in TASKS if task["done"] == wanted]
            self.reply(200, tasks)
        elif url.path.startswith("/tasks/"):
            task_id = url.path.removeprefix("/tasks/")
            matches = [task for task in TASKS if str(task["id"]) == task_id]
            if matches:
                self.reply(200, matches[0])
            else:
                self.reply(404, {"detail": f"Task {task_id} not found"})
        elif url.path == "/slow":
            time.sleep(5)
            self.reply(200, {"message": "Sorry for the wait"})
        elif url.path == "/broken":
            self.reply(500, {"detail": "Internal Server Error"})
        elif url.path == "/private":
            if self.headers.get("X-API-Key") == API_KEY:
                self.reply(200, {"secret": "The meeting is at 4 pm"})
            else:
                self.reply(401, {"detail": "Missing or wrong API key"})
        else:
            self.reply(404, {"detail": "Not found"})

    def do_POST(self):
        if self.path != "/tasks":
            self.reply(404, {"detail": "Not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length))
            title = data["title"].strip()
        except (json.JSONDecodeError, KeyError, AttributeError):
            self.reply(422, {"detail": "A JSON body with a 'title' is required"})
            return
        task = {"id": len(TASKS) + 1, "title": title, "done": False}
        TASKS.append(task)
        self.reply(201, task)

    def reply(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


print("Practice API on http://localhost:8000  (Ctrl+C to stop)")
ThreadingHTTPServer(("localhost", 8000), Handler).serve_forever()
