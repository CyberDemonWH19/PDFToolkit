import tkinter as tk
from tkinter import filedialog, messagebox
import os
from ui.base_panel import BasePanel, BG_CARD, BG_INPUT, FG, FG_DIM, ACCENT, BORDER, FONT_LABEL, FONT_SMALL, _SmallButton
from utils.i18n import t
from core import organizer


class MergePanel(BasePanel):
    TITLE_KEY = "merge"
    DESC_KEY  = "merge_desc"
    ICON      = "⊞"

    def _build(self):
        self._files = []
        card = self._card()

        self._lb = self._listbox_with_controls(
            card,
            add_cmd=self._add,
            remove_cmd=self._remove,
            up_cmd=self._up,
            down_cmd=self._down,
            height=7,
        )

    def _add(self):
        paths = filedialog.askopenfilenames(
            filetypes=[("PDF files", "*.pdf")])
        for p in paths:
            self._files.append(p)
            self._lb.insert("end", f"  📄  {os.path.basename(p)}")

    def _remove(self):
        sel = self._lb.curselection()
        if sel:
            self._files.pop(sel[0])
            self._lb.delete(sel[0])

    def _up(self):
        sel = self._lb.curselection()
        if sel and sel[0] > 0:
            i = sel[0]
            self._files[i-1], self._files[i] = self._files[i], self._files[i-1]
            txt = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i-1, txt); self._lb.select_set(i-1)

    def _down(self):
        sel = self._lb.curselection()
        if sel and sel[0] < len(self._files)-1:
            i = sel[0]
            self._files[i], self._files[i+1] = self._files[i+1], self._files[i]
            txt = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i+1, txt); self._lb.select_set(i+1)

    def _process(self):
        if len(self._files) < 2:
            messagebox.showwarning(t("error"), t("no_files"))
            return
        out = os.path.join(self._output_folder(), f"{t('suffix_merged')}.pdf")
        self._run(organizer.merge_pdfs, self._files, out)

    def _output_folder(self):
        return self.app.output_folder


class SplitPanel(BasePanel):
    TITLE_KEY = "split"
    DESC_KEY  = "split_desc"
    ICON      = "✂"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._mode = tk.StringVar(value="every")

        mode_row = tk.Frame(card, bg=BG_CARD)
        mode_row.pack(fill="x", pady=(8, 0))
        for val, lbl in [("every", t("split_every")), ("range", t("page_range"))]:
            tk.Radiobutton(mode_row, text=lbl, variable=self._mode, value=val,
                           font=FONT_LABEL, bg=BG_CARD, fg=FG,
                           selectcolor=BG_INPUT, activebackground=BG_CARD,
                           relief="flat", highlightthickness=0
                           ).pack(side="left", padx=(0, 16))

        self._every_var = self._spinbox(card, "split_every", 1, 500, 1)
        self._range_var = self._text_input(card, "page_range", "1-3, 5, 7-9")

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        out = self.app.output_folder
        if self._mode.get() == "every":
            self._run(organizer.split_pdf, path, out, every_n=self._every_var.get())
        else:
            self._run(organizer.split_pdf, path, out, ranges=self._range_var.get())


class RemovePagesPanel(BasePanel):
    TITLE_KEY = "remove_pages"
    DESC_KEY  = "remove_pages_desc"
    ICON      = "✕"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._range_var = self._text_input(card, "page_range", "2, 4, 6-8")

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(self.app.output_folder, f"{base}_{t('suffix_removed')}.pdf")
        self._run(organizer.remove_pages, path, out, self._range_var.get())


class ExtractPagesPanel(BasePanel):
    TITLE_KEY = "extract_pages"
    DESC_KEY  = "extract_pages_desc"
    ICON      = "↑"

    def _build(self):
        card = self._card()
        self._file_var = self._file_picker(card)
        self._range_var = self._text_input(card, "page_range", "1-3, 5")

    def _process(self):
        path = self._file_var.get()
        if not path:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(self.app.output_folder, f"{base}_{t('suffix_extracted')}.pdf")
        self._run(organizer.extract_pages, path, out, self._range_var.get())


