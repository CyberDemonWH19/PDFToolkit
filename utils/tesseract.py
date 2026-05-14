"""
Tesseract auto-download/install + language pack downloader for Windows.

Language packs are downloaded in PARALLEL (all at once) to a temp folder
that needs no admin rights, then copied to tessdata/ with a single UAC
elevation using ctypes ShellExecuteW — no .bat file needed.
"""

import os
import shutil
import threading
import time
import tempfile
import ctypes
import tkinter as tk
from tkinter import ttk
import urllib.request
import concurrent.futures

TESSERACT_VERSION   = "5.4.0"
TESSERACT_URL       = (
    "https://github.com/UB-Mannheim/tesseract/releases/download/"
    "v5.4.0.20240606/tesseract-ocr-w64-setup-5.4.0.20240606.exe"
)
TESSERACT_FILENAME  = "tesseract_installer.exe"

ALL_LANGS     = ["eng", "spa", "fra", "deu", "por", "ita", "chi_sim"]
TESSDATA_BASE = "https://github.com/tesseract-ocr/tessdata/raw/main/{lang}.traineddata"

_SEARCH_PATHS = [
    r"C:\Program Files\Tesseract-OCR",
    r"C:\Program Files (x86)\Tesseract-OCR",
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def find_tesseract() -> str | None:
    p = shutil.which("tesseract")
    if p:
        return p
    for folder in _SEARCH_PATHS:
        candidate = os.path.join(folder, "tesseract.exe")
        if os.path.isfile(candidate):
            return candidate
    return None


def _tessdata_dir(tess_exe: str) -> str:
    return os.path.join(os.path.dirname(tess_exe), "tessdata")


def _set_tesseract_cmd(path: str):
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = path
    except ImportError:
        pass


def _shell_execute_elevated(program: str, args: str) -> int:
    """
    Run program with args elevated via UAC (ShellExecuteW runas).
    Returns the ShellExecute return value (> 32 = success).
    """
    return ctypes.windll.shell32.ShellExecuteW(
        None, "runas", program, args, None, 0  # SW_HIDE
    )


# ── Public entry point ────────────────────────────────────────────────────────

def ensure_tesseract(parent_window) -> bool:
    from utils.i18n import t

    path = find_tesseract()

    if not path:
        import tkinter.messagebox as mb
        if not mb.askyesno(t("tess_title"),
                           t("tess_prompt").format(version=TESSERACT_VERSION),
                           parent=parent_window):
            return False
        if not _download_and_install(parent_window):
            return False
        path = find_tesseract()
        if not path:
            return False

    _set_tesseract_cmd(path)
    _ensure_all_lang_packs(path, parent_window)
    return True


# ── Language packs ────────────────────────────────────────────────────────────

def _ensure_all_lang_packs(tess_exe: str, parent_window):
    from utils.i18n import t

    tessdata = _tessdata_dir(tess_exe)
    missing  = [lang for lang in ALL_LANGS
                if not os.path.isfile(os.path.join(tessdata,
                                                    f"{lang}.traineddata"))]
    if not missing:
        return

    # ── Progress window ──
    prog_win = tk.Toplevel(parent_window)
    prog_win.title(t("tess_langpack_title"))
    prog_win.geometry("480x150")
    prog_win.resizable(False, False)
    prog_win.grab_set()
    prog_win.configure(bg="#1a1d23")

    tk.Label(prog_win, text=t("tess_langpack_label"),
             font=("Segoe UI", 10), bg="#1a1d23", fg="#c8ccd4").pack(pady=(20, 6))

    style = ttk.Style()
    style.configure("Lang.Horizontal.TProgressbar",
                    troughcolor="#252830", background="#22c55e", thickness=6)
    bar = ttk.Progressbar(prog_win, mode="determinate", length=420,
                          maximum=len(missing),
                          style="Lang.Horizontal.TProgressbar")
    bar.pack(pady=4)

    status_var = tk.StringVar(value="")
    tk.Label(prog_win, textvariable=status_var,
             font=("Segoe UI", 8), bg="#1a1d23", fg="#6b7280").pack()
    count_var  = tk.StringVar(value=f"0 / {len(missing)}")
    tk.Label(prog_win, textvariable=count_var,
             font=("Segoe UI", 8, "bold"), bg="#1a1d23", fg="#3b82f6").pack()

    completed  = [0]
    lock       = threading.Lock()
    errors     = {}
    tmp_dir    = tempfile.mkdtemp(prefix="pdftoolkit_tessdata_")
    downloaded = {}   # lang -> tmp_path

    def _download_one(lang: str):
        dest = os.path.join(tmp_dir, f"{lang}.traineddata")
        try:
            urllib.request.urlretrieve(
                TESSDATA_BASE.format(lang=lang), dest)
            downloaded[lang] = dest
        except Exception as e:
            errors[lang] = str(e)
        with lock:
            completed[0] += 1
            n = completed[0]
        # Update UI from main thread
        prog_win.after(0, lambda: _update_ui(n))

    def _update_ui(n: int):
        bar["value"] = n
        count_var.set(f"{n} / {len(missing)}")
        status_var.set(
            f"{t('tess_langpack_downloading')} ({n}/{len(missing)})...")

    def _work():
        status_var.set(t("tess_langpack_downloading") + "...")

        # Download all missing packs IN PARALLEL
        with concurrent.futures.ThreadPoolExecutor(
                max_workers=len(missing)) as executor:
            executor.map(_download_one, missing)

        # Single UAC elevation to copy everything at once
        if downloaded:
            status_var.set(t("tess_uac_waiting"))
            _copy_elevated(list(downloaded.values()), tessdata)

        # Cleanup temp
        shutil.rmtree(tmp_dir, ignore_errors=True)
        prog_win.after(0, _done)

    def _done():
        prog_win.destroy()
        if errors:
            import tkinter.messagebox as mb
            mb.showwarning(
                t("tess_langpack_warn_title"),
                t("tess_langpack_warn_msg") + "\n\n" +
                "\n".join(f"{k}: {v}" for k, v in errors.items())
            )

    threading.Thread(target=_work, daemon=True).start()
    prog_win.wait_window()


def _copy_elevated(src_files: list, dest_dir: str):
    """
    Copy files to a protected folder using a single UAC elevation.
    Uses Python itself (sys.executable) with an inline script — no .bat needed.
    """
    import sys
    import json

    # Build a tiny inline Python script that does the copy
    # Pass data via a temp JSON file to avoid command-line length limits
    tmp_json = tempfile.mktemp(suffix=".json")
    with open(tmp_json, "w") as f:
        json.dump({"files": src_files, "dest": dest_dir}, f)

    # Inline script: reads the JSON and copies the files
    inline = (
        "import json, shutil, sys; "
        f"d=json.load(open({repr(tmp_json)})); "
        "[shutil.copy2(f, d['dest']) for f in d['files']]; "
        f"__import__('os').remove({repr(tmp_json)})"
    )

    # Single ShellExecuteW("runas") — one UAC prompt for all files
    ret = _shell_execute_elevated(sys.executable, f'-c "{inline}"')

    if ret <= 32:
        # UAC denied or failed — try direct copy as fallback (may fail silently)
        for src in src_files:
            try:
                shutil.copy2(src, dest_dir)
            except Exception:
                pass
        return

    # Wait for files to appear (up to 60 s)
    for _ in range(60):
        time.sleep(1)
        if all(os.path.isfile(os.path.join(dest_dir, os.path.basename(s)))
               for s in src_files):
            break

    try:
        os.remove(tmp_json)
    except Exception:
        pass


# ── Tesseract installer ───────────────────────────────────────────────────────

def _download_and_install(parent) -> bool:
    from utils.i18n import t
    tmp_dir        = tempfile.mkdtemp()
    installer_path = os.path.join(tmp_dir, TESSERACT_FILENAME)

    prog_win = tk.Toplevel(parent)
    prog_win.title(t("tess_installing_title"))
    prog_win.geometry("460x150")
    prog_win.resizable(False, False)
    prog_win.grab_set()
    prog_win.configure(bg="#1a1d23")

    tk.Label(prog_win, text=t("tess_installing_label"),
             font=("Segoe UI", 10), bg="#1a1d23", fg="#c8ccd4").pack(pady=(22, 8))

    style = ttk.Style()
    style.configure("Tess.Horizontal.TProgressbar",
                    troughcolor="#252830", background="#3b82f6", thickness=6)
    bar = ttk.Progressbar(prog_win, mode="indeterminate", length=400,
                          style="Tess.Horizontal.TProgressbar")
    bar.pack(pady=4)

    status_var = tk.StringVar(value=t("tess_connecting"))
    tk.Label(prog_win, textvariable=status_var,
             font=("Segoe UI", 8), bg="#1a1d23", fg="#6b7280").pack()
    tk.Label(prog_win, text=t("tess_uac_note"),
             font=("Segoe UI", 8, "italic"),
             bg="#1a1d23", fg="#4b5563").pack(pady=(2, 0))
    bar.start(12)

    success   = [False]
    error_msg = [None]

    def _work():
        try:
            status_var.set(t("tess_downloading"))
            urllib.request.urlretrieve(TESSERACT_URL, installer_path)
            status_var.set(t("tess_uac_waiting"))

            ret = _shell_execute_elevated(installer_path, "/S")
            if ret <= 32:
                error_msg[0] = "uac_denied" if ret == 5 else f"ShellExecute: {ret}"
            else:
                for _ in range(120):
                    time.sleep(1)
                    if find_tesseract():
                        success[0] = True
                        break
                if not success[0]:
                    error_msg[0] = "timeout"
        except Exception as e:
            error_msg[0] = str(e)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            prog_win.after(0, _done)

    def _done():
        bar.stop()
        prog_win.destroy()
        import tkinter.messagebox as mb
        if success[0]:
            mb.showinfo(t("tess_success_title"), t("tess_success_msg"))
        else:
            err = error_msg[0]
            if err == "uac_denied":
                mb.showwarning(t("tess_uac_denied_title"), t("tess_uac_denied_msg"))
            else:
                mb.showerror(t("tess_fail_title"),
                             t("tess_fail_msg").format(error=err))

    threading.Thread(target=_work, daemon=True).start()
    prog_win.wait_window()
    return success[0]
