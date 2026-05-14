"""
Main application window — full dark UI, custom titlebar accent,
top bar with language switcher and output folder.
"""

import tkinter as tk
from tkinter import ttk, filedialog
import sv_ttk

from utils.i18n import t, load_language, get_lang, register_refresh
from utils import config as cfg_module
from ui.sidebar import Sidebar, SIDEBAR_W

# Panel imports
from ui.panels.organize import (MergePanel, SplitPanel, RemovePagesPanel,
                                 ExtractPagesPanel, ReorderPanel, ScanPanel)
from ui.panels.optimize import CompressPanel, RepairPanel, OcrPanel
from ui.panels.convert_to import (JpgToPdfPanel, WordToPdfPanel, PptToPdfPanel,
                                   ExcelToPdfPanel)
from ui.panels.convert_from import (PdfToJpgPanel, PdfToWordPanel, PdfToPptPanel,
                                     PdfToExcelPanel, PdfToPdfAPanel)
from ui.panels.edit import (RotatePanel, PageNumbersPanel, WatermarkPanel,
                             CropPanel, AnnotatePanel, FormsPanel)

# ── Palette ───────────────────────────────────────────────────────────────────
BG_APP    = "#1a1d23"
BG_TOPBAR = "#13151a"
BG_STATUS = "#13151a"
FG        = "#c8ccd4"
FG_DIM    = "#6b7280"
ACCENT    = "#3b82f6"
BORDER    = "#2d3139"

PANEL_MAP = {
    "merge":         MergePanel,
    "split":         SplitPanel,
    "remove_pages":  RemovePagesPanel,
    "extract_pages": ExtractPagesPanel,
    "reorder":       ReorderPanel,
    "scan":          ScanPanel,
    "compress":      CompressPanel,
    "repair":        RepairPanel,
    "ocr":           OcrPanel,
    "jpg_to_pdf":    JpgToPdfPanel,
    "word_to_pdf":   WordToPdfPanel,
    "ppt_to_pdf":    PptToPdfPanel,
    "excel_to_pdf":  ExcelToPdfPanel,
    "pdf_to_jpg":    PdfToJpgPanel,
    "pdf_to_word":   PdfToWordPanel,
    "pdf_to_ppt":    PdfToPptPanel,
    "pdf_to_excel":  PdfToExcelPanel,
    "pdf_to_pdfa":   PdfToPdfAPanel,
    "rotate":        RotatePanel,
    "page_numbers":  PageNumbersPanel,
    "watermark":     WatermarkPanel,
    "crop":          CropPanel,
    "annotate":      AnnotatePanel,
    "forms":         FormsPanel,
}


