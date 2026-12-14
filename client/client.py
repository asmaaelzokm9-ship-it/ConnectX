import os
import socket
import sys
import threading

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.protocol import LineReader, encode  # noqa: E402


class ChatClient:
    """Network logic only. The GUI never touches the socket directly."""

    def __init__(self, on_message, on_disconnect=None):
        self.on_message, self.on_disconnect = on_message, on_disconnect
        self.sock = self.reader = None
        self.running = False

    def connect(self, host, port):
        self.sock = socket.create_connection((host, int(port)), timeout=5)
        self.sock.settimeout(None)
        self.reader = LineReader(self.sock)
        self.running = True
        threading.Thread(target=self._receive_loop, daemon=True).start()

    def _receive_loop(self):
        try:
            while self.running:
                msg = self.reader.read()
                if msg is None:
                    break
                self.on_message(msg)
        except OSError:
            pass
        finally:
            if self.running and self.on_disconnect:
                self.on_disconnect()
            self.running = False

    def _send(self, msg):
        try:
            self.sock.sendall(encode(msg))
        except (OSError, AttributeError):
            if self.on_disconnect:
                self.on_disconnect()

    def login(self, username, password):
        self._send({"type": "login", "username": username, "password": password})

    def register(self, username, password):
        self._send({"type": "register", "username": username, "password": password})

    def send_group(self, text):
        self._send({"type": "group_msg", "text": text})

    def send_private(self, to, text):
        self._send({"type": "private_msg", "to": to, "text": text})

    def close(self):
        if self.running:
            self._send({"type": "logout"})
        self.running = False
        try:
            self.sock.close()
        except (OSError, AttributeError):
            pass
