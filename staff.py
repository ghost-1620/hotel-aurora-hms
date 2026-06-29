import tkinter as tk
from tkinter import ttk, messagebox
import db_connection as db

# ── Palette ───────────────────────────────────────────────────────────────────
BG        = "#0a0a18"
SIDEBAR   = "#0e0e22"
CARD      = "#13132b"
ENTRY_BG  = "#1e1e3f"
BORDER    = "#3a3a6e"

GOLD      = "#FFD700"
PINK      = "#FF4FA3"
CYAN      = "#00E5FF"
PURPLE    = "#B44FFF"
TEAL      = "#00C9A7"
AMBER     = "#FFAA00"
GREEN     = "#39FF14"
RED       = "#FF4444"
WHITE     = "#FFFFFF"
MUTED     = "#8888AA"
BLUE      = "#4F9FFF"

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_HEAD  = ("Segoe UI", 11, "bold")
FONT_BODY  = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)

DEPARTMENTS = ["Front Desk","Housekeeping","Food & Beverage","Maintenance","Security"]
SHIFT_STATES = ["On Time","Late","On Leave"]

# per-dept accent colours
DEPT_COLOR = {
    "Front Desk":      CYAN,
    "Housekeeping":    TEAL,
    "Food & Beverage": AMBER,
    "Maintenance":     BLUE,
    "Security":        RED,
}

NAV_ITEMS = [
    ("📊", "Overview",      "overview",  GOLD),
    ("🛏️", "Room Grid",     "rooms",     PURPLE),
    ("📋", "All Bookings",  "bookings",  PINK),
]
for d in DEPARTMENTS:
    NAV_ITEMS.append(("👥", d, d, DEPT_COLOR[d]))


