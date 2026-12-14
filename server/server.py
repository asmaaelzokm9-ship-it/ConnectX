import os
import socket
import sys
import threading
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.protocol import HOST, PORT, LineReader, encode  # noqa: E402
import database as db  # noqa: E402

clients = {}                 # username -> socket
clients_lock = threading.Lock()


def send(sock, msg):
    try:
        sock.sendall(encode(msg))
    except OSError:
        pass


def broadcast(msg, exclude=None):
    with clients_lock:
        targets = [s for u, s in clients.items() if u != exclude]
    for s in targets:
        send(s, msg)


def broadcast_users():
    with clients_lock:
        users = sorted(clients)
    broadcast({"type": "online_users", "users": users})


def now():
    return datetime.now().strftime("%H:%M")


def authenticate(sock, reader):
    """Loop until the client logs in successfully. Returns username or None."""
    while True:
        msg = reader.read()
        if msg is None:
            return None
        kind, user, pw = msg.get("type"), msg.get("username", "").strip(), msg.get("password", "")
        if kind == "register":
            ok, err = db.register_user(user, pw)
            send(sock, {"type": "register_result", "ok": ok, "error": err})
        elif kind == "login":
            ok, err = db.check_login(user, pw), ""
            if not ok:
                err = "Invalid username or password"
            else:
                with clients_lock:
                    if user in clients:
                        ok, err = False, "User already logged in"
                    else:
                        clients[user] = sock
            send(sock, {"type": "login_result", "ok": ok, "error": err, "username": user})
            if ok:
                return user


def handle_client(sock, addr):
    reader = LineReader(sock)
    username = None
    try:
        username = authenticate(sock, reader)
        if not username:
            return
        print(f"[+] {username} connected from {addr[0]}")
        send(sock, {"type": "history", "messages": db.get_history(username)})
        broadcast_users()
        broadcast({"type": "notification", "text": f"{username} joined the chat"}, exclude=username)

        while True:
            msg = reader.read()
            if msg is None or msg.get("type") == "logout":
                break
            kind, text = msg.get("type"), str(msg.get("text", "")).strip()
            if kind == "group_msg" and text:
                db.save_message(username, None, text)
                broadcast({"type": "group_msg", "from": username, "text": text, "time": now()})
            elif kind == "private_msg" and text:
                to = msg.get("to")
                with clients_lock:
                    target = clients.get(to)
                db.save_message(username, to, text)
                out = {"type": "private_msg", "from": username, "to": to, "text": text, "time": now()}
                send(sock, out)                       # echo to sender
                if target:
                    send(target, out)
                else:
                    send(sock, {"type": "notification", "text": f"{to} is offline (message saved)"})
    except (ConnectionError, OSError):
        pass
    finally:
        if username:
            with clients_lock:
                clients.pop(username, None)
            print(f"[-] {username} disconnected")
            broadcast_users()
            broadcast({"type": "notification", "text": f"{username} left the chat"})
        sock.close()


def main():
    db.init_db()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"ConnectX server listening on port {PORT} ...")
    try:
        while True:
            sock, addr = server.accept()
            threading.Thread(target=handle_client, args=(sock, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
