import queue
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from client import ChatClient


GROUP = "__group__"

# ConnectX Visual Identity
BG = "#F3F6FC"
WHITE = "#FFFFFF"
NAVY = "#17243A"
PRIMARY = "#5278F5"
PRIMARY_HOVER = "#3D62DD"
TEXT = "#26344D"
MUTED = "#8A97AB"
BORDER = "#E8EDF5"
LIGHT_BLUE = "#EDF2FF"
GREEN = "#20B981"


ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class App:

    def __init__(self, root):

        self.root = root
        self.root.title("ConnectX | Beyond Messaging")
        self.root.geometry("1200x780")
        self.root.minsize(950, 650)
        self.root.configure(bg=BG)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.q = queue.Queue()

        self.client = ChatClient(
            self.q.put,
            lambda: self.q.put({"type": "_disconnected"})
        )

        self.me = None

        self.convs = {GROUP: []}
        self.unread = {}
        self.users = []
        self.current = GROUP

        self.show_login()

        self.root.after(100, self.poll)

    # =====================================
    # LOGIN SCREEN
    # =====================================

    def show_login(self):

        self.clear_screen()

        self.root.configure(fg_color=BG)

        main = ctk.CTkFrame(
            self.root,
            fg_color=BG,
            corner_radius=0
        )

        main.pack(fill="both", expand=True)

        # Left branding panel

        left = ctk.CTkFrame(
            main,
            fg_color=NAVY,
            corner_radius=0,
            width=470
        )

        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        logo = ctk.CTkLabel(
            left,
            text="CX",
            font=("Segoe UI", 42, "bold"),
            text_color=WHITE,
            fg_color=PRIMARY,
            corner_radius=20,
            width=95,
            height=95
        )

        logo.place(relx=0.5, rely=0.30, anchor="center")

        ctk.CTkLabel(
            left,
            text="ConnectX",
            font=("Segoe UI", 36, "bold"),
            text_color=WHITE
        ).place(relx=0.5, rely=0.44, anchor="center")

        ctk.CTkLabel(
            left,
            text="Beyond Messaging.",
            font=("Segoe UI", 17),
            text_color="#B7C7E5"
        ).place(relx=0.5, rely=0.51, anchor="center")

        ctk.CTkLabel(
            left,
            text="A smarter way to stay connected.",
            font=("Segoe UI", 12),
            text_color="#8FA3C8"
        ).place(relx=0.5, rely=0.58, anchor="center")

        ctk.CTkLabel(
            left,
            text="NETWORK PROGRAMMING PROJECT",
            font=("Segoe UI", 9, "bold"),
            text_color="#7287AA"
        ).place(relx=0.5, rely=0.94, anchor="center")

        # Right login area

        right = ctk.CTkFrame(
            main,
            fg_color=BG,
            corner_radius=0
        )

        right.pack(side="left", fill="both", expand=True)

        card = ctk.CTkFrame(
            right,
            fg_color=WHITE,
            corner_radius=22,
            border_width=1,
            border_color=BORDER,
            width=410
        )

        card.place(relx=0.5, rely=0.5, anchor="center")

        content = ctk.CTkFrame(
            card,
            fg_color=WHITE
        )

        content.pack(padx=38, pady=38, fill="both")

        ctk.CTkLabel(
            content,
            text="Welcome back",
            font=("Segoe UI", 27, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            content,
            text="Sign in to continue to ConnectX",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(anchor="w", pady=(5, 25))

        self.e_host = ctk.StringVar(value="127.0.0.1")
        self.e_port = ctk.StringVar(value="5555")
        self.e_user = ctk.StringVar()
        self.e_pass = ctk.StringVar()

        self.login_field(content, "SERVER IP", self.e_host)
        self.login_field(content, "PORT", self.e_port)
        self.login_field(content, "USERNAME", self.e_user)
        self.login_field(
            content,
            "PASSWORD",
            self.e_pass,
            show="*"
        )

        ctk.CTkButton(
            content,
            text="Sign In  →",
            height=48,
            corner_radius=12,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 14, "bold"),
            command=lambda: self.auth("login")
        ).pack(fill="x", pady=(25, 10))

        ctk.CTkButton(
            content,
            text="Create New Account",
            height=43,
            corner_radius=12,
            fg_color=LIGHT_BLUE,
            hover_color="#DFE8FF",
            text_color=PRIMARY,
            font=("Segoe UI", 12, "bold"),
            command=lambda: self.auth("register")
        ).pack(fill="x")

    def login_field(self, parent, label, variable, show=None):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(10, 5))

        entry = ctk.CTkEntry(
            parent,
            textvariable=variable,
            height=43,
            corner_radius=10,
            border_color=BORDER,
            fg_color="#F8FAFD",
            text_color=TEXT,
            font=("Segoe UI", 12),
            show=show
        )

        entry.pack(fill="x")

    # =====================================
    # AUTHENTICATION
    # =====================================

    def auth(self, mode):

        user = self.e_user.get().strip()
        password = self.e_pass.get()

        if not user or not password:

            messagebox.showwarning(
                "ConnectX",
                "Please enter username and password."
            )

            return

        try:

            if not self.client.running:

                self.client.connect(
                    self.e_host.get(),
                    self.e_port.get()
                )

        except (OSError, ValueError) as error:

            messagebox.showerror(
                "Connection Error",
                str(error)
            )

            return

        getattr(self.client, mode)(user, password)

    # =====================================
    # MAIN CHAT SCREEN
    # =====================================

    def show_chat(self):

        self.clear_screen()

        self.root.title(
            f"ConnectX | {self.me}"
        )

        self.main = ctk.CTkFrame(
            self.root,
            fg_color=BG,
            corner_radius=0
        )

        self.main.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18
        )

        self.create_sidebar()
        self.create_chat_area()

        self.refresh_list()
        self.render()

    # =====================================
    # SIDEBAR
    # =====================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self.main,
            width=275,
            fg_color=WHITE,
            corner_radius=18,
            border_width=1,
            border_color=BORDER
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # Logo

        logo_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=WHITE
        )

        logo_frame.pack(
            fill="x",
            padx=20,
            pady=(23, 25)
        )

        ctk.CTkLabel(
            logo_frame,
            text="CX",
            width=42,
            height=42,
            corner_radius=12,
            fg_color=PRIMARY,
            text_color=WHITE,
            font=("Segoe UI", 17, "bold")
        ).pack(side="left")

        ctk.CTkLabel(
            logo_frame,
            text="ConnectX",
            font=("Segoe UI", 21, "bold"),
            text_color=NAVY
        ).pack(side="left", padx=10)

        # Account

        ctk.CTkLabel(
            self.sidebar,
            text="YOUR ACCOUNT",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=20)

        account = ctk.CTkFrame(
            self.sidebar,
            fg_color="#F4F7FD",
            corner_radius=12
        )

        account.pack(
            fill="x",
            padx=14,
            pady=(10, 25)
        )

        ctk.CTkLabel(
            account,
            text=self.me[:1].upper(),
            width=38,
            height=38,
            corner_radius=12,
            fg_color=LIGHT_BLUE,
            text_color=PRIMARY,
            font=("Segoe UI", 16, "bold")
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(
            account,
            text=self.me,
            font=("Segoe UI", 12, "bold"),
            text_color=TEXT
        ).pack(side="left")

        # Conversations

        ctk.CTkLabel(
            self.sidebar,
            text="CONVERSATIONS",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=20, pady=(0, 10))

        self.chat_list = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color=WHITE,
            corner_radius=0
        )

        self.chat_list.pack(
            fill="both",
            expand=True,
            padx=10
        )

        # Footer

        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color="#F7F9FD",
            corner_radius=12
        )

        footer.pack(
            fill="x",
            padx=14,
            pady=15
        )

        ctk.CTkLabel(
            footer,
            text="●  SERVER CONNECTED",
            font=("Segoe UI", 9, "bold"),
            text_color=GREEN
        ).pack(pady=12)

    # =====================================
    # CHAT AREA
    # =====================================

    def create_chat_area(self):

        self.right = ctk.CTkFrame(
            self.main,
            fg_color=BG,
            corner_radius=0
        )

        self.right.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(16, 0)
        )

        # Header

        header = ctk.CTkFrame(
            self.right,
            height=78,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        header_left = ctk.CTkFrame(
            header,
            fg_color=WHITE
        )

        header_left.pack(side="left", padx=20)

        self.chat_title = ctk.CTkLabel(
            header_left,
            text="Group Chat",
            font=("Segoe UI", 17, "bold"),
            text_color=NAVY
        )

        self.chat_title.pack(anchor="w")

        self.chat_subtitle = ctk.CTkLabel(
            header_left,
            text="Connect with everyone",
            font=("Segoe UI", 10),
            text_color=MUTED
        )

        self.chat_subtitle.pack(anchor="w", pady=(3, 0))

        self.connection_label = ctk.CTkLabel(
            header,
            text="● Connected",
            font=("Segoe UI", 10, "bold"),
            text_color=GREEN
        )

        self.connection_label.pack(
            side="right",
            padx=22
        )

        # Messages area

        self.messages = ctk.CTkScrollableFrame(
            self.right,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        self.messages.pack(
            fill="both",
            expand=True,
            pady=12
        )

        # Message composer

        composer = ctk.CTkFrame(
            self.right,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        composer.pack(fill="x")

        self.entry = ctk.CTkEntry(
            composer,
            placeholder_text="Write your message here...",
            height=48,
            corner_radius=12,
            fg_color="#F7F9FD",
            border_color=BORDER,
            text_color=TEXT,
            font=("Segoe UI", 12)
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(14, 8),
            pady=12
        )

        self.entry.bind(
            "<Return>",
            lambda event: self.send()
        )

        ctk.CTkButton(
            composer,
            text="Send  ➤",
            width=105,
            height=45,
            corner_radius=12,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 12, "bold"),
            command=self.send
        ).pack(
            side="right",
            padx=12,
            pady=12
        )

    # =====================================
    # CONVERSATION LIST
    # =====================================

    def refresh_list(self):

        for widget in self.chat_list.winfo_children():
            widget.destroy()

        self.items = [GROUP] + [
            user for user in self.users
            if user != self.me
        ]

        for item in self.items:

            is_group = item == GROUP

            name = "Group Chat" if is_group else item

            unread = self.unread.get(item, 0)

            selected = self.current == item

            color = LIGHT_BLUE if selected else WHITE

            button = ctk.CTkButton(
                self.chat_list,
                text=(
                    ("▦  " if is_group else "●  ")
                    + name
                    + (f"   ({unread})" if unread else "")
                ),
                anchor="w",
                height=46,
                corner_radius=10,
                fg_color=color,
                hover_color=LIGHT_BLUE,
                text_color=PRIMARY if selected else TEXT,
                font=("Segoe UI", 12, "bold" if selected else "normal"),
                command=lambda selected_item=item: self.select_chat(
                    selected_item
                )
            )

            button.pack(fill="x", pady=3)

    def select_chat(self, item):

        self.current = item

        self.unread.pop(item, None)

        self.refresh_list()
        self.render()

    # =====================================
    # MESSAGE DISPLAY
    # =====================================

    def render(self):

        if not hasattr(self, "messages"):
            return

        is_group = self.current == GROUP

        self.chat_title.configure(
            text="Group Chat" if is_group
            else f"Private Chat with {self.current}"
        )

        if is_group:

            self.chat_subtitle.configure(
                text=f"{len(self.users)} members currently online"
            )

        else:

            self.chat_subtitle.configure(
                text="Private conversation"
            )

        for widget in self.messages.winfo_children():
            widget.destroy()

        conversation = self.convs.get(self.current, [])

        if not conversation:

            ctk.CTkLabel(
                self.messages,
                text="Your conversation starts here.",
                text_color=MUTED,
                font=("Segoe UI", 13)
            ).pack(pady=35)

            return

        for line, tag in conversation:

            self.add_message_bubble(
                line,
                tag
            )

        self.messages._parent_canvas.yview_moveto(1.0)

    def add_message_bubble(self, line, tag):

        parts = line.split("\n", 1)

        heading = parts[0]

        body = parts[1] if len(parts) > 1 else ""

        if tag == "note":

            ctk.CTkLabel(
                self.messages,
                text=body,
                text_color=MUTED,
                font=("Segoe UI", 11, "italic")
            ).pack(pady=8)

            return

        is_me = tag == "me"

        row = ctk.CTkFrame(
            self.messages,
            fg_color=WHITE
        )

        row.pack(
            fill="x",
            padx=15,
            pady=7
        )

        bubble_color = "#EAF0FF" if is_me else "#F3F6FA"

        bubble = ctk.CTkFrame(
            row,
            fg_color=bubble_color,
            corner_radius=14
        )

        bubble.pack(
            side="right" if is_me else "left",
            padx=5
        )

        ctk.CTkLabel(
            bubble,
            text=heading,
            font=("Segoe UI", 10, "bold"),
            text_color=PRIMARY if is_me else TEXT
        ).pack(
            anchor="w",
            padx=13,
            pady=(9, 3)
        )

        ctk.CTkLabel(
            bubble,
            text=body,
            font=("Segoe UI", 12),
            text_color=TEXT,
            wraplength=470,
            justify="left"
        ).pack(
            anchor="w",
            padx=13,
            pady=(0, 10)
        )

    def add_line(self, conv, line, tag=""):

        self.convs.setdefault(conv, []).append(
            (line, tag)
        )

        if conv == self.current:

            self.render()

        else:

            self.unread[conv] = self.unread.get(conv, 0) + 1

            self.refresh_list()

            self.root.bell()

    # =====================================
    # SEND MESSAGE
    # =====================================

    def send(self):

        text = self.entry.get().strip()

        if not text:
            return

        if self.current == GROUP:

            self.client.send_group(text)

        else:

            self.client.send_private(
                self.current,
                text
            )

        self.entry.delete(0, "end")

    # =====================================
    # SERVER MESSAGES
    # =====================================

    def poll(self):

        while not self.q.empty():

            self.handle(self.q.get())

        self.root.after(100, self.poll)

    def line(self, message):

        sender = message["from"]
        time = message["time"]
        text = message["text"]

        tag = "me" if sender == self.me else "other"

        return (
            f"{sender}  •  {time}\n{text}",
            tag
        )

    def handle(self, message):

        message_type = message.get("type")

        if message_type == "login_result":

            if message["ok"]:

                self.me = message["username"]

                self.show_chat()

            else:

                messagebox.showerror(
                    "Login Failed",
                    message["error"]
                )

        elif message_type == "register_result":

            if message["ok"]:

                messagebox.showinfo(
                    "ConnectX",
                    "Account created successfully! You can login now."
                )

            else:

                messagebox.showerror(
                    "Registration",
                    message["error"]
                )

        elif message_type == "history":

            for item in message["messages"]:

                conv = (
                    GROUP
                    if item["to"] is None
                    else (
                        item["to"]
                        if item["from"] == self.me
                        else item["from"]
                    )
                )

                self.convs.setdefault(conv, []).append(
                    self.line(item)
                )

            self.render()

        elif message_type == "online_users":

            self.users = message["users"]

            self.refresh_list()

            if self.current == GROUP:
                self.render()

        elif message_type == "group_msg":

            self.add_line(
                GROUP,
                *self.line(message)
            )

        elif message_type == "private_msg":

            conv = (
                message["to"]
                if message["from"] == self.me
                else message["from"]
            )

            self.add_line(
                conv,
                *self.line(message)
            )

        elif message_type == "notification":

            self.add_line(
                GROUP,
                "* " + message["text"],
                "note"
            )

        elif message_type == "_disconnected":

            messagebox.showerror(
                "ConnectX",
                "Disconnected from server."
            )

            self.root.destroy()

    # =====================================
    # UTILITIES
    # =====================================

    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    def on_close(self):

        self.client.close()

        self.root.destroy()