import tkinter as tk
from tkinter import messagebox
import db_connection as db
import guest as guest_module
import staff as staff_module

# ── Palette ───────────────────────────────────────────────────────────────────
BG          = "#0d0d1a"
HEADER_TOP  = "#1a0533"
HEADER_BOT  = "#0d1a4a"
CARD_BG     = "#12122a"
ENTRY_BG    = "#1e1e3f"
BORDER      = "#3a3a6e"

GOLD        = "#FFD700"
PINK        = "#FF4FA3"
CYAN        = "#00E5FF"
PURPLE      = "#B44FFF"
GREEN       = "#39FF14"
RED         = "#FF4444"
WHITE       = "#FFFFFF"
MUTED       = "#9090B0"

FONT_HERO   = ("Segoe UI", 28, "bold")
FONT_SUB    = ("Segoe UI", 11)
FONT_LABEL  = ("Segoe UI", 10)
FONT_BTN    = ("Segoe UI", 12, "bold")
FONT_SMALL  = ("Segoe UI", 9)

STAFF_PIN   = "staff123"


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel Aurora")
        self.geometry("520x660")
        self.resizable(False, False)
        self.configure(bg=BG)

        try:
            db.initialize_database()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            self.destroy()
            return

        self.mode = tk.StringVar(value="guest")
        self._build()

    # ── Animated gradient header ──────────────────────────────────────────────
    def _build(self):
        self._hue = 0

        self.canvas = tk.Canvas(self, width=520, height=110, bd=0,
                                highlightthickness=0)
        self.canvas.pack(fill="x")
        self._draw_header()

        # Role toggle bar
        role_bar = tk.Frame(self, bg=CARD_BG, pady=10)
        role_bar.pack(fill="x")
        tk.Label(role_bar, text="Sign in as:", font=FONT_SMALL,
                 fg=MUTED, bg=CARD_BG).pack(side="left", padx=18)

        for text, val, color in [("🧳  Hotel Guest", "guest", CYAN),
                                  ("🏨  Staff Member", "staff", PINK)]:
            rb = tk.Radiobutton(role_bar, text=text, variable=self.mode, value=val,
                                font=FONT_SUB, fg=color, bg=CARD_BG,
                                selectcolor=ENTRY_BG, activebackground=CARD_BG,
                                activeforeground=WHITE,
                                command=self._refresh_form)
            rb.pack(side="left", padx=14)

        # Separator
        tk.Canvas(self, bg=PURPLE, height=2, bd=0,
                  highlightthickness=0).pack(fill="x")

        self.form_area = tk.Frame(self, bg=BG)
        self.form_area.pack(fill="both", expand=True, padx=44, pady=8)
        self._refresh_form()
        self._animate_header()

    def _draw_header(self):
        self.canvas.delete("all")
        # gradient bands
        colors = ["#1a0045", "#250060", "#12006e", "#0a1a8a",
                  "#051a6e", "#030d4a", "#020830"]
        h = 110
        bh = h // len(colors)
        for i, c in enumerate(colors):
            self.canvas.create_rectangle(0, i*bh, 520, (i+1)*bh+2,
                                         fill=c, outline="")
        # glowing stars
        import random, math
        random.seed(42)
        for _ in range(28):
            x = random.randint(10, 510)
            y = random.randint(5, 105)
            r = random.choice([1, 1, 1, 2])
            col = random.choice([GOLD, CYAN, WHITE, PURPLE])
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=col, outline="")

        # title with shadow
        self.canvas.create_text(262, 47, text="✦  Hotel Aurora  ✦",
                                font=("Segoe UI", 26, "bold"), fill="#330066")
        self.canvas.create_text(260, 45, text="✦  Hotel Aurora  ✦",
                                font=("Segoe UI", 26, "bold"), fill=GOLD)
        self.canvas.create_text(260, 78, text="Premium Hotel Management System",
                                font=("Segoe UI", 10), fill=CYAN)

    def _animate_header(self):
        # pulse the gold title slightly — subtle flicker
        self._hue += 1
        if self._hue % 30 == 0:
            self._draw_header()
        self.after(100, self._animate_header)

    def _refresh_form(self):
        for w in self.form_area.winfo_children():
            w.destroy()
        self._build_login_panel()

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _section(self, parent, title, color):
        tk.Label(parent, text=title, font=("Segoe UI", 13, "bold"),
                 fg=color, bg=BG).pack(anchor="w", pady=(14, 6))

    def _entry_field(self, parent, label, secret=False):
        tk.Label(parent, text=label, font=FONT_LABEL, fg=MUTED,
                 bg=BG, anchor="w").pack(fill="x")
        var = tk.StringVar()
        e = tk.Entry(parent, textvariable=var, font=FONT_LABEL,
                     bg=ENTRY_BG, fg=WHITE, insertbackground=CYAN,
                     relief="flat", bd=0, highlightthickness=2,
                     highlightbackground=BORDER, highlightcolor=PURPLE,
                     show="•" if secret else "")
        e.pack(fill="x", ipady=7, pady=(2, 10))
        return var

    def _glow_button(self, parent, text, cmd, color=PINK):
        btn = tk.Button(parent, text=text, font=FONT_BTN,
                        bg=color, fg=WHITE, relief="flat",
                        activebackground=WHITE, activeforeground=BG,
                        cursor="hand2", pady=11, command=cmd)
        btn.pack(fill="x", pady=8)
        btn.bind("<Enter>", lambda e: btn.config(bg=WHITE, fg=color))
        btn.bind("<Leave>", lambda e: btn.config(bg=color, fg=WHITE))
        return btn

    # ── Login panel ───────────────────────────────────────────────────────────
    def _build_login_panel(self):
        f = self.form_area
        mode = self.mode.get()

        self._section(f, "🔐  Login", CYAN if mode == "guest" else PINK)

        if mode == "guest":
            self.ev = self._entry_field(f, "Email Address")
            self.pv = self._entry_field(f, "Password", secret=True)
        else:
            self.pv = self._entry_field(f, "Staff PIN", secret=True)

        self.status = tk.Label(f, text="", font=FONT_SMALL, bg=BG)
        self.status.pack(anchor="w")

        color = CYAN if mode == "guest" else PINK
        self._glow_button(f, "Login  →", self._do_login, color)

        if mode == "guest":
            sep = tk.Frame(f, bg=BORDER, height=1)
            sep.pack(fill="x", pady=10)
            tk.Label(f, text="New here?", font=FONT_SMALL,
                     fg=MUTED, bg=BG).pack()
            tk.Button(f, text="✨  Create Account", font=FONT_SMALL,
                      fg=GOLD, bg=BG, bd=0, cursor="hand2",
                      activeforeground=WHITE, activebackground=BG,
                      command=self._build_register_panel).pack(pady=4)

    def _do_login(self):
        if self.mode.get() == "staff":
            if self.pv.get() == STAFF_PIN:
                staff_module.StaffApp(self)
            else:
                self.status.config(text="✗  Incorrect PIN.", fg=RED)
            return
        email = self.ev.get().strip()
        pw    = self.pv.get()
        if not email or not pw:
            self.status.config(text="✗  Please fill all fields.", fg=RED); return
        conn = db.get_connection()
        cur  = conn.cursor()
        cur.execute("SELECT guest_id, password FROM guests WHERE email=%s", (email,))
        row  = cur.fetchone(); conn.close()
        if not row or row[1] != pw:
            self.status.config(text="✗  Invalid email or password.", fg=RED)
        else:
            self.status.config(text="✓  Welcome back!", fg=GREEN)
            guest_module.GuestApp(self, row[0])

    # ── Register panel ────────────────────────────────────────────────────────
    def _build_register_panel(self):
        for w in self.form_area.winfo_children():
            w.destroy()
        f = self.form_area
        self._section(f, "✨  Create Account", GOLD)

        nv = self._entry_field(f, "Full Name")
        ev = self._entry_field(f, "Email Address")
        phv= self._entry_field(f, "Phone (optional)")
        pv = self._entry_field(f, "Password", secret=True)

        st = tk.Label(f, text="", font=FONT_SMALL, bg=BG)
        st.pack(anchor="w")

        def register():
            name, email, ph, pw = (nv.get().strip(), ev.get().strip(),
                                   phv.get().strip(), pv.get())
            if not name or not email or not pw:
                st.config(text="✗  Name, email & password required.", fg=RED); return
            conn = db.get_connection(); cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO guests (name,email,phone,password) VALUES(%s,%s,%s,%s)",
                    (name, email, ph or None, pw))
                conn.commit()
                st.config(text="✓  Account created! Please log in.", fg=GREEN)
                self.after(1200, self._build_login_panel)
            except Exception as e:
                conn.rollback()
                st.config(text="✗  Email already registered." if "Duplicate" in str(e)
                          else f"✗  {e}", fg=RED)
            finally: conn.close()

        self._glow_button(f, "Register  →", register, GOLD)
        tk.Button(f, text="← Back to login", font=FONT_SMALL,
                  fg=MUTED, bg=BG, bd=0, cursor="hand2",
                  activeforeground=WHITE, activebackground=BG,
                  command=self._build_login_panel).pack()


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()