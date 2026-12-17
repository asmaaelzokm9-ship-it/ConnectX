# ConnectX – Multi-Client Chat Application

A desktop chat app built with **Python, TCP Sockets, Threading, Tkinter and SQLite**.

## Features
- Register / Login (passwords stored as salted SHA-256 hashes)
- Group chat
- Private chat
- Online users list
- Notifications (join/leave, unread counters + sound)
- Chat history saved in SQLite
- Desktop GUI (Tkinter)

## Architecture
```
Client GUI (Tkinter) -> ChatClient (socket + receive thread)
        |  TCP, JSON lines (newline separated)
Server (one thread per client) -> SQLite
```

## Project structure
```
common/protocol.py   shared message encoding + stream reader
server/server.py     TCP server, routing, online users
server/database.py   SQLite: users + messages
client/client.py     network logic (no GUI code)
client/gui.py        Tkinter login + chat screens
client/main.py       client entry point
```

## Run
Requires Python 3.8+ and customtkinter. Install it with `pip install customtkinter`.

```bash
# 1) on the server machine
python server/server.py

# 2) on each client machine
python client/main.py
```
Enter the server IP (`127.0.0.1` on the same PC), port `5555`, then Register and Login.
For different devices: same Wi-Fi, use the server's local IP (`ipconfig` / `ifconfig`) and allow port 5555 in the firewall.

## Message protocol
- Client -> Server: `login`, `register`, `group_msg`, `private_msg`, `logout`
- Server -> Client: `login_result`, `register_result`, `history`, `online_users`, `group_msg`, `private_msg`, `notification`
