import json
import os
import sys

_DEFAULT = {
    "language": "en",
    "output_folder": os.path.join(os.path.expanduser("~"), "PDF_Toolkit_Output"),
}


def _config_path():
    if getattr(sys, "frozen", False):
        # Try next to the .exe first
        exe_dir   = os.path.dirname(sys.executable)
        candidate = os.path.join(exe_dir, "config.json")
        try:
            test = candidate + ".tmp"
            with open(test, "w") as f:
                f.write("x")
            os.remove(test)
            return candidate          # writable — use it
        except OSError:
            pass
        # Fallback: %APPDATA%\PDFToolkit\config.json
        appdata = os.environ.get("APPDATA", os.path.expanduser("~"))
        base = os.path.join(appdata, "PDFToolkit")
        os.makedirs(base, exist_ok=True)
        return os.path.join(base, "config.json")
    else:
        base = os.path.dirname(os.path.dirname(__file__))
        return os.path.join(base, "config.json")


def load() -> dict:
    path = _config_path()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            cfg = dict(_DEFAULT)
            cfg.update(data)
            return cfg
        except Exception:
            pass
    return dict(_DEFAULT)


def save(cfg: dict):
    path = _config_path()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception as e:
        print(f"Could not save config: {e}")


def ensure_output_folder(folder: str):
    os.makedirs(folder, exist_ok=True)
