from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


def server(port=8765):
    handler = partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parent))
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


if __name__ == "__main__":
    with server() as http:
        url = f"http://127.0.0.1:{http.server_port}/"
        print(url, " - Ctrl+C to stop")
        webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
