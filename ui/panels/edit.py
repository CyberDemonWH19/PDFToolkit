import tkinter as tk
from tkinter import messagebox
import os
from ui.base_panel import (BasePanel, BG_CARD, BG_INPUT, FG, FG_DIM,
                            ACCENT, FONT_LABEL, FONT_SMALL)
from utils.i18n import t
from core import editor


class RotatePanel(BasePanel):
    TITLE_KEY = "rotate"
    DESC_KEY  = "rotate_desc"
    ICON      = "↻"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

        self._degrees = tk.IntVar(value=90)
        tk.Label(card, text=t("rotate_desc"),
                 font=FONT_LABEL, bg=BG_CARD, fg=FG_DIM).pack(
            anchor="w", pady=(8, 4))

        btn_row = tk.Frame(card, bg=BG_CARD)
        btn_row.pack(anchor="w")
        for deg, lbl in [(90, "90° ↻"), (180, "180° ↕"), (270, "90° ↺")]:
            tk.Radiobutton(btn_row, text=lbl, variable=self._degrees, value=deg,
                           font=FONT_LABEL, bg=BG_CARD, fg=FG,
                           selectcolor=BG_INPUT, activebackground=BG_CARD,
                           relief="flat", highlightthickness=0
                           ).pack(side="left", padx=(0, 16))

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder,
                            f"{base}_{t('suffix_rotated')}{self._degrees.get()}.pdf")
        self._run(editor.rotate_pdf, path, out, self._degrees.get())


class PageNumbersPanel(BasePanel):
    TITLE_KEY = "page_numbers"
    DESC_KEY  = "page_numbers_desc"
    ICON      = "#"

    POSITIONS = [
        ("bottom_center", "Bottom Center"),
        ("bottom_right",  "Bottom Right"),
        ("bottom_left",   "Bottom Left"),
        ("top_center",    "Top Center"),
    ]

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._pos = self._radio_group(
            card, "position",
            options=self.POSITIONS,
            default="bottom_center",
        )
        self._font_size = self._spinbox(card, "font_size", 6, 36, 12)

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_numbered')}.pdf")
        self._run(editor.insert_page_numbers, path, out,
                  self._pos.get(), self._font_size.get())


class WatermarkPanel(BasePanel):
    TITLE_KEY = "watermark"
    DESC_KEY  = "watermark_desc"
    ICON      = "◌"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._text_var = self._text_input(card, "watermark_text", "CONFIDENTIAL")

        # Opacity slider
        tk.Label(card, text=t("opacity"), font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_DIM).pack(anchor="w", pady=(8, 2))
        slider_row = tk.Frame(card, bg=BG_CARD)
        slider_row.pack(fill="x")
        self._opacity = tk.DoubleVar(value=0.3)
        tk.Scale(slider_row, variable=self._opacity, from_=0.05, to=1.0,
                 resolution=0.05, orient="horizontal",
                 bg=BG_CARD, fg=FG, troughcolor=BG_INPUT,
                 highlightthickness=0, font=FONT_SMALL,
                 sliderrelief="flat", bd=0).pack(fill="x")

        self._pos = self._radio_group(
            card, "wm_position",
            options=[("center","Center"), ("top_left","Top Left"),
                     ("bottom_right","Bottom Right")],
            default="center",
        )

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_watermarked')}.pdf")
        self._run(editor.add_watermark_text, path, out,
                  self._text_var.get(), self._opacity.get(), self._pos.get())


