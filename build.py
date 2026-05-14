"""
PDF Toolkit — PyInstaller build script.
Run from the project root:  python build.py
"""

import os
import sys
import subprocess

def get_svttk_path() -> str:
    import sv_ttk
    return os.path.dirname(sv_ttk.__file__)

def main():
    svttk = get_svttk_path()
    print(f"sv_ttk path: {svttk}")

    sep = ";" if sys.platform == "win32" else ":"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "PDF_Toolkit",
        "--add-data", f"i18n{sep}i18n",
        "--add-data", f"{svttk}{sep}sv_ttk",
        "--hidden-import", "sv_ttk",
        "--hidden-import", "pypdf",
        "--hidden-import", "pypdf.generic",
        "--hidden-import", "fitz",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "pdf2docx",
        "--hidden-import", "pptx",
        "--hidden-import", "pdfplumber",
        "--hidden-import", "pytesseract",
        "--hidden-import", "win32com",
        "--hidden-import", "win32com.client",
        "--hidden-import", "pythoncom",
        "--hidden-import", "pandas",
        "--hidden-import", "openpyxl",
        "--hidden-import", "concurrent.futures",
        "--hidden-import", "fpdf",
        "main.py",
    ]

    print("\nRunning PyInstaller...\n")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n✅ Done! EXE is in the dist/ folder.")
    else:
        print("\n❌ Build failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
