"""Página do log da incubadora. Roda no computador, na mesma rede do Pico.

    python3 servidor.py

O Pico anuncia em UDP e depois envia o buffer.jsonl em POST /log.
Abra http://<ip-deste-computador>:8080
"""

import json
import os
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8080
TCP_PORT = 5000
DISCOVERY_PORT = 37020
HERE = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(HERE, "logs.jsonl")

_MODES = {
    "prod": "producao",
    "dry_lamp": "secagem com lampada",
    "reset": "reinicializacao do ar",
}


def main():
    threading.Thread(target=_listen_discovery, daemon=True).start()
    threading.Thread(target=_listen_tcp, daemon=True).start()
    httpd = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    ips = _local_ips()
    print("servidor do log na porta %d" % PORT, flush=True)
    for ip in ips:
        print("  http://%s:%d" % (ip, PORT), flush=True)
    if not ips:
        print("  http://127.0.0.1:%d" % PORT, flush=True)
    httpd.serve_forever()


def _listen_tcp():
    """O Pico segura uma conexão e manda uma linha JSON por leitura. Igual ao N2."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", TCP_PORT))
    sock.listen(2)
    print("TCP porta %d aguardando o Pico." % TCP_PORT, flush=True)
    while True:
        conn, addr = sock.accept()
        print("Pico conectado: %s" % addr[0], flush=True)
        threading.Thread(target=_ler_pico, args=(conn, addr), daemon=True).start()


def _ler_pico(conn, addr):
    buf = b""
    conn.settimeout(30)
    try:
        while True:
            try:
                data = conn.recv(1024)
            except socket.timeout:
                continue
            if not data:
                break
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.strip()
                if not text:
                    continue
                try:
                    record = json.loads(text.decode())
                except (UnicodeError, json.JSONDecodeError):
                    continue
                if isinstance(record, dict):
                    _append([record])
                elif isinstance(record, list):
                    _append(record)
    finally:
        conn.close()
        print("Pico saiu: %s" % addr[0], flush=True)


def _listen_discovery():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", DISCOVERY_PORT))
    while True:
        data, addr = sock.recvfrom(128)
        if data.startswith(b"brutmaschine"):
            sock.sendto(b"ok", addr)


def _local_ips():
    found = []
    try:
        import subprocess
        out = subprocess.check_output(["hostname", "-I"], text=True)
        for ip in out.split():
            if "." in ip and ip not in found:
                found.append(ip)
    except (OSError, subprocess.CalledProcessError):
        pass
    return found


def _append(records):
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
            fh.write("\n")


def _read():
    if not os.path.exists(LOG_PATH):
        return []
    rows = []
    with open(LOG_PATH, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows[-200:]


def _clock(seconds):
    try:
        seconds = int(seconds)
    except (TypeError, ValueError):
        return "--:--:--"
    return "%02d:%02d:%02d" % (seconds // 3600, seconds // 60 % 60, seconds % 60)


def _page():
    rows = list(reversed(_read()))
    body = []
    if not rows:
        body.append("<p>Nenhum registro ainda. O Pico envia a leitura a cada 5 segundos, com a rede no ar.</p>")
    else:
        body.append("<table><tr><th>Tempo</th><th>Dia</th><th>Temperatura</th><th>Umidade do ovo</th><th>Lâmpada</th><th>Pastilha</th><th>Ar livre</th><th>Modo</th></tr>")
        for row in rows:
            temp = row.get("t")
            hum = row.get("u")
            body.append(
                "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                % (
                    _clock(row.get("s")),
                    _esc(row.get("day")),
                    "--" if temp is None else "%s °C" % temp,
                    "--" if hum is None else "%s %%" % hum,
                    "ligada" if row.get("lamp") else "desligada",
                    "ligada" if row.get("hum") else "desligada",
                    "ligado" if row.get("air") else "desligado",
                    _esc(_MODES.get(row.get("mode"), row.get("mode"))),
                )
            )
        body.append("</table>")
    return """<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="5">
<title>Brutmaschine</title>
<style>
body { font-family: sans-serif; margin: 2rem; }
table { border-collapse: collapse; }
td, th { border: 1px solid #ccc; padding: 0.3rem 0.6rem; text-align: left; }
</style>
</head>
<body>
<h1>Brutmaschine</h1>
%s
</body>
</html>
""" % "\n".join(body)


def _esc(value):
    text = "" if value is None else str(value)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/log.json":
            body = json.dumps(_read()).encode()
            self._send(200, "application/json", body)
            return
        self._send(200, "text/html; charset=utf-8", _page().encode())

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path != "/log":
            self.send_error(404)
            return
        size = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(size)
        try:
            records = json.loads(raw.decode())
        except (UnicodeError, json.JSONDecodeError):
            self.send_error(400)
            return
        if isinstance(records, dict):
            records = [records]
        if not isinstance(records, list):
            self.send_error(400)
            return
        _append(records)
        self._send(200, "text/plain", b"ok")

    def _send(self, code, kind, body):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("http", fmt % args)


if __name__ == "__main__":
    main()
