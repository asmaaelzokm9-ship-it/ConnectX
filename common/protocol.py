"""Shared protocol: every message is one JSON object followed by '\n'."""
import json

HOST = "0.0.0.0"      # server listens on all interfaces
PORT = 5555
ENCODING = "utf-8"


def encode(msg: dict) -> bytes:
    return (json.dumps(msg, ensure_ascii=False) + "\n").encode(ENCODING)


class LineReader:
    """TCP is a stream, so we buffer bytes and split on newline."""

    def __init__(self, sock):
        self.sock, self.buf = sock, b""

    def read(self):
        """Return next message dict, or None if the connection closed."""
        while b"\n" not in self.buf:
            data = self.sock.recv(4096)
            if not data:
                return None
            self.buf += data
        line, self.buf = self.buf.split(b"\n", 1)
        try:
            return json.loads(line.decode(ENCODING))
        except json.JSONDecodeError:
            return {"type": "invalid"}
