import json
import secrets
import ssl
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlparse


sessions = {}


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
        elif url.path == "/me":
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
            session = cookie.get("session")
            user = sessions.get(session.value) if session else None

            if user is None:
                self.send_json(401)
            else:
                self.send_json(200, {"user": user})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        url = urlparse(self.path)

        if url.path != "/login":
            self.send_json(404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self.send_json(400)
            return

        if "user" not in payload or "password" not in payload:
            self.send_json(400)
            return

        user, password = payload["user"], payload["password"]
        if password != "netsec":
            self.send_json(401)
            return

        token = secrets.token_hex(16)
        sessions[token] = user

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header(
            "Set-Cookie", f"session={token}; Secure; HttpOnly; Path=/"
        )
        self.end_headers()


class MTLSHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlparse(self.path).path == "/whoami":
            cert = self.connection.getpeercert()
            subject = dict(item[0] for item in cert.get("subject", ()))
            cn = subject.get("commonName", "").encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(cn)))
            self.end_headers()
            self.wfile.write(cn)
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8443), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("server.crt", "server.key")
    server.socket = context.wrap_socket(server.socket, server_side=True)

    mtls_server = HTTPServer(("0.0.0.0", 8444), MTLSHandler)
    mtls_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    mtls_context.load_cert_chain("server.crt", "server.key")
    mtls_context.load_verify_locations("ca.crt")
    mtls_context.verify_mode = ssl.CERT_REQUIRED
    mtls_server.socket = mtls_context.wrap_socket(mtls_server.socket, server_side=True)
    threading.Thread(target=mtls_server.serve_forever, daemon=True).start()

    server.serve_forever()