class CropPanel(BasePanel):
    TITLE_KEY = "crop"
    DESC_KEY  = "crop_desc"
    ICON      = "⊡"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)

        tk.Label(card, text=t("crop_hint"),
                 font=FONT_LABEL, bg=BG_CARD, fg=FG_DIM).pack(
            anchor="w", pady=(8, 4))

        grid = tk.Frame(card, bg=BG_CARD)
        grid.pack(anchor="w")
        self._margins = {}
        for i, (key, lbl) in enumerate([
            ("left",   t("margin_left")),
            ("right",  t("margin_right")),
            ("top",    t("margin_top")),
            ("bottom", t("margin_bottom")),
        ]):
            tk.Label(grid, text=lbl, font=FONT_SMALL,
                     bg=BG_CARD, fg=FG_DIM).grid(
                row=i//2, column=(i%2)*2, sticky="w", padx=(0, 6), pady=4)
            var = tk.DoubleVar(value=0)
            sp = tk.Spinbox(grid, from_=0, to=500, textvariable=var, width=7,
                            bg=BG_INPUT, fg=FG, relief="flat",
                            font=FONT_SMALL,
                            highlightthickness=1,
                            highlightcolor=ACCENT,
                            highlightbackground="#2d3139")
            sp.grid(row=i//2, column=(i%2)*2+1, padx=(0, 20), pady=4, ipady=3)
            self._margins[key] = var

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_cropped')}.pdf")
        self._run(editor.crop_pdf, path, out,
                  self._margins["left"].get(), self._margins["right"].get(),
                  self._margins["top"].get(), self._margins["bottom"].get())


class AnnotatePanel(BasePanel):
    TITLE_KEY = "annotate"
    DESC_KEY  = "annotate_desc"
    ICON      = "✎"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._text_var = self._text_input(card, "watermark_text", "Annotation text")
        self._page_var = self._spinbox(card, "pages_label", 1, 9999, 1)

        tk.Label(card, text=t("annotate_hint"),
                 font=FONT_SMALL, bg=BG_CARD, fg=FG_DIM,
                 wraplength=400).pack(anchor="w", pady=(6, 0))

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_annotated')}.pdf")
        annotations = [{
            "type": "text",
            "page": max(0, self._page_var.get() - 1),
            "x": 100, "y": 100,
            "text": self._text_var.get(),
        }]
        self._run(editor.annotate_pdf, path, out, annotations)


class FormsPanel(BasePanel):
    TITLE_KEY = "forms"
    DESC_KEY  = "forms_desc"
    ICON      = "≡"

    def _build(self):
        self._field_vars = {}
        card = self._card()
        self._file_var = self._file_picker(card)

        tk.Button(card, text=f"⟳  {t('load_fields')}",
                  font=FONT_SMALL, bg="#1e3a5f", fg=ACCENT,
                  relief="flat", padx=10, pady=6, cursor="hand2",
                  command=self._load_fields).pack(anchor="w", pady=(8, 4))

        self._fields_frame = tk.Frame(card, bg=BG_CARD)
        self._fields_frame.pack(fill="x")

    def _load_fields(self):
        path = self._file_var.get()
        if not path: return
        try:
            fields = editor.get_form_fields(path)
            for w in self._fields_frame.winfo_children():
                w.destroy()
            self._field_vars = {}
            if not fields:
                tk.Label(self._fields_frame, text=t("forms_no_fields"),
                         font=FONT_SMALL, bg=BG_CARD, fg=FG_DIM).pack()
                return
            for name in fields:
                row = tk.Frame(self._fields_frame, bg=BG_CARD)
                row.pack(fill="x", pady=3)
                tk.Label(row, text=name, width=22, anchor="w",
                         font=FONT_SMALL, bg=BG_CARD, fg=FG_DIM).pack(
                    side="left")
                var = tk.StringVar()
                tk.Entry(row, textvariable=var, bg=BG_INPUT, fg=FG,
                         insertbackground=FG, relief="flat",
                         font=FONT_SMALL,
                         highlightthickness=1,
                         highlightcolor=ACCENT,
                         highlightbackground="#2d3139").pack(
                    side="left", fill="x", expand=True, ipady=4)
                self._field_vars[name] = var
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out  = os.path.join(self.app.output_folder, f"{base}_{t('suffix_filled')}.pdf")
        field_data = {k: v.get() for k, v in self._field_vars.items()}
        self._run(editor.fill_form, path, out, field_data)
