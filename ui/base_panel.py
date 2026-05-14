"""
Base panel — card-style layout with a proper header, drop zone,
options area, and action button. All drawn with tk + ttk.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from utils.i18n import t, register_refresh, unregister_refresh
from utils.progress import run_in_thread

# ── Palette ───────────────────────────────────────────────────────────────────
BG_MAIN     = "#1e2128"
BG_CARD     = "#252830"
BG_INPUT    = "#1a1d23"
BG_DROPZONE = "#1e2736"
FG          = "#c8ccd4"
FG_DIM      = "#6b7280"
FG_TITLE    = "#f0f2f5"
ACCENT      = "#3b82f6"
ACCENT_DARK = "#1d4ed8"
SUCCESS     = "#22c55e"
ERROR_CLR   = "#ef4444"
BORDER      = "#2d3139"
BORDER_ACC  = "#3b82f6"

FONT_TITLE  = ("Segoe UI", 14, "bold")
FONT_SUB    = ("Segoe UI", 9)
FONT_LABEL  = ("Segoe UI", 9)
FONT_BTN    = ("Segoe UI", 10, "bold")
FONT_SMALL  = ("Segoe UI", 8)


class BasePanel(tk.Frame):
    """
    Base class for all tool panels.
    Provides: header, scrollable content area, process button, progress bar.
    """

    TITLE_KEY = ""    # i18n key for panel title
    DESC_KEY  = ""    # i18n key for subtitle
    ICON      = "📄"  # emoji icon

    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, bg=BG_MAIN, **kwargs)
        self.app = app
        self._label_vars = {}
        self._build_chrome()
        self._build()
        register_refresh(self._refresh_labels)

    def destroy(self):
        unregister_refresh(self._refresh_labels)
        super().destroy()

    # ── Subclass hooks ────────────────────────────────────────────────────────

    def _build(self):
        """Override in subclass to add tool-specific widgets to self._body."""
        pass

    def _process(self):
        """Override in subclass — called when Process button clicked."""
        pass

    # ── Chrome (header + footer shared by all panels) ─────────────────────────

    def _build_chrome(self):
        # ── Header card ──
        header = tk.Frame(self, bg=BG_CARD)
        header.pack(fill="x", padx=20, pady=(20, 0))
        _rounded_border(header, BORDER)

        inner_h = tk.Frame(header, bg=BG_CARD)
        inner_h.pack(fill="x", padx=20, pady=14)

        icon_lbl = tk.Label(inner_h, text=self.ICON,
                            font=("Segoe UI", 22), bg=BG_CARD, fg=ACCENT)
        icon_lbl.pack(side="left", padx=(0, 14))

        text_col = tk.Frame(inner_h, bg=BG_CARD)
        text_col.pack(side="left", fill="x", expand=True)
        self._title_lbl = tk.Label(text_col, text=t(self.TITLE_KEY),
                                    font=FONT_TITLE, bg=BG_CARD, fg=FG_TITLE,
                                    anchor="w")
        self._title_lbl.pack(anchor="w")
        self._desc_lbl = tk.Label(text_col, text=t(self.DESC_KEY),
                                   font=FONT_SUB, bg=BG_CARD, fg=FG_DIM,
                                   anchor="w")
        self._desc_lbl.pack(anchor="w")

        # ── Body (plain frame, no scroll) ──
        self._body = tk.Frame(self, bg=BG_MAIN)
        self._body.pack(fill="both", expand=True, padx=20, pady=12)

        # ── Footer bar ──
        footer = tk.Frame(self, bg=BG_CARD, height=64)
        footer.pack(fill="x", padx=20, pady=(0, 20))
        footer.pack_propagate(False)
        _rounded_border(footer, BORDER)

        inner_f = tk.Frame(footer, bg=BG_CARD)
        inner_f.pack(fill="both", expand=True, padx=16, pady=10)

        # Progress bar
        style = ttk.Style()
        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=BG_INPUT,
                        background=ACCENT,
                        thickness=4)
        self._progress = ttk.Progressbar(inner_f, mode="indeterminate",
                                          length=300,
                                          style="Custom.Horizontal.TProgressbar")
        self._progress.pack(side="left", fill="x", expand=True, padx=(0, 16))

        # Process button
        self._process_btn = _AccentButton(
            inner_f, text=t("process"), command=self._process)
        self._process_btn.pack(side="right")
        self._label_vars["process"] = ("btn", self._process_btn)
        self._label_vars["title"]   = ("title_lbl", self._title_lbl)
        self._label_vars["desc"]    = ("desc_lbl",  self._desc_lbl)

    # ── Widget helpers (use inside _build, targeting self._body) ─────────────

    def _card(self, parent=None, **kwargs) -> tk.Frame:
        """A styled card container."""
        p = parent or self._body
        card = tk.Frame(p, bg=BG_CARD, **kwargs)
        card.pack(fill="x", pady=(0, 12))
        _rounded_border(card, BORDER)
        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="x", padx=16, pady=12)
        return inner

    def _section_label(self, parent, text_key: str):
        lbl = tk.Label(parent, text=t(text_key).upper(),
                       font=("Segoe UI", 7, "bold"),
                       bg=parent["bg"], fg=FG_DIM)
        lbl.pack(anchor="w", pady=(0, 4))
        self._label_vars[text_key] = ("label", lbl)
        return lbl

    def _file_picker(self, parent, key="select_file",
                     filetypes=None, multi=False) -> tk.StringVar:
        """Drop-zone style file picker. Returns StringVar with path(s)."""
        var = tk.StringVar()

        zone = tk.Frame(parent, bg=BG_DROPZONE, cursor="hand2")
        zone.pack(fill="x", pady=(0, 8))
        _border(zone, BORDER_ACC, dashed=True)

        inner = tk.Frame(zone, bg=BG_DROPZONE)
        inner.pack(fill="x", padx=12, pady=10)

        icon_lbl = tk.Label(inner, text="📂", font=("Segoe UI", 16),
                             bg=BG_DROPZONE, fg=ACCENT)
        icon_lbl.pack()
        hint = tk.Label(inner, text=t("drop_files_here"),
                        font=FONT_SUB, bg=BG_DROPZONE, fg=FG_DIM)
        hint.pack()
        path_lbl = tk.Label(inner, textvariable=var, font=FONT_SMALL,
                             bg=BG_DROPZONE, fg=ACCENT, wraplength=400)
        path_lbl.pack()

        def browse():
            ft = filetypes or [("PDF files", "*.pdf")]
            if multi:
                paths = filedialog.askopenfilenames(filetypes=ft)
                if paths:
                    var.set(";".join(paths))
            else:
                path = filedialog.askopenfilename(filetypes=ft)
                if path:
                    var.set(path)

        for w in [zone, inner, icon_lbl, hint]:
            w.bind("<Button-1>", lambda e: browse())

        return var

    def _text_input(self, parent, label_key: str,
                    default: str = "", width: int = 40) -> tk.StringVar:
        """Labeled text entry."""
        var = tk.StringVar(value=default)
        lbl = tk.Label(parent, text=t(label_key),
                       font=FONT_LABEL, bg=parent["bg"], fg=FG_DIM)
        lbl.pack(anchor="w", pady=(6, 2))
        self._label_vars[label_key] = ("label", lbl)
        entry = tk.Entry(parent, textvariable=var, width=width,
                         bg=BG_INPUT, fg=FG, insertbackground=FG,
                         relief="flat", font=FONT_LABEL,
                         highlightthickness=1,
                         highlightcolor=ACCENT,
                         highlightbackground=BORDER)
        entry.pack(fill="x", ipady=6)
        return var

    def _radio_group(self, parent, label_key: str,
                     options: list, default: str) -> tk.StringVar:
        """
        options: list of (value, display_text) tuples.
        Returns StringVar with selected value.
        """
        var = tk.StringVar(value=default)
        lbl = tk.Label(parent, text=t(label_key),
                       font=FONT_LABEL, bg=parent["bg"], fg=FG_DIM)
        lbl.pack(anchor="w", pady=(6, 4))
        self._label_vars[label_key] = ("label", lbl)

        row = tk.Frame(parent, bg=parent["bg"])
        row.pack(anchor="w")
        for val, display in options:
            rb = tk.Radiobutton(row, text=display, variable=var, value=val,
                                font=FONT_LABEL,
                                bg=parent["bg"], fg=FG,
                                selectcolor=BG_INPUT,
                                activebackground=parent["bg"],
                                activeforeground=ACCENT,
                                relief="flat", bd=0,
                                highlightthickness=0)
            rb.pack(side="left", padx=(0, 16))
        return var

    def _spinbox(self, parent, label_key: str,
                 from_: int, to: int, default: int) -> tk.IntVar:
        var = tk.IntVar(value=default)
        lbl = tk.Label(parent, text=t(label_key),
                       font=FONT_LABEL, bg=parent["bg"], fg=FG_DIM)
        lbl.pack(anchor="w", pady=(6, 2))
        self._label_vars[label_key] = ("label", lbl)
        sp = tk.Spinbox(parent, from_=from_, to=to, textvariable=var,
                        width=8, bg=BG_INPUT, fg=FG,
                        buttonbackground=BG_CARD,
                        relief="flat", font=FONT_LABEL,
                        highlightthickness=1,
                        highlightcolor=ACCENT,
                        highlightbackground=BORDER)
        sp.pack(anchor="w", ipady=4)
        return var

    def _listbox_with_controls(self, parent,
                               add_cmd, remove_cmd,
                               up_cmd=None, down_cmd=None,
                               height=6) -> tk.Listbox:
        """Listbox + Add/Remove/Up/Down buttons."""
        btn_row = tk.Frame(parent, bg=parent["bg"])
        btn_row.pack(fill="x", pady=(0, 4))
        _SmallButton(btn_row, text=f"+ {t('add_file')}",
                     command=add_cmd).pack(side="left", padx=(0, 4))
        _SmallButton(btn_row, text=f"− {t('remove_file')}",
                     command=remove_cmd, danger=True).pack(side="left")
        if up_cmd:
            _SmallButton(btn_row, text="↑", command=up_cmd,
                         width=3).pack(side="right", padx=(4, 0))
        if down_cmd:
            _SmallButton(btn_row, text="↓", command=down_cmd,
                         width=3).pack(side="right")

        lb = tk.Listbox(parent, height=height,
                        bg=BG_INPUT, fg=FG,
                        selectbackground=ACCENT,
                        selectforeground="#fff",
                        font=FONT_LABEL, relief="flat",
                        highlightthickness=1,
                        highlightcolor=BORDER,
                        highlightbackground=BORDER,
                        activestyle="none")
        lb.pack(fill="x")
        return lb

    # ── Run helper ────────────────────────────────────────────────────────────

    def _run(self, fn, *args, **kwargs):
        self._set_busy(True)
        self.app.set_status(t("processing"))

        def done(result):
            self._set_busy(False)
            msg = f"{t('output_saved')}:\n{result}" if result else t("done")
            messagebox.showinfo(t("done"), msg)
            self.app.set_status(t("ready"))

        def error(e):
            self._set_busy(False)
            messagebox.showerror(t("error"), str(e))
            self.app.set_status(t("ready"))

        run_in_thread(fn, *args, on_done=done, on_error=error, **kwargs)

    def _set_busy(self, state: bool):
        if state:
            self._progress.start(10)
            self._process_btn.set_enabled(False)
        else:
            self._progress.stop()
            self._process_btn.set_enabled(True)

    # ── i18n refresh ─────────────────────────────────────────────────────────

    def _refresh_labels(self):
        if hasattr(self, "_title_lbl"):
            self._title_lbl.config(text=t(self.TITLE_KEY))
        if hasattr(self, "_desc_lbl"):
            self._desc_lbl.config(text=t(self.DESC_KEY))
        if hasattr(self, "_process_btn"):
            self._process_btn.set_text(t("process"))
        for key, val in self._label_vars.items():
            if isinstance(val, tuple) and len(val) == 2:
                kind, widget = val
                if kind == "label":
                    try:
                        widget.config(text=t(key))
                    except Exception:
                        pass


# ── Custom button widgets ─────────────────────────────────────────────────────

class _AccentButton(tk.Frame):
    """A pill-shaped accent button."""
    def __init__(self, parent, text="", command=None, **kwargs):
        super().__init__(parent, bg=BG_CARD, **kwargs)
        self._cmd = command
        self._enabled = True
        self._btn = tk.Label(self, text=text, font=FONT_BTN,
                              bg=ACCENT, fg="#ffffff",
                              padx=24, pady=8, cursor="hand2")
        self._btn.pack()
        self._btn.bind("<Button-1>", self._click)
        self._btn.bind("<Enter>",
                       lambda e: self._btn.config(bg=ACCENT_DARK)
                       if self._enabled else None)
        self._btn.bind("<Leave>",
                       lambda e: self._btn.config(
                           bg=ACCENT if self._enabled else "#374151"))

    def _click(self, event):
        if self._enabled and self._cmd:
            self._cmd()

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        self._btn.config(bg=ACCENT if enabled else "#374151",
                         cursor="hand2" if enabled else "arrow")

    def set_text(self, text: str):
        self._btn.config(text=text)


class _SmallButton(tk.Label):
    def __init__(self, parent, text="", command=None,
                 danger=False, width=None, **kwargs):
        bg = "#7f1d1d" if danger else BG_INPUT
        fg = "#fca5a5" if danger else FG
        kw = dict(font=FONT_SMALL, bg=bg, fg=fg,
                  padx=8, pady=4, cursor="hand2", relief="flat")
        if width:
            kw["width"] = width
        super().__init__(parent, text=text, **kw, **kwargs)
        self.bind("<Button-1>", lambda e: command() if command else None)
        self.bind("<Enter>", lambda e: self.config(
            bg="#991b1b" if danger else BG_HOVER))
        self.bind("<Leave>", lambda e: self.config(bg=bg))


# ── Border helpers ────────────────────────────────────────────────────────────

BG_HOVER = "#2d3139"


def _rounded_border(widget, color):
    """Simulate a border with a 1px highlight."""
    widget.config(highlightthickness=1,
                  highlightbackground=color,
                  highlightcolor=color)


def _border(widget, color, dashed=False):
    widget.config(highlightthickness=1,
                  highlightbackground=color,
                  highlightcolor=color)
