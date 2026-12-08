"""Launcher desktop (.exe) untuk Smart Food Inventory & Supply Chain."""
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

from streamlit.web import cli as stcli


def _cari_port_bebas(mulai: int = 8501) -> int:
    for port in range(mulai, mulai + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return mulai


def _buka_jendela_aplikasi(port: int) -> None:
    url = f"http://127.0.0.1:{port}"
    # Tunggu sampai server lokal siap menerima koneksi
    for _ in range(60):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(0.25)

    # Prioritaskan Edge / Chrome dalam mode --app (tanpa tab & address bar)
    kandidat = [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for browser in kandidat:
        if browser and Path(browser).exists():
            subprocess.Popen([browser, f"--app={url}"])
            return
    webbrowser.open(url)


if __name__ == "__main__":
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    port = _cari_port_bebas(8501)
    threading.Thread(target=_buka_jendela_aplikasi, args=(port,), daemon=True).start()

    sys.argv = [
        "streamlit", "run", str(base / "app.py"),
        "--global.developmentMode=false",
        "--server.headless=true",
        "--server.address=127.0.0.1",
        f"--server.port={port}",
        "--browser.gatherUsageStats=false",
    ]
    sys.exit(stcli.main())

# Petunjuk dependensi statis agar PyInstaller otomatis membungkus seluruh paket yang dipakai app.py
if False:  # noqa: SIM223
    import lifelines  # noqa: F401
    import numpy  # noqa: F401
    import openpyxl  # noqa: F401
    import pandas  # noqa: F401
    import plotly  # noqa: F401
    import reportlab  # noqa: F401
    import reportlab.lib.colors  # noqa: F401
    import reportlab.lib.pagesizes  # noqa: F401
    import reportlab.lib.styles  # noqa: F401
    import reportlab.lib.units  # noqa: F401
    import reportlab.platypus  # noqa: F401
    import scipy.stats  # noqa: F401
    import statsmodels.stats.proportion  # noqa: F401
    import statsmodels.tsa.holtwinters  # noqa: F401
    import xlrd  # noqa: F401
