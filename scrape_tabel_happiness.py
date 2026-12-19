
import requests
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime

# ============================================
# UAS STATISTIK - KELOMPOK 6
# WEB SCRAPING LANGSUNG TABEL HTML
# ============================================

URL = "https://www.gallup.com/analytics/349487/world-happiness-report.aspx"

DATA = Path("data")
DATA.mkdir(exist_ok=True)

print("=== WEB SCRAPING TABEL HAPPINESS ===")

# 1. Mengakses website
response = requests.get(
    URL,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "en-US,en;q=0.9"
    },
    timeout=45
)
response.raise_for_status()

print("Status HTTP:", response.status_code)
print("Waktu akses:", datetime.now().strftime(
    "%Y-%m-%d %H:%M:%S"
))

# 2. Membaca struktur HTML
soup = BeautifulSoup(response.text, "html.parser")
tables = soup.find_all("table")

print("Jumlah tabel ditemukan:", len(tables))

# 3. Mencari tabel kebahagiaan
tabel_happiness = None

for table in tables:
    teks_header = " ".join(
        th.get_text(" ", strip=True).lower()
        for th in table.find_all("th")
    )

    if (
        "life evaluation score" in teks_header
        and "happiness ranking" in teks_header
    ):
        tabel_happiness = table
        break

if tabel_happiness is None:
    raise RuntimeError(
        "Tabel HTML kebahagiaan belum ditemukan. "
        "Kemungkinan struktur website berubah "
        "atau tabel dimuat dengan JavaScript."
    )

print("Tabel kebahagiaan ditemukan!")

# 4. Mengambil isi tiap baris tabel
hasil = []

for tr in tabel_happiness.find_all("tr"):
    sel = tr.find_all(["td", "th"])
    isi = [
        cell.get_text(" ", strip=True)
        for cell in sel
    ]

    if len(isi) < 3:
        continue

    try:
        negara = isi[0]
        skor = float(isi[1].replace(",", ""))
        peringkat = int(isi[2].replace(",", ""))

        if not negara or not (0 <= skor <= 10):
            continue

        hasil.append({
            "Peringkat": peringkat,
            "Negara_Scraping": negara,
            "Skor_Scraping": skor
        })

    except (ValueError, TypeError):
        continue

df_scraping = pd.DataFrame(hasil)

if df_scraping.empty:
    raise RuntimeError(
        "Tidak ada baris data yang berhasil dibaca."
    )

if df_scraping["Peringkat"].duplicated().any():
    raise ValueError("Peringkat duplikat ditemukan.")

df_scraping = df_scraping.sort_values(
    "Peringkat"
)

df_scraping.to_csv(
    DATA / "happiness_scraping_html.csv",
    index=False
)

print("\n=== HASIL SCRAPING ===")
print("Jumlah negara:", len(df_scraping))
print(df_scraping.head().to_string(index=False))

# 5. Membaca data GDP yang sudah digabung sebelumnya
file_lama = DATA / "happiness_gdp_gabungan_raw.csv"

df_lama = pd.read_csv(file_lama)

# 6. Validasi berdasarkan peringkat
# Nama negara dapat berbeda penulisannya,
# maka gunakan peringkat sebagai kunci validasi.
df_validasi = pd.merge(
    df_lama,
    df_scraping,
    on="Peringkat",
    how="outer",
    validate="one_to_one",
    indicator=True
)

df_validasi["Selisih_Skor"] = (
    df_validasi["Skor_Kebahagiaan"]
    - df_validasi["Skor_Scraping"]
).abs()

df_validasi.to_csv(
    DATA / "validasi_scraping.csv",
    index=False
)

# 7. Pastikan semua peringkat dan skor sesuai
masalah = df_validasi[
    (df_validasi["_merge"] != "both")
    | (df_validasi["Selisih_Skor"] > 0.0011)
]

print("\n=== VALIDASI ===")
print("Jumlah data awal:", len(df_lama))
print("Jumlah hasil scraping:", len(df_scraping))
print("Jumlah ketidaksesuaian:", len(masalah))

if not masalah.empty:
    print(masalah[[
        "Peringkat", "Negara",
        "Negara_Scraping", "Selisih_Skor",
        "_merge"
    ]].to_string(index=False))

    raise RuntimeError(
        "Validasi belum berhasil. "
        "Periksa file data/validasi_scraping.csv"
    )

# 8. Menggunakan skor hasil scraping
df_final = df_validasi[
    df_validasi["_merge"] == "both"
].copy()

df_final["Skor_Kebahagiaan"] = (
    df_final["Skor_Scraping"]
)

df_final = df_final.dropna(
    subset=[
        "Skor_Kebahagiaan",
        "GDP_Per_Kapita_PPP"
    ]
)

df_final = df_final[
    df_final["GDP_Per_Kapita_PPP"] > 0
]

df_final = df_final[[
    "Tahun_Happiness",
    "Peringkat",
    "Negara",
    "Skor_Kebahagiaan",
    "Kode_Negara",
    "GDP_Per_Kapita_PPP"
]]

df_final.to_csv(
    DATA / "happiness_gdp_scraping_final.csv",
    index=False
)

print("\n=== DATA FINAL ===")
print("Jumlah negara siap dianalisis:", len(df_final))
print("Data HTML dan Excel sesuai.")
print("File final berhasil disimpan.")
print("\nWEB SCRAPING SELESAI!")
