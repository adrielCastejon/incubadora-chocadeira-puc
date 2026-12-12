"""Liga o Pico W na rede e envia o buffer.jsonl para o servidor do computador.

A rede e a senha vêm do .env. O computador responde um anúncio UDP, então o
Pico não precisa do endereço fixo. Se o envio falhar, o buffer fica na flash.
"""

import config

_ASK = b"brutmaschine?"


class Wifi:
    def __init__(self, store, say=None):
        self._store = store
        self._say = say or (lambda _line: None)
        self._wlan = None
        self._host = None
        self._sock = None
        self._pause = 0
        self._hunt = 0

    def connect(self, wait=True):
        """Entra na rede. wait False só dispara a tentativa e devolve na hora."""
        ssid = config.WIFI_SSID
        if not ssid:
            self._say("wifi: sem rede no .env")
            return False
        try:
            import network
            import time
        except ImportError:
            self._say("wifi: este ambiente nao tem radio")
            return False
        wlan = self._wlan or network.WLAN(network.STA_IF)
        self._wlan = wlan
        wlan.active(True)
        if not wlan.isconnected():
            connecting = getattr(network, "STAT_CONNECTING", 1)
            if wlan.status() != connecting:
                wlan.connect(ssid, config.WIFI_PASSWORD)
            if wait:
                for _ in range(30):
                    if wlan.isconnected():
                        break
                    time.sleep(0.5)
        if not wlan.isconnected():
            if wait:
                self._say("wifi: nao entrou em %s" % ssid)
            return False
        try:
            wlan.config(pm=0)
        except Exception as err:
            self._say("wifi: pm %s" % err)
        self._say("wifi: conectado %s" % wlan.ifconfig()[0])
        self._host = self._find()
        if self._host:
            self._say("wifi: servidor %s:%d" % self._host)
        else:
            self._say("wifi: servidor nao apareceu na rede")
        return True

    def flush(self):
        """Manda o que estiver no buffer, inclusive leitura invalida do SHT."""
        if not self._up():
            self._pause -= 1
            if self._pause <= 0:
                self._pause = 12
                self.connect(wait=False)
            return
        if not self._host:
            if not config.WIFI_SERVER:
                self._hunt -= 1
                if self._hunt > 0:
                    return
                self._hunt = 6
            self._host = self._find()
        if not self._host:
            return
        if not self._ensure():
            return
        batch = self._store.read_batch(config.BUFFER_BATCH)
        if not batch:
            return
        try:
            import json
            payload = b"".join(json.dumps(record).encode() + b"\n" for record in batch)
            _sendall(self._sock, payload)
        except Exception as err:
            self._say("Computador nao respondeu: %s" % err)
            self._close()
            return
        self._store.delete_confirmed(len(batch))
        self._say("wifi: %d registros enviados" % len(batch))

    def _up(self):
        return bool(self._wlan and self._wlan.isconnected())

    def _ensure(self):
        """Uma conexão TCP só, como no projeto N2. Sem prazo curto no connect."""
        if self._sock:
            return True
        if not self._host:
            return False
        import socket
        host, port = self._host
        try:
            addr = socket.getaddrinfo(host, port)[0][-1]
        except Exception as err:
            self._say("Computador nao respondeu: %s" % err)
            return False
        sock = socket.socket()
        try:
            sock.connect(addr)
        except Exception as err:
            self._say("Computador nao respondeu: %s" % err)
            sock.close()
            return False
        self._sock = sock
        self._say("wifi: conectado ao computador")
        return True

    def _close(self):
        sock = self._sock
        self._sock = None
        if not sock:
            return
        try:
            sock.close()
        except Exception:
            pass

    def _find(self):
        fixed = config.WIFI_SERVER
        if fixed:
            return _split_host(fixed, config.WIFI_PORT)
        try:
            import socket
        except ImportError:
            return None
        targets = ["255.255.255.255"]
        if self._wlan and self._wlan.isconnected():
            ip, mask, _gw, _dns = self._wlan.ifconfig()
            targets.append(_broadcast(ip, mask))
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.settimeout(3)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            except Exception as err:
                self._say("wifi: anuncio %s" % err)
            for target in targets:
                try:
                    sock.sendto(_ASK, (target, config.WIFI_DISCOVERY_PORT))
                except Exception as err:
                    self._say("wifi: anuncio %s" % err)
            try:
                _data, addr = sock.recvfrom(64)
            except Exception:
                return None
            return (addr[0], config.WIFI_PORT)
        finally:
            sock.close()

def _sendall(sock, data):
    sent = 0
    while sent < len(data):
        count = sock.send(data[sent:])
        if not count:
            break
        sent += count


def _split_host(raw, default_port):
    text = raw.strip()
    if ":" in text:
        host, port = text.rsplit(":", 1)
        return host, int(port)
    return text, default_port


def _broadcast(ip, mask):
    parts = zip(ip.split("."), mask.split("."))
    return ".".join(str(int(a) | (int(m) ^ 255)) for a, m in parts)
