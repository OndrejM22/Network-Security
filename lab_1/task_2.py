import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


notes = {}
next_id = 1


class Handler(BaseHTTPRequestHandler):
    
    def send_json(self, status: int = 200, payload: dict = {}):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path) 

        if url.path == "/":
            self.send_response(200)
            self.end_headers()
        elif url.path == "/echo":
            query = parse_qs(url.query)
            message = query.get("msg", [""])[0]
            self.send_json(200, {"msg": message})            
        elif url.path.startswith("/notes/"):
            try:
                note_id = int(url.path[len("/notes/"):])
            except ValueError:
                self.send_json(404)
                return

            note = notes.get(note_id)
            if note is None:
                self.send_json(404)
                return

            self.send_json(200, {"id": note_id, "text": note})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        global next_id
        url = urlparse(self.path)

        if url.path != "/notes":
            self.send_json(404)
            return

        content_type = self.headers.get("Content-Type", None)
        if not content_type:
            self.send_json(400)
            return
        elif content_type != "application/json":
            self.send_json(415)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self.send_json(400)
            return

        if "text" not in payload or not isinstance(payload["text"], str):
            self.send_json(400)
            return

        note_id = next_id
        next_id += 1
        notes[note_id] = payload["text"]
        self.send_json(201, {"id": note_id})
        
    def do_DELETE(self):
        url = urlparse(self.path)

        if not url.path.startswith("/notes/"):
            self.send_json(404)
            return

        try:
            note_id = int(url.path[len("/notes/"):])
        except ValueError:
            self.send_json(404)
            return

        if note_id not in notes:
            self.send_json(404)
            return

        del notes[note_id]
        self.send_json(204)

    def do_PUT(self):
        self.send_json(405)


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), Handler)
    server.serve_forever()