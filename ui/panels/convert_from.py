import tkinter as tk
from tkinter import messagebox
import os
from ui.base_panel import BasePanel, BG_CARD, FG_DIM, FONT_SMALL
from utils.i18n import t
from core import converter


def _gs_badge(parent):
    tk.Label(parent, text=t("gs_badge"),
             font=FONT_SMALL, bg="#1e2230", fg="#93c5fd",
             padx=8, pady=5).pack(fill="x", pady=(8, 0))


class PdfToJpgPanel(BasePanel):
    TITLE_KEY = "pdf_to_jpg"
    DESC_KEY  = "pdf_to_jpg_desc"
    ICON      = "⬛"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._dpi_var  = self._spinbox(card, "dpi", 72, 600, 150)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        self._run(converter.pdf_to_jpg, path, self.app.output_folder,
                  dpi=self._dpi_var.get())


class PdfToWordPanel(BasePanel):
    TITLE_KEY = "pdf_to_word"
    DESC_KEY  = "pdf_to_word_desc"
    ICON      = "W"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}.docx")
        self._run(converter.pdf_to_word, path, out)


class PdfToPptPanel(BasePanel):
    TITLE_KEY = "pdf_to_ppt"
    DESC_KEY  = "pdf_to_ppt_desc"
    ICON      = "P"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._dpi_var  = self._spinbox(card, "dpi", 72, 300, 150)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}.pptx")
        self._run(converter.pdf_to_ppt, path, out, dpi=self._dpi_var.get())


class PdfToExcelPanel(BasePanel):
    TITLE_KEY = "pdf_to_excel"
    DESC_KEY  = "pdf_to_excel_desc"
    ICON      = "X"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}.xlsx")
        self._run(converter.pdf_to_excel, path, out)


class PdfToPdfAPanel(BasePanel):
    TITLE_KEY = "pdf_to_pdfa"
    DESC_KEY  = "pdf_to_pdfa_desc"
    ICON      = "A"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        _gs_badge(card)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_pdfa')}.pdf")
        # Pass self (the panel widget) as parent for the GS install dialog
        self._run(converter.pdf_to_pdfa, path, out, self)
