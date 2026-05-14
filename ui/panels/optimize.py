import tkinter as tk
from tkinter import messagebox
import os
from ui.base_panel import BasePanel, BG_CARD, BG_INPUT, FG, FONT_LABEL, FONT_SMALL
from utils.i18n import t
from core import optimizer


class CompressPanel(BasePanel):
    TITLE_KEY = "compress"
    DESC_KEY  = "compress_desc"
    ICON      = "◈"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

        # GS badge
        gs_card = tk.Frame(card, bg="#1e2736",
                           highlightthickness=1, highlightbackground="#2d3139")
        gs_card.pack(fill="x", pady=(8, 0))
        gs_inner = tk.Frame(gs_card, bg="#1e2736")
        gs_inner.pack(fill="x", padx=10, pady=6)
        tk.Label(gs_inner, text=t("compress_engine_gs"),
                 font=FONT_SMALL, bg="#1e2736", fg="#93c5fd").pack(anchor="w")
        tk.Label(gs_inner, text=t("compress_engine_gs_desc"),
                 font=("Segoe UI", 7), bg="#1e2736", fg="#6b7280").pack(anchor="w")

        # Quality selector
        self._quality = self._radio_group(
            card, "compress_quality",
            options=[
                ("low",    t("quality_low")),
                ("medium", t("quality_medium")),
                ("high",   t("quality_high")),
            ],
            default="medium",
        )

        # Quality hint
        tk.Label(card, text=t("compress_gs_note"),
                 font=("Segoe UI", 7, "italic"),
                 bg="#1a1d23", fg="#6b7280",
                 wraplength=420, justify="left").pack(anchor="w", padx=4, pady=(2, 0))

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_compressed')}.pdf")
        self._run(optimizer.compress_pdf_gs, path, out, self._quality.get(), self)


class RepairPanel(BasePanel):
    TITLE_KEY = "repair"
    DESC_KEY  = "repair_desc"
    ICON      = "⚙"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(self.app.output_folder, f"{base}_{t('suffix_repaired')}.pdf")
        self._run(optimizer.repair_pdf, path, out)


class OcrPanel(BasePanel):
    TITLE_KEY = "ocr"
    DESC_KEY  = "ocr_desc"
    ICON      = "◎"

    LANGS = [
        ("eng", "English"),
        ("spa", "Spanish"),
        ("fra", "French"),
        ("deu", "German"),
        ("por", "Portuguese"),
        ("ita", "Italian"),
        ("chi_sim", "Chinese (Simplified)"),
    ]

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

        tk.Label(card, text=t("ocr_lang"),
                 font=FONT_LABEL, bg=BG_CARD, fg="#6b7280").pack(
            anchor="w", pady=(8, 4))

        self._lang_var = tk.StringVar(value="eng")
        lang_frame = tk.Frame(card, bg=BG_CARD)
        lang_frame.pack(fill="x")
        for i, (code, label) in enumerate(self.LANGS):
            rb = tk.Radiobutton(lang_frame, text=label, variable=self._lang_var,
                                value=code, font=FONT_SMALL,
                                bg=BG_CARD, fg=FG,
                                selectcolor=BG_INPUT,
                                activebackground=BG_CARD,
                                relief="flat", highlightthickness=0)
            rb.grid(row=i//2, column=i%2, sticky="w", padx=(0, 20), pady=2)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(self.app.output_folder, f"{base}_{t('suffix_ocr')}.pdf")
        self._run(optimizer.ocr_pdf, path, out, self._lang_var.get(), self)
