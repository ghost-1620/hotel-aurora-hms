import tkinter as tk
from tkinter import ttk, messagebox
import db_connection as db

# ── Palette ───────────────────────────────────────────────────────────────────
BG         = "#0d0d1a"
SIDEBAR    = "#100820"
CARD       = "#13132b"
ENTRY_BG   = "#1e1e3f"
BORDER     = "#3a3a6e"

GOLD       = "#FFD700"
PINK       = "#FF4FA3"
CYAN       = "#00E5FF"
PURPLE     = "#B44FFF"
TEAL       = "#00C9A7"
AMBER      = "#FFAA00"
GREEN      = "#39FF14"
RED        = "#FF4444"
WHITE      = "#FFFFFF"
MUTED      = "#8888AA"

FONT_TITLE  = ("Segoe UI", 19, "bold")
FONT_HEAD   = ("Segoe UI", 11, "bold")
FONT_BODY   = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)

NAV_ITEMS = [
    ("📋", "My Bookings",    "my_bookings",    CYAN),
    ("➕", "New Booking",    "new_booking",    GREEN),
    ("✏️", "Edit Booking",   "edit_booking",   AMBER),
    ("🗑️", "Cancel Booking", "cancel_booking", RED),
    ("🛏️", "Browse Rooms",   "browse_rooms",   PURPLE),
]


