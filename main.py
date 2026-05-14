import sys
import os

# Ensure project root is in path (needed for PyInstaller)
if getattr(sys, "frozen", False):
    base = os.path.dirname(sys.executable)
else:
    base = os.path.dirname(__file__)
sys.path.insert(0, base)

from utils import config as cfg_module
from utils.i18n import load_language
from ui.app import App


def main():
    cfg = cfg_module.load()
    load_language(cfg.get("language", "en"))
    cfg_module.ensure_output_folder(cfg["output_folder"])
    app = App(cfg)
    app.mainloop()


if __name__ == "__main__":
    main()
