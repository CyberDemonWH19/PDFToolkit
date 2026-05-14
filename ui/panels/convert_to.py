import tkinter as tk
from tkinter import filedialog, messagebox
import os
from ui.base_panel import BasePanel, BG_CARD, BG_INPUT, FG, FG_DIM, FONT_SMALL, FONT_LABEL
from utils.i18n import t
from core import converter


def _win32_badge(parent):
    """Small badge indicating pywin32/MS Office is used."""
    tk.Label(parent, text=t("office_badge"),
             font=FONT_SMALL, bg="#1e2f1e", fg="#4ade80",
             padx=8, pady=5).pack(fill="x", pady=(8, 0))


class JpgToPdfPanel(BasePanel):
    TITLE_KEY = "jpg_to_pdf"
    DESC_KEY  = "jpg_to_pdf_desc"
    ICON      = "⬛"

    def _build(self):
        self._files = []
        card = self._card()

        self._lb = self._listbox_with_controls(
            card,
            add_cmd=self._add,
            remove_cmd=self._remove,
            up_cmd=self._up,
            down_cmd=self._down,
            height=6,
        )

    def _add(self):
        paths = filedialog.askopenfilenames(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp")])
        for p in paths:
            self._files.append(p)
            self._lb.insert("end", f"  🖼  {os.path.basename(p)}")

    def _remove(self):
        sel = self._lb.curselection()
        if sel:
            self._files.pop(sel[0]); self._lb.delete(sel[0])

    def _up(self):
        sel = self._lb.curselection()
        if sel and sel[0] > 0:
            i = sel[0]
            self._files[i-1], self._files[i] = self._files[i], self._files[i-1]
            t_ = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i-1, t_); self._lb.select_set(i-1)

    def _down(self):
        sel = self._lb.curselection()
        if sel and sel[0] < len(self._files)-1:
            i = sel[0]
            self._files[i], self._files[i+1] = self._files[i+1], self._files[i]
            t_ = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i+1, t_); self._lb.select_set(i+1)

    def _process(self):
        if not self._files:
            messagebox.showwarning(t("error"), t("no_files")); return
        out = os.path.join(self.app.output_folder, f"{t('suffix_combined')}.pdf")
        self._run(converter.images_to_pdf, self._files, out)


class WordToPdfPanel(BasePanel):
    TITLE_KEY = "word_to_pdf"
    DESC_KEY  = "word_to_pdf_desc"
    ICON      = "W"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(
            card, filetypes=[("Word documents", "*.docx *.doc")])
        _win32_badge(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        self._run(converter.word_to_pdf, path, self.app.output_folder)


class PptToPdfPanel(BasePanel):
    TITLE_KEY = "ppt_to_pdf"
    DESC_KEY  = "ppt_to_pdf_desc"
    ICON      = "P"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(
            card, filetypes=[("PowerPoint", "*.pptx *.ppt")])
        _win32_badge(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        self._run(converter.ppt_to_pdf, path, self.app.output_folder)


class ExcelToPdfPanel(BasePanel):
    TITLE_KEY = "excel_to_pdf"
    DESC_KEY  = "excel_to_pdf_desc"
    ICON      = "X"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(
            card, filetypes=[("Excel files", "*.xlsx *.xls")])
        _win32_badge(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        self._run(converter.excel_to_pdf, path, self.app.output_folder)
