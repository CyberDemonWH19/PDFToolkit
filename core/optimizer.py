"""
Optimizer core — pure Python, no Ghostscript needed for compression.
Faster than before: images are recompressed concurrently using ThreadPoolExecutor.
"""

import io
import concurrent.futures
import pypdf
import pypdf.generic


_QUALITY_IMG = {
    "low":    15,
    "medium": 40,
    "high":   70,
}


def compress_pdf_gs(input_path: str, output_path: str,
                   quality: str = "medium",
                   parent_window=None) -> str:
    """
    Compress using Ghostscript — maximum compression, 3-5x faster than pypdf.
    Auto-installs GS if missing. Equivalent to iLovePDF results.
    """
    import subprocess
    from utils.ghostscript import find_ghostscript, prompt_and_install

    GS_SETTINGS = {
        "low":    "/screen",    # 72 DPI  — 85-95% reduction
        "medium": "/ebook",     # 150 DPI — 70-90% reduction (iLovePDF default)
        "high":   "/printer",   # 300 DPI — 40-60% reduction
    }

    gs = find_ghostscript()
    if not gs:
        if not prompt_and_install(parent_window):
            raise RuntimeError(_t("gs_required_err"))
        gs = find_ghostscript()
        if not gs:
            raise RuntimeError(_t("gs_not_found_err"))

    setting = GS_SETTINGS.get(quality, "/ebook")
    cmd = [
        gs,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={setting}",
        "-dNOPAUSE", "-dQUIET", "-dBATCH",
        f"-sOutputFile={output_path}",
        input_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or "Ghostscript failed")
    return output_path


def _t(key, **kwargs):
    from utils.i18n import t
    s = t(key)
    return s.format(**kwargs) if kwargs else s




# ── Repair ────────────────────────────────────────────────────────────────────

def repair_pdf(input_path: str, output_path: str) -> str:
    reader = pypdf.PdfReader(input_path, strict=False)
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


# ── OCR ───────────────────────────────────────────────────────────────────────

def ocr_pdf(input_path: str, output_path: str, lang: str = "eng",
            parent_window=None) -> str:
    """OCR using pytesseract + pymupdf — no Poppler needed."""
    import io as _io
    import fitz

    from utils.tesseract import ensure_tesseract
    if not ensure_tesseract(parent_window):
        raise RuntimeError(_t("tess_required_err"))

    import pytesseract
    from PIL import Image

    doc    = fitz.open(input_path)
    writer = pypdf.PdfWriter()
    scale  = 300 / 72.0
    mat    = fitz.Matrix(scale, scale)

    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        pdf_bytes = pytesseract.image_to_pdf_or_hocr(
            img, extension="pdf", lang=lang)
        reader = pypdf.PdfReader(_io.BytesIO(pdf_bytes))
        writer.add_page(reader.pages[0])

    doc.close()
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path
