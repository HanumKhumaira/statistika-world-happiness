
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin, urlparse
import pandas as pd

# ============================================
# UAS STATISTIK - KELOMPOK 6
# WORLD HAPPINESS REPORT 2026
# ============================================

URL = "https://www.worldhappiness.report/data-sharing/"

folder = Path("data")
folder.mkdir(exist_ok=True)

print("=== PENGAMBILAN DATA WORLD HAPPINESS REPORT ===")

# 1. Mengakses halaman resmi
response = requests.get(
    URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)
response.raise_for_status()

print("Status HTTP:", response.status_code)

# 2. Web scraping: mencari link dataset
soup = BeautifulSoup(response.text, "html.parser")

link_excel = None

for tag in soup.find_all("a", href=True):
    alamat = urljoin(URL, tag["href"])

    if "WHR26_Data_Figure_2.1.xlsx" in alamat:
        link_excel = alamat
        break

if link_excel is None:
    raise RuntimeError(
        "Link dataset 2026 tidak ditemukan pada halaman."
    )

print("Link ditemukan:", link_excel)

# 3. Mengunduh file resmi
file_excel = folder / "world_happiness_2026_raw.xlsx"

with requests.get(
    link_excel,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=60,
    stream=True
) as download:

    download.raise_for_status()

    with open(file_excel, "wb") as file:
        for chunk in download.iter_content(8192):
            if chunk:
                file.write(chunk)

print("File tersimpan:", file_excel)

# 4. Membaca struktur workbook
workbook = pd.ExcelFile(file_excel)

print("\n=== DAFTAR SHEET ===")
print(workbook.sheet_names)

for nama_sheet in workbook.sheet_names:
    print(f"\n=== SHEET: {nama_sheet} ===")

    df = pd.read_excel(
        file_excel,
        sheet_name=nama_sheet
    )

    print("Jumlah baris:", len(df))
    print("Jumlah kolom:", len(df.columns))

    print("\nNama kolom:")
    print(df.columns.tolist())

    print("\nLima baris pertama:")
    print(df.head().to_string(index=False))

print("\nPENGAMBILAN DATA SELESAI!")
