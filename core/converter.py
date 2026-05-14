"""
Converter core — zero external binary dependencies for the user.
All error messages use t() for bilingual support.
"""

import os
import sys
import io
import subprocess
import fitz  # pymupdf
from PIL import Image


def _t(key, **kwargs):
    from utils.i18n import t
    s = t(key)
    return s.format(**kwargs) if kwargs else s


def _is_windows() -> bool:
    return sys.platform == "win32"


def _win32_word_to_pdf(input_path: str, output_path: str) -> str:
    import win32com.client, pythoncom
    pythoncom.CoInitialize()
    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(input_path))
        doc.SaveAs(os.path.abspath(output_path), FileFormat=17)
        doc.Close(False)
        word.Quit()
    finally:
        pythoncom.CoUninitialize()
    return output_path


def _win32_excel_to_pdf(input_path: str, output_path: str) -> str:
    import win32com.client, pythoncom
    pythoncom.CoInitialize()
    try:
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        wb = excel.Workbooks.Open(os.path.abspath(input_path))
        wb.ExportAsFixedFormat(0, os.path.abspath(output_path))
        wb.Close(False)
        excel.Quit()
    finally:
        pythoncom.CoUninitialize()
    return output_path


def _win32_ppt_to_pdf(input_path: str, output_path: str) -> str:
    import win32com.client, pythoncom
    pythoncom.CoInitialize()
    try:
        ppt = win32com.client.Dispatch("PowerPoint.Application")
        prs = ppt.Presentations.Open(os.path.abspath(input_path),
                                     WithWindow=False)
        prs.SaveAs(os.path.abspath(output_path), 32)
        prs.Close()
        ppt.Quit()
    finally:
        pythoncom.CoUninitialize()
    return output_path


# ── To PDF ───────────────────────────────────────────────────────────────────

def images_to_pdf(image_paths: list, output_path: str) -> str:
    imgs = [Image.open(p).convert("RGB") for p in image_paths]
    if not imgs:
        raise ValueError(_t("err_no_images"))
    imgs[0].save(output_path, save_all=True, append_images=imgs[1:])
    return output_path


def word_to_pdf(input_path: str, output_folder: str) -> str:
    out = os.path.join(output_folder,
                       os.path.splitext(os.path.basename(input_path))[0] + ".pdf")
    if _is_windows():
        try:
            return _win32_word_to_pdf(input_path, out)
        except Exception as e:
            raise RuntimeError(f"{_t('err_word')}\n\n{e}")
    raise RuntimeError(_t("err_no_office"))


def ppt_to_pdf(input_path: str, output_folder: str) -> str:
    out = os.path.join(output_folder,
                       os.path.splitext(os.path.basename(input_path))[0] + ".pdf")
    if _is_windows():
        try:
            return _win32_ppt_to_pdf(input_path, out)
        except Exception as e:
            raise RuntimeError(f"{_t('err_ppt')}\n\n{e}")
    raise RuntimeError(_t("err_no_office"))


def excel_to_pdf(input_path: str, output_folder: str) -> str:
    out = os.path.join(output_folder,
                       os.path.splitext(os.path.basename(input_path))[0] + ".pdf")
    if _is_windows():
        try:
            return _win32_excel_to_pdf(input_path, out)
        except Exception as e:
            raise RuntimeError(f"{_t('err_excel')}\n\n{e}")
    raise RuntimeError(_t("err_no_office"))



# ── From PDF — all via pymupdf, no Poppler ────────────────────────────────────

def pdf_to_jpg(input_path: str, output_folder: str, dpi: int = 150) -> str:
    doc = fitz.open(input_path)
    base = os.path.splitext(os.path.basename(input_path))[0]
    scale = dpi / 72.0
    mat = fitz.Matrix(scale, scale)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat, alpha=False)
        pix.save(os.path.join(output_folder, f"{base}_page{i+1}.jpg"))
    doc.close()
    return output_folder


def pdf_to_word(input_path: str, output_path: str) -> str:
    from pdf2docx import Converter
    cv = Converter(input_path)
    cv.convert(output_path, start=0, end=None)
    cv.close()
    return output_path


def pdf_to_ppt(input_path: str, output_path: str, dpi: int = 150) -> str:
    from pptx import Presentation
    from pptx.util import Inches
    doc = fitz.open(input_path)
    scale = dpi / 72.0
    mat = fitz.Matrix(scale, scale)
    prs = Presentation()
    prs.slide_width  = Inches(10)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(
            io.BytesIO(pix.tobytes("png")), 0, 0,
            width=prs.slide_width, height=prs.slide_height)
    doc.close()
    prs.save(output_path)
    return output_path


def pdf_to_excel(input_path: str, output_path: str) -> str:
    import pdfplumber
    import pandas as pd
    all_tables = []
    with pdfplumber.open(input_path) as pdf:
        for page in pdf.pages:
            for tbl in page.extract_tables():
                if tbl:
                    all_tables.append(tbl)
    if not all_tables:
        raise ValueError(_t("err_no_tables"))
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for i, tbl in enumerate(all_tables):
            headers = tbl[0] if tbl[0] else [f"Col{j}" for j in range(len(tbl[0]))]
            pd.DataFrame(tbl[1:], columns=headers).to_excel(
                writer, sheet_name=f"Table_{i+1}", index=False)
    return output_path


def pdf_to_pdfa(input_path: str, output_path: str, parent_window=None) -> str:
    from utils.ghostscript import find_ghostscript, prompt_and_install
    gs = find_ghostscript()
    if not gs:
        if not prompt_and_install(parent_window):
            raise RuntimeError(_t("gs_required_err"))
        gs = find_ghostscript()
        if not gs:
            raise RuntimeError(_t("gs_not_found_err"))
    cmd = [
        gs, "-dPDFA=2", "-dBATCH", "-dNOPAUSE", "-dNOOUTERSAVE",
        "-sDEVICE=pdfwrite", "-dPDFACompatibilityPolicy=1",
        f"-sOutputFile={output_path}", input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return output_path