class App(tk.Tk):
    def __init__(self, cfg: dict):
        super().__init__()
        self._cfg = cfg
        self.output_folder = cfg["output_folder"]
        cfg_module.ensure_output_folder(self.output_folder)

        # Apply sv-ttk dark as base, then override with our palette
        sv_ttk.set_theme("dark")
        self._patch_styles()

        self.title("PDF Toolkit by Cyberdemon19")
        self.configure(bg=BG_APP)
        self.minsize(960, 660)
        self.geometry("1200x740")
        self._set_icon()

        self._build_topbar()
        self._build_body()
        self._build_statusbar()

        register_refresh(self._refresh_ui)
        self._current_panel_widget = None
        self._show_panel("merge")

    # ── Style overrides ───────────────────────────────────────────────────────

    def _patch_styles(self):
        s = ttk.Style()
        # Scrollbar
        s.configure("Vertical.TScrollbar",
                    background=BORDER, troughcolor=BG_APP,
                    arrowcolor=FG_DIM, borderwidth=0)
        # Progressbar
        s.configure("Custom.Horizontal.TProgressbar",
                    troughcolor="#252830", background=ACCENT, thickness=4)

    # ── Window icon ──────────────────────────────────────────────────────────────

    def _set_icon(self):
        """Generate a 📄 emoji .ico at runtime and set it as the window icon."""
        import os, tempfile
        from PIL import Image, ImageDraw, ImageFont
        try:
            img = Image.new("RGBA", (64, 64), (26, 29, 35, 0))
            draw = ImageDraw.Draw(img)
            # Try Windows emoji font first, fall back to any available font
            for font_name in ["seguiemj.ttf", "segoeui.ttf", "arial.ttf"]:
                try:
                    font = ImageFont.truetype(font_name, 48)
                    break
                except Exception:
                    font = ImageFont.load_default()
            draw.text((4, 4), "📄", font=font, embedded_color=True)
            ico_path = os.path.join(tempfile.gettempdir(), "pdftoolkit_icon.ico")
            img.save(ico_path, format="ICO", sizes=[(64, 64), (32, 32), (16, 16)])
            self.iconbitmap(ico_path)
        except Exception:
            pass   # If anything fails, just keep the default icon

    # ── Top bar ───────────────────────────────────────────────────────────────

    def _build_topbar(self):
        bar = tk.Frame(self, bg=BG_TOPBAR, height=48)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # Accent left stripe
        tk.Frame(bar, bg=ACCENT, width=3).pack(side="left", fill="y")

        # Spacer
        tk.Frame(bar, bg=BG_TOPBAR, width=12).pack(side="left")

        # Output folder
        out_btn = _TopBtn(bar, text="📁", command=self._change_output)
        out_btn.pack(side="left", padx=(0, 4))
        self._out_lbl = tk.Label(bar, text=self._short_path(self.output_folder),
                                  font=("Segoe UI", 8), bg=BG_TOPBAR,
                                  fg=FG_DIM, cursor="hand2")
        self._out_lbl.pack(side="left")
        self._out_lbl.bind("<Button-1>", lambda e: self._change_output())

        # Right side: language buttons
        tk.Frame(bar, bg=BG_TOPBAR).pack(side="left", fill="x", expand=True)

        lang_frame = tk.Frame(bar, bg=BG_TOPBAR)
        lang_frame.pack(side="right", padx=16)
        tk.Label(lang_frame, text="🌐", font=("Segoe UI", 11),
                 bg=BG_TOPBAR, fg=FG_DIM).pack(side="left", padx=(0, 4))
        self._lang_btns = {}
        for code in ["EN", "ES"]:
            active = get_lang().upper() == code
            btn = _LangBtn(lang_frame, code,
                           active=active,
                           command=lambda c=code: self._switch_lang(c))
            btn.pack(side="left", padx=2)
            self._lang_btns[code] = btn

        # Bottom border
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

    def _short_path(self, path: str) -> str:
        home = tk.os.path.expanduser("~") if hasattr(tk, "os") else ""
        import os
        home = os.path.expanduser("~")
        if path.startswith(home):
            path = "~" + path[len(home):]
        return path if len(path) <= 48 else "..." + path[-45:]

    def _change_output(self):
        import os
        folder = filedialog.askdirectory(initialdir=self.output_folder)
        if folder:
            self.output_folder = folder
            self._out_lbl.config(text=self._short_path(folder))
            self._cfg["output_folder"] = folder
            cfg_module.save(self._cfg)
            cfg_module.ensure_output_folder(folder)

    def _switch_lang(self, code: str):
        lang = code.lower()
        load_language(lang)
        self._cfg["language"] = lang
        cfg_module.save(self._cfg)
        for c, btn in self._lang_btns.items():
            btn.set_active(c == code)

    # ── Body (sidebar + content) ──────────────────────────────────────────────

    def _build_body(self):
        body = tk.Frame(self, bg=BG_APP)
        body.pack(fill="both", expand=True)

        self._sidebar = Sidebar(body, on_select=self._show_panel)
        self._sidebar.pack(side="left", fill="y")

        # Vertical divider
        tk.Frame(body, bg=BORDER, width=1).pack(side="left", fill="y")

        self._content = tk.Frame(body, bg=BG_APP)
        self._content.pack(side="left", fill="both", expand=True)

    def _show_panel(self, key: str):
        if self._current_panel_widget:
            self._current_panel_widget.destroy()
        cls = PANEL_MAP.get(key)
        if cls:
            panel = cls(self._content, app=self)
            panel.pack(fill="both", expand=True)
            self._current_panel_widget = panel
        self._sidebar.set_active(key)

    # ── Status bar ────────────────────────────────────────────────────────────

    def _build_statusbar(self):
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")
        bar = tk.Frame(self, bg=BG_STATUS, height=26)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        tk.Frame(bar, bg=ACCENT, width=3).pack(side="left", fill="y")
        self._status_var = tk.StringVar(value=t("ready"))
        tk.Label(bar, textvariable=self._status_var,
                 font=("Segoe UI", 8), bg=BG_STATUS, fg=FG_DIM).pack(
            side="left", padx=10)

        # Version label on right
        tk.Label(bar, text="PDF Toolkit v1.0",
                 font=("Segoe UI", 7), bg=BG_STATUS, fg="#374151").pack(
            side="right", padx=12)

    def set_status(self, msg: str):
        self._status_var.set(msg)

    def _refresh_ui(self):
        self._status_var.set(t("ready"))


# ── Small widgets ─────────────────────────────────────────────────────────────

class _TopBtn(tk.Label):
    def __init__(self, parent, text, command=None, **kwargs):
        super().__init__(parent, text=text, font=("Segoe UI", 11),
                         bg=BG_TOPBAR, fg=FG_DIM,
                         padx=8, pady=4, cursor="hand2", **kwargs)
        self.bind("<Button-1>", lambda e: command() if command else None)
        self.bind("<Enter>", lambda e: self.config(fg=FG))
        self.bind("<Leave>", lambda e: self.config(fg=FG_DIM))


class _LangBtn(tk.Label):
    def __init__(self, parent, text, active=False, command=None, **kwargs):
        self._active = active
        self._cmd = command
        bg = ACCENT if active else "#252830"
        fg = "#ffffff" if active else FG_DIM
        super().__init__(parent, text=text, font=("Segoe UI", 8, "bold"),
                         bg=bg, fg=fg, padx=8, pady=3, cursor="hand2",
                         **kwargs)
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", lambda e: self.config(
            fg="#fff") if not self._active else None)
        self.bind("<Leave>", lambda e: self.config(
            fg=("#fff" if self._active else FG_DIM)))

    def _click(self, event):
        if self._cmd:
            self._cmd()

    def set_active(self, active: bool):
        self._active = active
        self.config(bg=ACCENT if active else "#252830",
                    fg="#ffffff" if active else FG_DIM)
