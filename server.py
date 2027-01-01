from functools import partial
from http.client import HTTPConnection, HTTPException
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import webbrowser


ROOT = Path(__file__).resolve().parent / "otsechka.online"
HOST, PORT = "127.0.0.1", 8765
URL = f"http://{HOST}:{PORT}/"


class GameServer(ThreadingHTTPServer):
    allow_reuse_address = sys.platform != "win32"
    request_queue_size = 64


class GameHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".wasm": "application/wasm",
        ".webmanifest": "application/manifest+json",
    }

    def end_headers(self):
        path = self.path.partition("?")[0]
        if path == "/" or path.endswith(".html"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True

    def log_message(self, fmt, *args):
        pass


def main():
    if not (ROOT / "index.html").is_file():
        sys.exit(f"Нет файла {ROOT / 'index.html'}")
    handler = partial(GameHandler, directory=str(ROOT))
    try:
        server = GameServer((HOST, PORT), handler)
    except OSError as error:
        sys.exit(f"Не удалось запустить сервер на {URL}\n{error}")

    with server:
        print(f"Отсечка  {URL}\nДля остановки нажмите Ctrl+C или закройте это окно.\n")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
