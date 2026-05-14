"""
Ghostscript auto-download and silent install helper for Windows.
Uses ShellExecuteW("runas") to trigger the UAC elevation dialog.
All user-facing strings use t() for bilingual support.
"""

import os
import shutil
import threading
import time
import tkinter as tk
from tkinter import ttk
import urllib.request

GS_VERSION            = "10.03.1"
GS_INSTALLER_URL      = (
    "https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/"
    "gs10031/gs10031w64.exe"
)
GS_INSTALLER_FILENAME = "gs_installer.exe"

_SEARCH_ROOTS = [
    r"C:\Program Files\gs",
    r"C:\Program Files (x86)\gs",
]


def find_ghostscript() -> str | None:
    """Return path to gs binary or None."""
    for name in ["gswin64c", "gswin32c", "gs"]:
        p = shutil.which(name)
        if p:
            return p
    for root in _SEARCH_ROOTS:
        if os.path.isdir(root):
            for sub in sorted(os.listdir(root), reverse=True):
                for exe in ["gswin64c.exe", "gswin32c.exe"]:
                    candidate = os.path.join(root, sub, "bin", exe)
                    if os.path.isfile(candidate):
                        return candidate
    return None


def prompt_and_install(parent_window) -> bool:
    from utils.i18n import t
    if find_ghostscript():
        return True

    import tkinter.messagebox as mb
    answer = mb.askyesno(
        t("gs_title"),
        t("gs_prompt").format(version=GS_VERSION),
        parent=parent_window,
    )
    if not answer:
        return False
    return _download_and_install(parent_window)


def _run_elevated(installer_path: str) -> tuple[bool, str | None]:
    """
    Launch the GS installer with UAC elevation via ShellExecuteW("runas").
    Returns (success, error_message).
    """
    import ctypes

    ret = ctypes.windll.shell32.ShellExecuteW(
        None, "runas", installer_path, "/S", None, 1
    )

    if ret <= 32:
        if ret == 5:
            return False, "uac_denied"
        return False, f"ShellExecute error code: {ret}"

    # Poll until GS binary appears or timeout (120 s)
    for _ in range(120):
        time.sleep(1)
        if find_ghostscript():
            return True, None

    return bool(find_ghostscript()), "timeout"


def _download_and_install(parent) -> bool:
    from utils.i18n import t
    import tempfile

    tmp_dir = tempfile.mkdtemp()
    installer_path = os.path.join(tmp_dir, GS_INSTALLER_FILENAME)

    prog_win = tk.Toplevel(parent)
    prog_win.title(t("gs_installing_title"))
    prog_win.geometry("460x150")
    prog_win.resizable(False, False)
    prog_win.grab_set()
    prog_win.configure(bg="#1a1d23")

    tk.Label(prog_win, text=t("gs_installing_label"),
             font=("Segoe UI", 10), bg="#1a1d23", fg="#c8ccd4").pack(pady=(22, 8))

    style = ttk.Style()
    style.configure("GS.Horizontal.TProgressbar",
                    troughcolor="#252830", background="#3b82f6", thickness=6)
    bar = ttk.Progressbar(prog_win, mode="indeterminate", length=400,
                          style="GS.Horizontal.TProgressbar")
    bar.pack(pady=4)

    status_var = tk.StringVar(value=t("gs_connecting"))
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
            status_var.set(t("gs_downloading"))
            urllib.request.urlretrieve(GS_INSTALLER_URL, installer_path)
            status_var.set(t("gs_installing"))
            ok, err = _run_elevated(installer_path)
            if ok:
                success[0] = True
            else:
                error_msg[0] = err
        except Exception as e:
            error_msg[0] = str(e)
        finally:
            try:
                os.remove(installer_path)
                os.rmdir(tmp_dir)
            except Exception:
                pass
            prog_win.after(0, _done)

    def _done():
        bar.stop()
        prog_win.destroy()
        import tkinter.messagebox as mb
        if success[0]:
            mb.showinfo(t("gs_success_title"), t("gs_success_msg"))
        else:
            err = error_msg[0]
            if err == "uac_denied":
                mb.showwarning(
                    t("tess_uac_denied_title"),
                    t("tess_uac_denied_msg"),
                )
            else:
                mb.showerror(
                    t("gs_fail_title"),
                    t("gs_fail_msg").format(error=err),
                )

    threading.Thread(target=_work, daemon=True).start()
    prog_win.wait_window()
    return success[0]
