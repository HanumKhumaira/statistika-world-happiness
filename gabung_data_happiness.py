
import pandas as pd
import country_converter as coco
from pathlib import Path

# ==========================================
# UAS STATISTIK - KELOMPOK 6
# GABUNG DATA HAPPINESS DAN WORLD BANK
# ==========================================

folder = Path("data")

print("=== PENGGABUNGAN DATA HAPPINESS DAN GDP ===")

# 1. MEMBACA DATA KEBAHAGIAAN
file_happiness = folder / "world_happiness_2026_raw.xlsx"

df_happiness = pd.read_excel(file_happiness)

df_happiness = df_happiness[
    df_happiness["Year"] == 2025
].copy()

df_happiness = df_happiness[
    [
        "Year",
        "Rank",
        "Country name",
        "Life evaluation (3-year average)"
    ]
]

df_happiness.columns = [
    "Tahun_Happiness",
    "Peringkat",
    "Negara",
    "Skor_Kebahagiaan"
]

print("\nJumlah negara Happiness:", len(df_happiness))

# 2. MENCARI FILE CSV WORLD BANK
file_gdp = list(
    folder.glob("API_NY.GDP.PCAP.PP.KD*.csv")
)

if not file_gdp:
    raise FileNotFoundError(
        "CSV World Bank tidak ditemukan di folder data."
    )

file_gdp = file_gdp[0]

print("File World Bank:", file_gdp.name)

# 3. MEMBACA CSV WORLD BANK
# File World Bank biasanya memiliki 4 baris metadata.

df_gdp = pd.read_csv(
    file_gdp,
    skiprows=4,
    encoding="utf-8-sig",
    low_memory=False
)

df_gdp.columns = df_gdp.columns.astype(str).str.strip()

print("\nKolom tahun yang tersedia:")
print([
    kolom for kolom in df_gdp.columns
    if kolom.startswith("202")
])

# Pastikan tahun 2024 tersedia
if "2024" not in df_gdp.columns:
    raise ValueError(
        "Kolom tahun 2024 tidak ditemukan dalam CSV."
    )

# 4. MEMILIH KOLOM GDP
df_gdp = df_gdp[
    ["Country Code", "2024"]
].copy()

df_gdp.columns = [
    "Kode_Negara",
    "GDP_Per_Kapita_PPP"
]

df_gdp["GDP_Per_Kapita_PPP"] = pd.to_numeric(
    df_gdp["GDP_Per_Kapita_PPP"],
    errors="coerce"
)

df_gdp = df_gdp.dropna(
    subset=["GDP_Per_Kapita_PPP"]
)

df_gdp = df_gdp[
    df_gdp["GDP_Per_Kapita_PPP"] > 0
]

df_gdp = df_gdp.drop_duplicates(
    subset=["Kode_Negara"]
)

print("Jumlah baris GDP tersedia:", len(df_gdp))

# 5. MENGUBAH NAMA NEGARA MENJADI KODE ISO3
df_happiness["Kode_Negara"] = coco.convert(
    names=df_happiness["Negara"].tolist(),
    to="ISO3",
    not_found="not found"
)

# Koreksi nama negara yang penulisannya berbeda
koreksi = {
    "Taiwan Province of China": "TWN",
    "Hong Kong S.A.R. of China": "HKG",
    "Kosovo": "XKX",
    "State of Palestine": "PSE",
    "Congo (Brazzaville)": "COG",
    "Congo (Kinshasa)": "COD"
}

for nama, kode in koreksi.items():
    df_happiness.loc[
        df_happiness["Negara"] == nama,
        "Kode_Negara"
    ] = kode

# 6. MENGGABUNGKAN DATA
df_gabungan = pd.merge(
    df_happiness,
    df_gdp,
    on="Kode_Negara",
    how="left",
    validate="one_to_one"
)

# Menyimpan semua baris, termasuk yang belum cocok
df_gabungan.to_csv(
    folder / "happiness_gdp_gabungan_raw.csv",
    index=False
)

# 7. MEMERIKSA DATA YANG BELUM COCOK
belum_cocok = df_gabungan[
    df_gabungan["GDP_Per_Kapita_PPP"].isna()
]

print("\n=== NEGARA BELUM COCOK ===")

if belum_cocok.empty:
    print("Semua negara memiliki pasangan GDP.")
else:
    print(
        belum_cocok[
            ["Negara", "Kode_Negara"]
        ].to_string(index=False)
    )

# 8. MENYIMPAN DATA UNTUK ANALISIS
df_bersih = df_gabungan.dropna(
    subset=[
        "Skor_Kebahagiaan",
        "GDP_Per_Kapita_PPP"
    ]
).copy()

df_bersih = df_bersih.drop_duplicates(
    subset=["Negara"]
)

df_bersih.to_csv(
    folder / "happiness_gdp_2025_2024.csv",
    index=False
)

# 9. HASIL AKHIR
print("\n=== HASIL PENGGABUNGAN ===")
print("Data Happiness awal:", len(df_happiness))
print("Data berhasil digabung:", len(df_bersih))
print("Data belum cocok:",
      len(df_happiness) - len(df_bersih))

print("\nLima baris pertama:")
print(df_bersih.head().to_string(index=False))

print("\nPENGGABUNGAN DATA SELESAI!")
