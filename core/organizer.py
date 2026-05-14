import os
import pypdf
from PIL import Image


def merge_pdfs(input_paths: list, output_path: str) -> str:
    writer = pypdf.PdfWriter()
    for path in input_paths:
        reader = pypdf.PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def split_pdf(input_path: str, output_folder: str, every_n: int = None,
              ranges: str = None) -> list:
    """Split by every_n pages OR by ranges string like '1-3,5,7-9'."""
    reader = pypdf.PdfReader(input_path)
    total = len(reader.pages)
    base = os.path.splitext(os.path.basename(input_path))[0]
    results = []

    if every_n and every_n > 0:
        chunks = [list(range(i, min(i + every_n, total)))
                  for i in range(0, total, every_n)]
    elif ranges:
        chunks = [_parse_ranges(ranges, total)]
    else:
        chunks = [[i] for i in range(total)]

    for idx, pages in enumerate(chunks):
        writer = pypdf.PdfWriter()
        for p in pages:
            writer.add_page(reader.pages[p])
        out = os.path.join(output_folder, f"{base}_part{idx+1}.pdf")
        with open(out, "wb") as f:
            writer.write(f)
        results.append(out)
    return results


def remove_pages(input_path: str, output_path: str, page_str: str) -> str:
    reader = pypdf.PdfReader(input_path)
    total = len(reader.pages)
    to_remove = set(_parse_ranges(page_str, total))
    writer = pypdf.PdfWriter()
    for i, page in enumerate(reader.pages):
        if i not in to_remove:
            writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def extract_pages(input_path: str, output_path: str, page_str: str) -> str:
    reader = pypdf.PdfReader(input_path)
    total = len(reader.pages)
    to_keep = _parse_ranges(page_str, total)
    writer = pypdf.PdfWriter()
    for i in to_keep:
        writer.add_page(reader.pages[i])
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def reorder_pages(input_path: str, output_path: str, order: list) -> str:
    """order: list of 0-based page indices in desired order."""
    reader = pypdf.PdfReader(input_path)
    writer = pypdf.PdfWriter()
    for i in order:
        writer.add_page(reader.pages[i])
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def images_to_pdf(image_paths: list, output_path: str) -> str:
    images = []
    for p in image_paths:
        img = Image.open(p).convert("RGB")
        images.append(img)
    if images:
        images[0].save(output_path, save_all=True, append_images=images[1:])
    return output_path


def _parse_ranges(range_str: str, total: int) -> list:
    """Parse '1,3,5-7' into 0-based page indices."""
    pages = []
    for part in range_str.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            pages.extend(range(int(a) - 1, int(b)))
        elif part.isdigit():
            pages.append(int(part) - 1)
    return [p for p in pages if 0 <= p < total]