class ReorderPanel(BasePanel):
    TITLE_KEY = "reorder"
    DESC_KEY  = "reorder_desc"
    ICON      = "⇅"

    def _build(self):
        self._order = []
        card = self._card()
        self._file_var = self._file_picker(card)

        tk.Button(card, text=f"⟳  {t('load_pages')}",
                  font=FONT_SMALL, bg="#1e3a5f", fg=ACCENT,
                  relief="flat", padx=10, pady=6, cursor="hand2",
                  command=self._load).pack(anchor="w", pady=(8, 4))

        self._lb = self._listbox_with_controls(
            card,
            add_cmd=lambda: None,
            remove_cmd=lambda: None,
            up_cmd=self._up,
            down_cmd=self._down,
            height=7,
        )

    def _load(self):
        import pypdf
        path = self._file_var.get()
        if not path: return
        try:
            reader = pypdf.PdfReader(path)
            self._order = list(range(len(reader.pages)))
            self._lb.delete(0, "end")
            for i in self._order:
                self._lb.insert("end", f"  Page {i+1}")
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def _up(self):
        sel = self._lb.curselection()
        if sel and sel[0] > 0:
            i = sel[0]
            self._order[i-1], self._order[i] = self._order[i], self._order[i-1]
            txt = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i-1, txt); self._lb.select_set(i-1)

    def _down(self):
        sel = self._lb.curselection()
        if sel and sel[0] < len(self._order)-1:
            i = sel[0]
            self._order[i], self._order[i+1] = self._order[i+1], self._order[i]
            txt = self._lb.get(i); self._lb.delete(i)
            self._lb.insert(i+1, txt); self._lb.select_set(i+1)

    def _process(self):
        path = self._file_var.get()
        if not path or not self._order:
            messagebox.showwarning(t("error"), t("no_files")); return
        base = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(self.app.output_folder, f"{base}_{t('suffix_reordered')}.pdf")
        self._run(organizer.reorder_pages, path, out, self._order)


class ScanPanel(BasePanel):
    TITLE_KEY = "scan"
    DESC_KEY  = "scan_desc"
    ICON      = "◉"

    def _build(self):
        self._captured = []
        card = self._card()

        self._preview = tk.Label(card, text=f"[ {t('preview')} ]",
                                  bg=BG_INPUT, fg=FG_DIM,
                                  font=FONT_LABEL, width=40, height=10)
        self._preview.pack(fill="x", pady=(0, 8))

        tk.Button(card, text=f"📷  {t('capture')}",
                  font=FONT_SMALL, bg="#1e3a5f", fg=ACCENT,
                  relief="flat", padx=12, pady=6, cursor="hand2",
                  command=self._capture).pack()

        self._count_lbl = tk.Label(card, text=f"0 {t('frames_captured')}",
                                    font=FONT_SMALL, bg=BG_CARD, fg=FG_DIM)
        self._count_lbl.pack(pady=(6, 0))

    def _capture(self):
        try:
            import cv2
            from PIL import Image, ImageTk
            cap = cv2.VideoCapture(0)
            ret, frame = cap.read()
            cap.release()
            if ret:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                self._captured.append(img)
                tk_img = ImageTk.PhotoImage(img.resize((380, 214)))
                self._preview.configure(image=tk_img, text="")
                self._preview.image = tk_img
                self._count_lbl.config(
                    text=f"{len(self._captured)} {t('frames_captured')}")
        except Exception as e:
            messagebox.showerror(t("error"), str(e))

    def _process(self):
        if not self._captured:
            messagebox.showwarning(t("error"), t("no_files")); return
        out = os.path.join(self.app.output_folder, f"{t('suffix_scan')}.pdf")
        def _save():
            self._captured[0].save(out, save_all=True,
                                   append_images=self._captured[1:])
            return out
        self._run(_save)