class StaffApp(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Front Office Workspace — Hotel Aurora")
        self.geometry("1180x720")
        self.configure(bg=BG)
        self.resizable(True, True)
        self._build()
        self._show("overview")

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
        hdr = tk.Canvas(self, height=66, bg="#000010", highlightthickness=0)
        hdr.pack(fill="x")
        # colour band
        colors = ["#000010","#050020","#0a0030","#080028","#040018"]
        w = 1180 // len(colors)
        for i, c in enumerate(colors):
            hdr.create_rectangle(i*w, 0, (i+1)*w+4, 66, fill=c, outline="")
        # accent line
        hdr.create_rectangle(0, 63, 1180, 66, fill=GOLD, outline="")

        hdr.create_text(28, 33, text="✦", font=("Segoe UI",18,"bold"),
                        fill=GOLD, anchor="w")
        hdr.create_text(56, 33, text="Hotel Aurora  |  Staff Operations Centre",
                        font=("Segoe UI",14,"bold"), fill=WHITE, anchor="w")
        hdr.create_text(1155, 33, text="🏨  Front Desk Officer",
                        font=FONT_BODY, fill=PINK, anchor="e")

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=SIDEBAR, width=210)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        tk.Label(sb, text="MAIN", font=("Segoe UI",7,"bold"),
                 fg=MUTED, bg=SIDEBAR).pack(pady=(16,4), padx=16, anchor="w")

        self.nav_btns = {}
        sep_added = False
        for icon, label, key, color in NAV_ITEMS:
            if not sep_added and key in DEPARTMENTS:
                tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=12, pady=6)
                tk.Label(sb, text="DEPARTMENTS", font=("Segoe UI",7,"bold"),
                         fg=MUTED, bg=SIDEBAR).pack(padx=16, anchor="w", pady=(0,4))
                sep_added = True

            row = tk.Frame(sb, bg=SIDEBAR, cursor="hand2")
            row.pack(fill="x", pady=1)
            ind = tk.Frame(row, bg=SIDEBAR, width=4)
            ind.pack(side="left", fill="y")
            inner = tk.Frame(row, bg=SIDEBAR, pady=8, padx=10)
            inner.pack(side="left", fill="x", expand=True)
            il = tk.Label(inner, text=icon, font=("Segoe UI",12),
                          fg=color, bg=SIDEBAR)
            il.pack(side="left")
            tl = tk.Label(inner, text=f"  {label}", font=FONT_BODY,
                          fg=WHITE, bg=SIDEBAR)
            tl.pack(side="left")
            self.nav_btns[key] = (row, ind, il, tl, color)
            for w in [row, inner, il, tl]:
                w.bind("<Button-1>", lambda e, k=key: self._show(k))
                w.bind("<Enter>",    lambda e, i=ind, c=color: i.config(bg=c))
                w.bind("<Leave>",    lambda e, i=ind, k2=key:
                       i.config(bg=GOLD if getattr(self,"_cur",None)==k2 else SIDEBAR))

    # ── Navigation ────────────────────────────────────────────────────────────
    def _show(self, key):
        self._cur = key
        if self.active: self.active.destroy()
        for k, (row, ind, il, tl, color) in self.nav_btns.items():
            on = (k == key)
            ind.config(bg=color if on else SIDEBAR)
            tl.config(fg=GOLD if on else WHITE,
                      font=("Segoe UI",10,"bold") if on else FONT_BODY)
            for w in [row, il, tl]:
                w.config(bg=CARD if on else SIDEBAR)
            for w in row.winfo_children():
                w.config(bg=CARD if on else SIDEBAR)
                for ww in w.winfo_children():
                    ww.config(bg=CARD if on else SIDEBAR)

        builders = {
            "overview": self._frame_overview,
            "rooms":    self._frame_rooms,
            "bookings": self._frame_bookings,
        }
        for d in DEPARTMENTS:
            builders[d] = lambda dept=d: self._frame_department(dept)

        self.active = builders[key]()
        self.active.pack(fill="both", expand=True, padx=24, pady=20)

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _page_title(self, parent, text, color):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=(0,16))
        tk.Frame(row, bg=color, width=5).pack(side="left", fill="y", padx=(0,10))
        tk.Label(row, text=text, font=FONT_TITLE, fg=color, bg=BG).pack(side="left")

    def _make_table(self, parent, cols, widths=None):
        frame = tk.Frame(parent, bg=BG)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("ST.Treeview", background=CARD, foreground=WHITE,
                        fieldbackground=CARD, rowheight=30, font=FONT_SMALL)
        style.configure("ST.Treeview.Heading", background="#0e0035",
                        foreground=GOLD, font=("Segoe UI",9,"bold"), relief="flat")
        style.map("ST.Treeview", background=[("selected","#2a005e")],
                  foreground=[("selected",WHITE)])
        tv = ttk.Treeview(frame, columns=cols, show="headings", style="ST.Treeview")
        for i, c in enumerate(cols):
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=(widths[i] if widths else 130))
        sb = ttk.Scrollbar(frame, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tv

    # ── Overview ──────────────────────────────────────────────────────────────
    def _frame_overview(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "Operations Overview", GOLD)

        conn = db.get_connection(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM rooms WHERE status='Available'"); avail = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM rooms WHERE status='Occupied'");  occ   = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM bookings");                       tot_b = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM guests");                         tot_g = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(total_bill),0) FROM bookings");    rev   = cur.fetchone()[0]
        conn.close()

        stats = [
            ("🛏️",  "Available Rooms",   avail,                   GREEN,  "#001a00"),
            ("🔴",  "Occupied Rooms",    occ,                     RED,    "#1a0000"),
            ("📋",  "Total Bookings",    tot_b,                   CYAN,   "#001a1a"),
            ("👥",  "Registered Guests", tot_g,                   PURPLE, "#0d001a"),
            ("💰",  "Revenue (PKR)",     f"{float(rev):,.0f}",    GOLD,   "#1a1400"),
        ]

        cards_row = tk.Frame(f, bg=BG)
        cards_row.pack(fill="x", pady=8)
        for icon, label, val, color, bg2 in stats:
            card = tk.Frame(cards_row, bg=bg2, padx=18, pady=16,
                            highlightthickness=1, highlightbackground=color)
            card.pack(side="left", padx=6, expand=True, fill="x")
            tk.Label(card, text=icon, font=("Segoe UI",20),
                     fg=color, bg=bg2).pack()
            tk.Label(card, text=str(val), font=("Segoe UI",22,"bold"),
                     fg=color, bg=bg2).pack()
            tk.Label(card, text=label, font=FONT_SMALL,
                     fg=MUTED, bg=bg2).pack()

        # quick staff shift summary
        tk.Frame(f, bg=BORDER, height=1).pack(fill="x", pady=16)
        tk.Label(f, text="Shift Status Summary", font=FONT_HEAD,
                 fg=WHITE, bg=BG).pack(anchor="w", pady=(0,8))

        shift_row = tk.Frame(f, bg=BG)
        shift_row.pack(fill="x")
        conn = db.get_connection(); cur = conn.cursor()
        for status, color in [("On Time", GREEN), ("Late", AMBER), ("On Leave", RED)]:
            cur.execute("SELECT COUNT(*) FROM staff WHERE shift_status=%s", (status,))
            count = cur.fetchone()[0]
            c = tk.Frame(shift_row, bg=CARD, padx=20, pady=14,
                         highlightthickness=1, highlightbackground=color)
            c.pack(side="left", padx=6, expand=True, fill="x")
            tk.Label(c, text=str(count), font=("Segoe UI",26,"bold"),
                     fg=color, bg=CARD).pack()
            tk.Label(c, text=status, font=FONT_BODY, fg=color, bg=CARD).pack()
        conn.close()
        return f

    # ── Room Grid ─────────────────────────────────────────────────────────────
    def _frame_rooms(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "Room Grid", PURPLE)

        # colour legend
        leg = tk.Frame(f, bg=BG); leg.pack(anchor="w", pady=(0,10))
        for col, txt in [(GREEN,"Available"),(RED,"Occupied")]:
            tk.Frame(leg, bg=col, width=14, height=14).pack(side="left", padx=(0,4))
            tk.Label(leg, text=txt, font=FONT_SMALL, fg=col, bg=BG).pack(side="left", padx=(0,14))

        cols   = ("Room No.","Type","Price / Night ($)","Status")
        widths = [100, 110, 160, 120]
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

    # ── All Bookings ──────────────────────────────────────────────────────────
    def _frame_bookings(self):
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, "All Guest Bookings", PINK)

        cols   = ("ID","Guest","Room","Type","Check-In","Check-Out","Nights","Bill ($)")
        widths = [55, 140, 80, 90, 110, 110, 70, 110]
        tf, tv = self._make_table(f, cols, widths)
        tf.pack(fill="both", expand=True)

        conn = db.get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT b.booking_id, g.name, r.room_number, r.room_type,
                   b.check_in, b.check_out, b.stay_nights, b.total_bill
            FROM bookings b
            JOIN guests g ON b.guest_id=g.guest_id
            JOIN rooms  r ON b.room_id =r.room_id
            ORDER BY b.check_in DESC
        """)
        for row in cur.fetchall():
            tv.insert("","end", values=row)
        conn.close()
        return f

    # ── Department Shift Panel ────────────────────────────────────────────────
    def _frame_department(self, dept):
        color = DEPT_COLOR[dept]
        f = tk.Frame(self.content, bg=BG)
        self._page_title(f, f"{dept}  —  Staff Roster", color)

        conn = db.get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT s.staff_id, s.name, s.role, s.shift_status
            FROM staff s JOIN departments d ON s.dept_id=d.dept_id
            WHERE d.dept_name=%s ORDER BY s.staff_id
        """, (dept,))
        rows = cur.fetchall(); conn.close()

        status_lbl = tk.Label(f, text="", font=FONT_SMALL, bg=BG)

        shift_colors = {"On Time": GREEN, "Late": AMBER, "On Leave": RED}

        for staff_id, name, role, shift in rows:
            card = tk.Frame(f, bg=CARD, padx=18, pady=14,
                            highlightthickness=1, highlightbackground=color)
            card.pack(fill="x", pady=5)

            # left: avatar circle + info
            left = tk.Frame(card, bg=CARD)
            left.pack(side="left", fill="x", expand=True)

            avatar = tk.Label(left, text=name[0].upper(),
                              font=("Segoe UI",16,"bold"),
                              fg=BG, bg=color, width=2)
            avatar.pack(side="left", padx=(0,14))

            info = tk.Frame(left, bg=CARD)
            info.pack(side="left")
            tk.Label(info, text=name, font=FONT_HEAD,
                     fg=WHITE, bg=CARD).pack(anchor="w")
            tk.Label(info, text=f"{role}  •  ID #{staff_id}",
                     font=FONT_SMALL, fg=MUTED, bg=CARD).pack(anchor="w")

            # right: badge + dropdown + save
            right = tk.Frame(card, bg=CARD)
            right.pack(side="right")

            badge = tk.Label(right,
                             text=f"● {shift}",
                             font=("Segoe UI",9,"bold"),
                             fg=shift_colors.get(shift, WHITE),
                             bg=CARD)
            badge.pack(side="right", padx=(10,0))

            var = tk.StringVar(value=shift)

            style = ttk.Style()
            style.configure("D.TMenubutton", background=ENTRY_BG,
                            foreground=WHITE, font=FONT_SMALL)

            om = ttk.OptionMenu(right, var, shift, *SHIFT_STATES)
            om.config(width=10)
            om.pack(side="right", padx=6)

            def make_save(sid, sv, bdg):
                def save():
                    ns = sv.get()
                    try:
                        conn2 = db.get_connection(); cur2 = conn2.cursor()
                        cur2.execute("UPDATE staff SET shift_status=%s WHERE staff_id=%s",
                                     (ns, sid))
                        conn2.commit(); conn2.close()
                        bdg.config(text=f"● {ns}", fg=shift_colors.get(ns, WHITE))
                        status_lbl.config(text=f"✓  Saved '{ns}' for {name}", fg=GREEN)
                    except Exception as e:
                        status_lbl.config(text=f"✗  {e}", fg=RED)
                return save

            save_btn = tk.Button(right, text="Save", font=FONT_SMALL,
                                 bg=color, fg=BG, relief="flat",
                                 padx=10, pady=4, cursor="hand2",
                                 command=make_save(staff_id, var, badge))
            save_btn.pack(side="right", padx=4)
            save_btn.bind("<Enter>", lambda e, b=save_btn, c=color: b.config(bg=WHITE, fg=c))
            save_btn.bind("<Leave>", lambda e, b=save_btn, c=color: b.config(bg=c, fg=BG))

        status_lbl.pack(anchor="w", pady=(10,0), padx=4)
        return f