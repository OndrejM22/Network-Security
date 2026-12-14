from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = "none"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
        elif self.path == "/claim":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(TOKEN.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        global TOKEN
        if self.path == "/claim":
            length = int(self.headers.get("Content-Length", 0))
            TOKEN = self.rfile.read(length).decode("utf-8").strip()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

HTTPServer(("0.0.0.0", 8090), Handler).serve_forever()

# To run this server, use the command:
# python task_5.py
# sudo nano /etc/tor/torrc
# sudo cp netsec.auth /var/lib/tor/netsec_onion/authorized_clients/netsec.auth
# sudo chown -R debian-tor:debian-tor /var/lib/tor/netsec_onion/
# sudo chmod 700 /var/lib/tor/netsec_onion/ /var/lib/tor/netsec_onion/authorized_clients/
# sudo chmod 600 /var/lib/tor/netsec_onion/authorized_clients/netsec.auth
# sudo service tor restart
# sudo cat /var/lib/tor/netsec_onion/hostname