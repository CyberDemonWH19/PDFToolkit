import os
import pypdf
from pypdf import PdfWriter, PdfReader
from pypdf.generic import NameObject


def rotate_pdf(input_path: str, output_path: str, degrees: int) -> str:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(degrees)
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def insert_page_numbers(input_path: str, output_path: str,
                        position: str = "bottom_center",
                        font_size: int = 12) -> str:
    try:
        import fitz  # pymupdf
    except ImportError:
        raise RuntimeError("pymupdf (fitz) is required for this feature.")

    doc = fitz.open(input_path)
    for i, page in enumerate(doc):
        text = str(i + 1)
        r = page.rect
        positions = {
            "bottom_center": fitz.Point(r.width / 2, r.height - 20),
            "bottom_right":  fitz.Point(r.width - 40, r.height - 20),
            "bottom_left":   fitz.Point(20, r.height - 20),
            "top_center":    fitz.Point(r.width / 2, 20),
        }
        pt = positions.get(position, positions["bottom_center"])
        page.insert_text(pt, text, fontsize=font_size, color=(0, 0, 0))
    doc.save(output_path)
    return output_path


def add_watermark_text(input_path: str, output_path: str,
                       text: str, opacity: float = 0.3,
                       position: str = "center") -> str:
    try:
        import fitz
    except ImportError:
        raise RuntimeError("pymupdf (fitz) is required for this feature.")

    doc = fitz.open(input_path)
    for page in doc:
        r = page.rect
        font_size = min(r.width, r.height) // 10
        pos_map = {
            "center":       fitz.Point(r.width / 2, r.height / 2),
            "top_left":     fitz.Point(20, 40),
            "bottom_right": fitz.Point(r.width - 20, r.height - 20),
        }
        pt = pos_map.get(position, pos_map["center"])
        page.insert_text(pt, text, fontsize=font_size,
                         color=(0.5, 0.5, 0.5), overlay=True)
    doc.save(output_path)
    return output_path


def crop_pdf(input_path: str, output_path: str,
             left: float, right: float, top: float, bottom: float) -> str:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for page in reader.pages:
        mb = page.mediabox
        page.mediabox.lower_left  = (mb.left + left,   mb.bottom + bottom)
        page.mediabox.upper_right = (mb.right - right, mb.top - top)
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def fill_form(input_path: str, output_path: str, fields: dict) -> str:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    writer.append(reader)
    writer.update_page_form_field_values(writer.pages[0], fields)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def get_form_fields(input_path: str) -> dict:
    reader = PdfReader(input_path)
    fields = reader.get_fields()
    return fields or {}


def annotate_pdf(input_path: str, output_path: str,
                 annotations: list) -> str:
    """annotations: list of dicts with keys: type, page, x, y, text, color"""
    try:
        import fitz
    except ImportError:
        raise RuntimeError("pymupdf (fitz) is required for annotations.")

    doc = fitz.open(input_path)
    for ann in annotations:
        page = doc[ann.get("page", 0)]
        atype = ann.get("type", "text")
        x, y = ann.get("x", 100), ann.get("y", 100)
        text = ann.get("text", "")
        color = ann.get("color", (1, 1, 0))  # yellow default
        if atype == "text":
            page.insert_text(fitz.Point(x, y), text, color=(0, 0, 0))
        elif atype == "highlight":
            rect = fitz.Rect(x, y, x + 200, y + 20)
            page.add_highlight_annot(rect)
        elif atype == "rect":
            rect = fitz.Rect(x, y, x + 100, y + 50)
            page.draw_rect(rect, color=color, width=2)
    doc.save(output_path)
    return output_path
