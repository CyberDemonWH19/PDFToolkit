"""
Custom-drawn sidebar using tk.Canvas for full visual control.
All labels go through t() — fully bilingual.
"""

import tkinter as tk
from utils.i18n import t, register_refresh, unregister_refresh

BG          = "#1a1d23"
BG_GROUP    = "#13151a"
BG_HOVER    = "#252830"
BG_ACTIVE   = "#2a6496"
FG          = "#c8ccd4"
FG_GROUP    = "#6b7280"
FG_ACTIVE   = "#ffffff"
ACCENT      = "#3b82f6"
BORDER      = "#2d3139"

FONT_GROUP  = ("Segoe UI", 8, "bold")
FONT_TOOL   = ("Segoe UI", 9)

ROW_H       = 34
GROUP_H     = 28
SIDEBAR_W   = 210


class Sidebar(tk.Frame):
    # Only keys — labels come from t() at draw time
    GROUPS = [
        ("organize", [
            ("merge",         "⊞"),
            ("split",         "⊟"),
            ("remove_pages",  "✕"),
            ("extract_pages", "↑"),
            ("reorder",       "⇅"),
            ("scan",          "◉"),
        ]),
        ("optimize", [
            ("compress",      "◈"),
            ("repair",        "⚙"),
            ("ocr",           "◎"),
        ]),
        ("convert_to", [
            ("jpg_to_pdf",    "⬛"),
            ("word_to_pdf",   "W"),
            ("ppt_to_pdf",    "P"),
            ("excel_to_pdf",  "X"),
        ]),
        ("convert_from", [
            ("pdf_to_jpg",    "⬛"),
            ("pdf_to_word",   "W"),
            ("pdf_to_ppt",    "P"),
            ("pdf_to_excel",  "X"),
            ("pdf_to_pdfa",   "A"),
        ]),
        ("edit", [
            ("rotate",        "↻"),
            ("page_numbers",  "#"),
            ("watermark",     "◌"),
            ("crop",          "⊡"),
            ("annotate",      "✎"),
            ("forms",         "≡"),
        ]),
    ]

    def __init__(self, parent, on_select, **kwargs):
        super().__init__(parent, bg=BG, width=SIDEBAR_W, **kwargs)
        self.pack_propagate(False)
        self._on_select   = on_select
        self._collapsed   = {g[0]: False for g in self.GROUPS}
        self._active_key  = None
        self._hover_key   = None
        self._items       = []

        self._canvas = tk.Canvas(self, bg=BG, highlightthickness=0,
                                  bd=0, width=SIDEBAR_W)
        self._sb = tk.Scrollbar(self, orient="vertical",
                                 command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._sb.set)
        self._canvas.pack(side="left", fill="both", expand=True)

        self._canvas.bind("<Configure>", self._on_resize)
        self._canvas.bind("<MouseWheel>", self._on_scroll)
        self._canvas.bind("<Motion>",     self._on_motion)
        self._canvas.bind("<Leave>",      self._on_leave)
        self._canvas.bind("<Button-1>",   self._on_click)

        register_refresh(self._redraw)
        self._redraw()

    def destroy(self):
        unregister_refresh(self._redraw)
        super().destroy()

    # ── Drawing ──────────────────────────────────────────────────────────────

    def _redraw(self):
        c = self._canvas
        c.delete("all")
        self._items.clear()

        # Logo strip
        c.create_rectangle(0, 0, SIDEBAR_W, 52, fill=BG_GROUP, outline="")
        c.create_text(16, 26, text="📄", font=("Segoe UI", 16),
                      fill=FG_ACTIVE, anchor="w")
        c.create_text(44, 20, text="PDF Toolkit",
                      font=("Segoe UI", 11, "bold"), fill=FG_ACTIVE, anchor="w")
        c.create_text(44, 36, text="v1.0",
                      font=("Segoe UI", 7), fill=FG_GROUP, anchor="w")
        y = 60

        for group_key, tools in self.GROUPS:
            collapsed = self._collapsed.get(group_key, False)

            # Group header
            c.create_rectangle(0, y, SIDEBAR_W, y + GROUP_H,
                                fill=BG_GROUP, outline="")
            c.create_text(12, y + GROUP_H // 2,
                          text=t(group_key).upper(),
                          font=FONT_GROUP, fill=FG_GROUP, anchor="w")
            c.create_text(SIDEBAR_W - 14, y + GROUP_H // 2,
                          text="▶" if collapsed else "▼",
                          font=("Segoe UI", 7), fill=FG_GROUP, anchor="e")
            c.create_line(0, y + GROUP_H, SIDEBAR_W, y + GROUP_H,
                          fill=BORDER, width=1)
            self._items.append(("group", group_key, y, GROUP_H))
            y += GROUP_H

            if not collapsed:
                for tool_key, icon in tools:
                    is_active = tool_key == self._active_key
                    is_hover  = tool_key == self._hover_key
                    bg_color  = (BG_ACTIVE if is_active
                                 else BG_HOVER if is_hover
                                 else BG)

                    c.create_rectangle(0, y, SIDEBAR_W, y + ROW_H,
                                       fill=bg_color, outline="")
                    if is_active:
                        c.create_rectangle(0, y + 4, 3, y + ROW_H - 4,
                                           fill=ACCENT, outline="")

                    # Icon circle
                    cx, cy = 28, y + ROW_H // 2
                    c.create_oval(cx - 10, cy - 10, cx + 10, cy + 10,
                                  fill="#1a4a6e" if is_active else "#1e2330",
                                  outline="")
                    c.create_text(cx, cy, text=icon,
                                  font=("Segoe UI", 9, "bold"),
                                  fill=FG_ACTIVE if is_active else ACCENT)

                    # Tool label via t()
                    c.create_text(46, y + ROW_H // 2,
                                  text=t(tool_key),
                                  font=FONT_TOOL,
                                  fill=FG_ACTIVE if is_active else FG,
                                  anchor="w")

                    c.create_line(46, y + ROW_H - 1, SIDEBAR_W - 8,
                                  y + ROW_H - 1, fill=BORDER, width=1)
                    self._items.append(("tool", tool_key, y, ROW_H))
                    y += ROW_H

        y += 8
        c.configure(scrollregion=(0, 0, SIDEBAR_W, y))
        self._check_scrollbar(y)

    def _check_scrollbar(self, content_h):
        if content_h > self._canvas.winfo_height():
            self._sb.pack(side="right", fill="y")
        else:
            self._sb.pack_forget()

    # ── Events ───────────────────────────────────────────────────────────────

    def _canvas_y(self, ey):
        return self._canvas.canvasy(ey)

    def _item_at(self, cy):
        for itype, key, y, h in self._items:
            if y <= cy < y + h:
                return itype, key
        return None, None

    def _on_motion(self, event):
        _, key = self._item_at(self._canvas_y(event.y))
        new_hover = key if _ == "tool" else None
        if new_hover != self._hover_key:
            self._hover_key = new_hover
            self._redraw()

    def _on_leave(self, event):
        if self._hover_key is not None:
            self._hover_key = None
            self._redraw()

    def _on_click(self, event):
        itype, key = self._item_at(self._canvas_y(event.y))
        if itype == "group":
            self._collapsed[key] = not self._collapsed.get(key, False)
            self._redraw()
        elif itype == "tool":
            self._active_key = key
            self._hover_key  = None
            self._redraw()
            self._on_select(key)

    def _on_scroll(self, event):
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_resize(self, event):
        sr = self._canvas.cget("scrollregion")
        if sr:
            try:
                self._check_scrollbar(int(str(sr).split()[-1]))
            except Exception:
                pass

    def set_active(self, key: str):
        self._active_key = key
        self._redraw()