class GuestApp(tk.Toplevel):
    def __init__(self, master, guest_id):
        super().__init__(master)
        self.guest_id = guest_id
        self.title("Guest Concierge Hub — Hotel Aurora")
        self.geometry("1060x700")
        self.configure(bg=BG)
        self.resizable(True, True)
        self._build()
        self._show("my_bookings")

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        self._build_header()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        self._build_sidebar(body)

        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.active = None

    def _build_header(self):
        hdr = tk.Canvas(self, height=64, bg="#0a001a",
                        highlightthickness=0)
        hdr.pack(fill="x")
        # gradient strips
        strips = ["#0a001a","#110033","#160040","#0e0030","#080020"]
        sw = 1060 // len(strips)
        for i, c in enumerate(strips):
            hdr.create_rectangle(i*sw, 0, (i+1)*sw+4, 64, fill=c, outline="")

        conn = db.get_connection(); cur = conn.cursor()
        cur.execute("SELECT name FROM guests WHERE guest_id=%s", (self.guest_id,))
        row = cur.fetchone(); conn.close()
        name = row[0] if row else "Guest"

        hdr.create_text(26, 32, text="✦", font=("Segoe UI",18,"bold"),
                        fill=GOLD, anchor="w")
        hdr.create_text(52, 32, text="Hotel Aurora  |  Guest Portal",
                        font=("Segoe UI",15,"bold"), fill=WHITE, anchor="w")
        hdr.create_text(1040, 32, text=f"👤  {name}",
                        font=FONT_BODY, fill=CYAN, anchor="e")

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=SIDEBAR, width=195)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        tk.Label(sb, text="NAVIGATION", font=("Segoe UI",7,"bold"),
                 fg=MUTED, bg=SIDEBAR).pack(pady=(18,6), padx=16, anchor="w")

        self.nav_btns = {}
        for icon, label, key, color in NAV_ITEMS:
            f = tk.Frame(sb, bg=SIDEBAR, cursor="hand2")
            f.pack(fill="x", pady=1)

            indicator = tk.Frame(f, bg=SIDEBAR, width=4)
            indicator.pack(side="left", fill="y")

            inner = tk.Frame(f, bg=SIDEBAR, pady=9, padx=12)
            inner.pack(side="left", fill="x", expand=True)

            ico_lbl = tk.Label(inner, text=icon, font=("Segoe UI",13),
                               fg=color, bg=SIDEBAR)
            ico_lbl.pack(side="left")
            txt_lbl = tk.Label(inner, text=f"  {label}", font=FONT_BODY,
                               fg=WHITE, bg=SIDEBAR)
            txt_lbl.pack(side="left")

            self.nav_btns[key] = (f, indicator, ico_lbl, txt_lbl, color)

            for widget in [f, inner, ico_lbl, txt_lbl]:
                widget.bind("<Button-1>", lambda e, k=key: self._show(k))
                widget.bind("<Enter>",    lambda e, ind=indicator, c=color: ind.config(bg=c))
                widget.bind("<Leave>",    lambda e, ind=indicator, k2=key:
                            ind.config(bg=GOLD if self._active_key==k2 else SIDEBAR))

        # bottom logout hint
        tk.Label(sb, text="─────────────────", fg=BORDER,
                 bg=SIDEBAR, font=FONT_SMALL).pack(pady=(20,4))
        tk.Label(sb, text="Close window to logout", font=("Segoe UI",8),
                 fg=MUTED, bg=SIDEBAR).pack()

    # ── Navigation ────────────────────────────────────────────────────────────
    def _active_key(self): return getattr(self, "_cur_key", None)

    def _show(self, key):
        self._cur_key = key
        if self.active:
            self.active.destroy()
        # update sidebar highlight
        for k, (f, ind, ico, txt, color) in self.nav_btns.items():
            active = (k == key)
            ind.config(bg=color if active else SIDEBAR)
            txt.config(fg=GOLD if active else WHITE,
                       font=("Segoe UI",10,"bold") if active else FONT_BODY)
            f.config(bg=CARD if active else SIDEBAR)
            ico.config(bg=CARD if active else SIDEBAR)
            txt.config(bg=CARD if active else SIDEBAR)
            for w in f.winfo_children():
                if isinstance(w, tk.Frame):
                    w.config(bg=CARD if active else SIDEBAR)
                    for ww in w.winfo_children():
                        ww.config(bg=CARD if active else SIDEBAR)

        builders = {
            "my_bookings":    self._frame_my_bookings,
            "new_booking":    self._frame_new_booking,
            "edit_booking":   self._frame_edit_booking,
            "cancel_booking": self._frame_cancel_booking,
            "browse_rooms":   self._frame_browse_rooms,
        }
        self.active = builders[key]()
        self.active.pack(fill="both", expand=True, padx=24, pady=20)

    # ── Widget helpers ────────────────────────────────────────────────────────
    def _page_title(self, parent, text, color):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=(0,14))
        tk.Frame(row, bg=color, width=5).pack(side="left", fill="y", padx=(0,10))
        tk.Label(row, text=text, font=FONT_TITLE, fg=color, bg=BG).pack(side="left")

    def _make_table(self, parent, cols, widths=None):
        frame = tk.Frame(parent, bg=BG)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("G.Treeview", background=CARD, foreground=WHITE,
                        fieldbackground=CARD, rowheight=30, font=FONT_SMALL)
        style.configure("G.Treeview.Heading", background="#1e0040",
                        foreground=CYAN, font=("Segoe UI",9,"bold"), relief="flat")
        style.map("G.Treeview", background=[("selected","#3a006e")],
                  foreground=[("selected",WHITE)])
        tv = ttk.Treeview(frame, columns=cols, show="headings", style="G.Treeview")
        for i, c in enumerate(cols):
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=(widths[i] if widths else 120))
        sb = ttk.Scrollbar(frame, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tv

    def _field(self, parent, label, color, row):
        tk.Label(parent, text=label, font=FONT_SMALL, fg=color,
                 bg=BG, anchor="w").grid(row=row, column=0, sticky="w",
                                          padx=6, pady=6)
        var = tk.StringVar()
        e = tk.Entry(parent, textvariable=var, font=FONT_BODY,
                     bg=ENTRY_BG, fg=WHITE, insertbackground=color,
                     relief="flat", bd=0, highlightthickness=2,
                     highlightbackground=BORDER, highlightcolor=color, width=22)
        e.grid(row=row, column=1, padx=6, pady=6)
        return var

    def _action_btn(self, parent, text, cmd, color=PINK):
        btn = tk.Button(parent, text=text, font=FONT_HEAD,
                        bg=color, fg=WHITE, relief="flat",
                        padx=22, pady=10, cursor="hand2", command=cmd)
        btn.pack(pady=14, anchor="w")
        btn.bind("<Enter>", lambda e: btn.config(bg=WHITE, fg=color))
        btn.bind("<Leave>", lambda e: btn.config(bg=color, fg=WHITE))

    def _status_label(self, parent):
        lbl = tk.Label(parent, text="", font=FONT_SMALL, bg=BG)
        lbl.pack(anchor="w", padx=6)
        return lbl

    # ── My Bookings ───────────────────────────────────────────────────────────
    def _frame_my_bookings(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "My Bookings", CYAN)

        cols   = ("Booking ID","Room","Type","Check-In","Check-Out","Nights","Bill ($)")
        widths = [90, 80, 90, 110, 110, 70, 100]
        tf, tv = self._make_table(f, cols, widths)
        tf.pack(fill="both", expand=True)

        def load():
            for r in tv.get_children(): tv.delete(r)
            conn = db.get_connection(); cur = conn.cursor()
            cur.execute("""
                SELECT b.booking_id, r.room_number, r.room_type,
                       b.check_in, b.check_out, b.stay_nights, b.total_bill
                FROM bookings b JOIN rooms r ON b.room_id=r.room_id
                WHERE b.guest_id=%s ORDER BY b.check_in DESC
            """, (self.guest_id,))
            for row in cur.fetchall():
                tv.insert("","end", values=row)
            conn.close()

        btn_row = tk.Frame(f, bg=BG)
        btn_row.pack(fill="x", pady=(8,0))
        tk.Button(btn_row, text="⟳  Refresh", font=FONT_SMALL,
                  bg=CYAN, fg=BG, relief="flat", padx=12, pady=4,
                  cursor="hand2", command=load).pack(side="right")
        load()
        return f

    # ── New Booking ───────────────────────────────────────────────────────────
    def _frame_new_booking(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "New Booking", GREEN)

        card = tk.Frame(f, bg=CARD, padx=24, pady=20)
        card.pack(anchor="w")
        form = tk.Frame(card, bg=CARD)
        form.pack()

        rv  = self._field(form, "Room Number:",             GREEN, 0)
        civ = self._field(form, "Check-In  (YYYY-MM-DD):",  GREEN, 1)
        cov = self._field(form, "Check-Out (YYYY-MM-DD):",  GREEN, 2)

        st = tk.Label(card, text="", font=FONT_SMALL, bg=CARD)
        st.pack(anchor="w", pady=(6,0))

        def submit():
            conn = db.get_connection(); cur = conn.cursor()
            try:
                cur.execute("SELECT room_id,status FROM rooms WHERE room_number=%s",
                            (rv.get().strip(),))
                row = cur.fetchone()
                if not row:   st.config(text="✗  Room not found.", fg=RED); return
                if row[1]=="Occupied": st.config(text="✗  Room is occupied.", fg=RED); return
                cur.execute("""INSERT INTO bookings(guest_id,room_id,check_in,check_out)
                               VALUES(%s,%s,%s,%s)""",
                            (self.guest_id, row[0], civ.get(), cov.get()))
                conn.commit(); st.config(text="✓  Booking confirmed!", fg=GREEN)
            except Exception as e:
                conn.rollback(); st.config(text=f"✗  {e}", fg=RED)
            finally: conn.close()

        self._action_btn(card, "✔  Confirm Booking", submit, GREEN)
        return f

    # ── Edit Booking ──────────────────────────────────────────────────────────
    def _frame_edit_booking(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "Edit Booking", AMBER)

        card = tk.Frame(f, bg=CARD, padx=24, pady=20)
        card.pack(anchor="w")
        form = tk.Frame(card, bg=CARD)
        form.pack()

        bv  = self._field(form, "Booking ID:",              AMBER, 0)
        civ = self._field(form, "New Check-In  (YYYY-MM-DD):", AMBER, 1)
        cov = self._field(form, "New Check-Out (YYYY-MM-DD):", AMBER, 2)

        st = tk.Label(card, text="", font=FONT_SMALL, bg=CARD)
        st.pack(anchor="w", pady=(6,0))

        def update():
            conn = db.get_connection(); cur = conn.cursor()
            try:
                cur.execute("""UPDATE bookings SET check_in=%s,check_out=%s
                               WHERE booking_id=%s AND guest_id=%s""",
                            (civ.get(), cov.get(), bv.get(), self.guest_id))
                if cur.rowcount==0: st.config(text="✗  Booking not found.", fg=RED)
                else: conn.commit(); st.config(text="✓  Booking updated!", fg=GREEN)
            except Exception as e:
                conn.rollback(); st.config(text=f"✗  {e}", fg=RED)
            finally: conn.close()

        self._action_btn(card, "✎  Update Booking", update, AMBER)
        return f

    # ── Cancel Booking ────────────────────────────────────────────────────────
    def _frame_cancel_booking(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "Cancel Booking", RED)

        card = tk.Frame(f, bg=CARD, padx=24, pady=20)
        card.pack(anchor="w")
        form = tk.Frame(card, bg=CARD)
        form.pack()

        bv = self._field(form, "Booking ID to Cancel:", RED, 0)

        st = tk.Label(card, text="", font=FONT_SMALL, bg=CARD)
        st.pack(anchor="w", pady=(6,0))

        def cancel():
            if not messagebox.askyesno("Confirm", "Cancel this booking permanently?"): return
            conn = db.get_connection(); cur = conn.cursor()
            try:
                cur.execute("DELETE FROM bookings WHERE booking_id=%s AND guest_id=%s",
                            (bv.get(), self.guest_id))
                if cur.rowcount==0: st.config(text="✗  Not found or not yours.", fg=RED)
                else: conn.commit(); st.config(text="✓  Booking cancelled. Room freed.", fg=GREEN)
            except Exception as e:
                conn.rollback(); st.config(text=f"✗  {e}", fg=RED)
            finally: conn.close()

        self._action_btn(card, "🗑  Cancel Booking", cancel, RED)
        return f

    # ── Browse Rooms ──────────────────────────────────────────────────────────
    def _frame_browse_rooms(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "Browse Rooms", PURPLE)

        # legend
        leg = tk.Frame(f, bg=BG)
        leg.pack(anchor="w", pady=(0,8))
        for col, txt in [(GREEN,"Available"), (RED,"Occupied")]:
            tk.Frame(leg, bg=col, width=14, height=14).pack(side="left", padx=(0,4))
            tk.Label(leg, text=txt, font=FONT_SMALL, fg=col, bg=BG).pack(side="left", padx=(0,16))

        cols   = ("Room No.","Type","Price / Night ($)","Status")
        widths = [100, 110, 150, 110]
        tf, tv = self._make_table(f, cols, widths)
        tf.pack(fill="both", expand=True)

        conn = db.get_connection(); cur = conn.cursor()
        cur.execute("SELECT room_number,room_type,price_per_night,status FROM rooms ORDER BY room_number")
        for row in cur.fetchall():
            tv.insert("","end", values=row,
                      tags=("avail" if row[3]=="Available" else "occ",))
        tv.tag_configure("avail", foreground=GREEN)
        tv.tag_configure("occ",   foreground=RED)
        conn.close()
        return f