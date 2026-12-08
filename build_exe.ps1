# Skrip build 1 file tunggal SmartFoodInventory.exe (--onefile)
# Jalankan: .\build_exe.ps1

.\.venv\Scripts\pyinstaller.exe --onefile --noconsole --clean --name SmartFoodInventory `
  --collect-all streamlit `
  --collect-all plotly `
  --collect-all lifelines `
  --collect-submodules reportlab `
  --collect-submodules statsmodels `
  --collect-submodules scipy `
  --hidden-import openpyxl `
  --hidden-import xlrd `
  --copy-metadata streamlit `
  --add-data "app.py;." `
  --add-data "config.py;." `
  --add-data "nav.py;." `
  --add-data "assets;assets" `
  --add-data "data;data" `
  --add-data ".streamlit;.streamlit" `
  --add-data "core;core" `
  --add-data "database;database" `
  --add-data "ui;ui" `
  --add-data "views;views" `
  run_app.py
