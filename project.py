ui/app.py
----------
Root Tkinter window, sidebar navigation, and frame management
for the Hostel Room Allocation System.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys, os

from ui.dashboard import DashboardFrame
from ui.student_form import StudentFormFrame
from ui.room_view import RoomViewFrame
from ui.allocation_panel import AllocationPanel
from ui.analytics import AnalyticsFrame


# ── Colour palette ────────────────────────────────────────────────────────────
PALETTE = {
    "bg_dark":      "#0F1923",
    "bg_mid":       "#162230",
    "bg_card":      "#1E2D3D",
    "accent":       "#00C9A7",
    "accent2":      "#3A86FF",
    "danger":       "#FF6B6B",
    "warn":         "#FFD166",
    "text_primary": "#E8F4F8",
    "text_muted":   "#7A9BB5",
    "sidebar_w":    220,
}

NAV_ITEMS = [
    ("🏠  Dashboard",     "dashboard"),
    ("👤  Register Student", "students"),
    ("🛏️  Room Browser",   "rooms"),
    ("🔄  Allocation",    "allocation"),
    ("📊  Analytics",     "analytics"),
]


class HostelApp:
    """
    Top-level application controller.
    Manages frame lifecycle and sidebar navigation.
    """

    def __init__(self, root: tk.Tk, db):
        self.root = root
        self.db = db
        self._active_nav = tk.StringVar(value="dashboard")
        self._nav_buttons = {}

        self._configure_window()
        self._build_layout()
        self._register_frames()
        self.show_frame("dashboard")

    # ── Window setup ──────────────────────────────────────────────────────────

    def _configure_window(self):
        self.root.title("Hostel Room Allocation System")
        self.root.geometry("1200x750")
        self.root.minsize(960, 640)
        self.root.configure(bg=PALETTE["bg_dark"])

        # DPI-aware font scaling
        self.root.tk.call("tk", "scaling", 1.2)

        # Custom style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame",       background=PALETTE["bg_dark"])
        style.configure("Card.TFrame",  background=PALETTE["bg_card"])
        style.configure("TLabel",       background=PALETTE["bg_dark"],
                        foreground=PALETTE["text_primary"], font=("Segoe UI", 10))
        style.configure("TEntry",       fieldbackground=PALETTE["bg_mid"],
                        foreground=PALETTE["text_primary"],
                        insertcolor=PALETTE["accent"])
        style.configure("Accent.TButton",
                        background=PALETTE["accent"], foreground="#0F1923",
                        font=("Segoe UI", 10, "bold"), padding=8)
        style.map("Accent.TButton",
                  background=[("active", "#00A88D")])
        style.configure("TCombobox",
                        fieldbackground=PALETTE["bg_mid"],
                        background=PALETTE["bg_mid"],
                        foreground=PALETTE["text_primary"])
        style.configure("Treeview",
                        background=PALETTE["bg_card"],
                        foreground=PALETTE["text_primary"],
                        rowheight=28,
                        fieldbackground=PALETTE["bg_card"])
        style.configure("Treeview.Heading",
                        background=PALETTE["bg_mid"],
                        foreground=PALETTE["accent"],
                        font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", PALETTE["accent2"])])

    # ── Layout ───────────────────────────────────────────────────────────────

    def _build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=PALETTE["bg_mid"],
                                width=PALETTE["sidebar_w"])
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Brand header
        brand = tk.Frame(self.sidebar, bg=PALETTE["bg_mid"], pady=20)
        brand.pack(fill=tk.X)
        tk.Label(brand, text="🏨", font=("Segoe UI", 28), bg=PALETTE["bg_mid"],
                 fg=PALETTE["accent"]).pack()
        tk.Label(brand, text="HostelMS", font=("Segoe UI", 13, "bold"),
                 bg=PALETTE["bg_mid"], fg=PALETTE["text_primary"]).pack()
        tk.Label(brand, text="Room Allocation System",
                 font=("Segoe UI", 7), bg=PALETTE["bg_mid"],
                 fg=PALETTE["text_muted"]).pack()

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=16, pady=8)

        # Nav buttons
        nav_frame = tk.Frame(self.sidebar, bg=PALETTE["bg_mid"])
        nav_frame.pack(fill=tk.BOTH, expand=True)

        for label, key in NAV_ITEMS:
            btn = tk.Button(
                nav_frame,
                text=label,
                anchor="w",
                padx=18,
                font=("Segoe UI", 10),
                bg=PALETTE["bg_mid"],
                fg=PALETTE["text_primary"],
                activebackground=PALETTE["bg_card"],
                activeforeground=PALETTE["accent"],
                relief=tk.FLAT,
                cursor="hand2",
                command=lambda k=key: self.show_frame(k),
            )
            btn.pack(fill=tk.X, ipady=10)
            self._nav_buttons[key] = btn

        # Quit button at bottom
        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=16, pady=4)
        tk.Button(
            self.sidebar,
            text="⏻  Quit",
            anchor="w", padx=18,
            font=("Segoe UI", 10),
            bg=PALETTE["bg_mid"],
            fg=PALETTE["danger"],
            activebackground=PALETTE["bg_card"],
            activeforeground=PALETTE["danger"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self._quit,
        ).pack(fill=tk.X, ipady=8, pady=(0, 10))

        # Main content area
        self.content = tk.Frame(self.root, bg=PALETTE["bg_dark"])
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _register_frames(self):
        self._frames = {}
        frame_classes = {
            "dashboard":  DashboardFrame,
            "students":   StudentFormFrame,
            "rooms":      RoomViewFrame,
            "allocation": AllocationPanel,
            "analytics":  AnalyticsFrame,
        }
        for key, cls in frame_classes.items():
            frame = cls(self.content, self.db, self, PALETTE)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._frames[key] = frame

    def show_frame(self, key: str):
        """Raise a frame to the top and update nav highlight."""
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.config(bg=PALETTE["bg_card"], fg=PALETTE["accent"],
                           font=("Segoe UI", 10, "bold"))
            else:
                btn.config(bg=PALETTE["bg_mid"], fg=PALETTE["text_primary"],
                           font=("Segoe UI", 10))

        frame = self._frames.get(key)
        if frame:
            frame.tkraise()
            if hasattr(frame, "refresh"):
                frame.refresh()

        self._active_nav.set(key)

    def _quit(self):
        if messagebox.askyesno("Exit", "Exit the application?"):
            self.db.close()
            self.root.destroy()
