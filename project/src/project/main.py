import json
import pathlib
import socket
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler


BASE_DIR = pathlib.Path()
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"


class HttpHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/":
            self.send_html("index.html")

        elif self.path == "/message":
            self.send_html("message.html")

        elif self.path == "/style.css":
            self.send_static("style.css", "text/css")

        elif self.path == "/logo.png":
            self.send_static("logo.png", "image/png")

        else:
            self.send_html("error.html", 404)

    def do_POST(self):
        if self.path == "/message":

            data = self.rfile.read(int(self.headers["Content-Length"]))
            data_decode = data.decode()

            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(data_decode.encode(), ("127.0.0.1", 5000))
            sock.close()

            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()

    def send_html(self, filename, status=200):
        self.send_response(status)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        with open(filename, "rb") as file:
            self.wfile.write(file.read())

    def send_static(self, filename, content_type):
        self.send_response(200)
        self.send_header("Content-type", content_type)
        self.end_headers()

        with open(filename, "rb") as file:
            self.wfile.write(file.read())


def parse_data(data):
    result = {}

    pairs = data.split("&")

    for pair in pairs:
        key, value = pair.split("=")

        value = value.replace("+", " ")

        result[key] = value

    return result


def save_data(data):
    STORAGE_DIR.mkdir(exist_ok=True)

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            json_data = json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):
        json_data = {}

    parsed = parse_data(data)

    json_data[str(datetime.now())] = parsed

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)


def run_socket_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 5000))

    print("Socket server running on port 5000")

    while True:
        data, address = sock.recvfrom(1024)

        save_data(data.decode())


def run_http_server():
    server = HTTPServer(("", 3000), HttpHandler)

    print("HTTP server running on port 3000")

    server.serve_forever()


if __name__ == "__main__":

    http_thread = threading.Thread(target=run_http_server)
    socket_thread = threading.Thread(target=run_socket_server)

    http_thread.start()
    socket_thread.start()