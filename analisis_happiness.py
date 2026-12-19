
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, spearmanr
from pathlib import Path

# =========================================
# UAS STATISTIK - KELOMPOK 6
# ANALISIS EKONOMI DAN KEBAHAGIAAN NEGARA
# =========================================

DATA = Path("data/happiness_gdp_scraping_final.csv")
HASIL = Path("hasil")
HASIL.mkdir(exist_ok=True)

print("=== ANALISIS HAPPINESS DAN GDP ===")

# 1. Membaca dan memvalidasi data
df = pd.read_csv(DATA)

kolom = [
    "Negara",
    "Skor_Kebahagiaan",
    "GDP_Per_Kapita_PPP"
]

df = df.dropna(subset=kolom).copy()

df["Skor_Kebahagiaan"] = pd.to_numeric(
    df["Skor_Kebahagiaan"], errors="coerce"
)

df["GDP_Per_Kapita_PPP"] = pd.to_numeric(
    df["GDP_Per_Kapita_PPP"], errors="coerce"
)

df = df.dropna(
    subset=["Skor_Kebahagiaan", "GDP_Per_Kapita_PPP"]
)

df = df[
    (df["GDP_Per_Kapita_PPP"] > 0) &
    (df["Skor_Kebahagiaan"].between(0, 10))
].copy()

if len(df) < 3:
    raise ValueError("Data tidak cukup untuk analisis.")

if df["Negara"].duplicated().any():
    raise ValueError("Ada nama negara duplikat.")

# Log GDP digunakan karena perbedaan nilai GDP
# antarnegara bisa sangat besar.
df["Log_GDP"] = np.log(
    df["GDP_Per_Kapita_PPP"]
)

print("Jumlah negara:", len(df))
print("Data duplikat:", df.duplicated().sum())

# 2. Statistik deskriptif
statistik = df[
    ["Skor_Kebahagiaan", "GDP_Per_Kapita_PPP"]
].describe()

print("\n=== STATISTIK DESKRIPTIF ===")
print(statistik.round(2))

statistik.to_csv(
    HASIL / "statistik_deskriptif.csv"
)

# 3. Korelasi Pearson dan Spearman
# Pearson memakai log GDP untuk melihat pola
# linear antara log pendapatan dan kebahagiaan.
# Spearman memakai GDP asli untuk peringkat.

pearson_r, pearson_p = pearsonr(
    df["Log_GDP"],
    df["Skor_Kebahagiaan"]
)

spearman_r, spearman_p = spearmanr(
    df["GDP_Per_Kapita_PPP"],
    df["Skor_Kebahagiaan"]
)

korelasi = pd.DataFrame({
    "Metode": [
        "Pearson (Log GDP)",
        "Spearman (GDP asli)"
    ],
    "Koefisien": [
        pearson_r,
        spearman_r
    ],
    "P_Value": [
        pearson_p,
        spearman_p
    ]
})

print("\n=== HASIL KORELASI ===")
print(korelasi.to_string(index=False))

korelasi.to_csv(
    HASIL / "hasil_korelasi.csv",
    index=False
)

# 4. Sepuluh negara GDP per kapita tertinggi
top_gdp = df.nlargest(
    10, "GDP_Per_Kapita_PPP"
)[[
    "Negara",
    "GDP_Per_Kapita_PPP",
    "Skor_Kebahagiaan"
]]

print("\n=== 10 NEGARA GDP TERTINGGI ===")
print(top_gdp.to_string(index=False))

top_gdp.to_csv(
    HASIL / "top_10_gdp.csv",
    index=False
)

# 5. Sepuluh negara skor kebahagiaan tertinggi
top_happiness = df.nlargest(
    10, "Skor_Kebahagiaan"
)[[
    "Negara",
    "Skor_Kebahagiaan",
    "GDP_Per_Kapita_PPP"
]]

print("\n=== 10 NEGARA SKOR KEBAHAGIAAN TERTINGGI ===")
print(top_happiness.to_string(index=False))

top_happiness.to_csv(
    HASIL / "top_10_happiness.csv",
    index=False
)

# 6. Scatter plot ekonomi vs kebahagiaan
plt.figure(figsize=(10, 6))

plt.scatter(
    df["GDP_Per_Kapita_PPP"],
    df["Skor_Kebahagiaan"],
    alpha=0.65
)

plt.xscale("log")

plt.xlabel(
    "GDP per Kapita PPP 2024 (skala log)"
)
plt.ylabel(
    "Skor Kebahagiaan (rata-rata 2023-2025)"
)
plt.title(
    "Hubungan GDP per Kapita dan Kebahagiaan"
)
plt.grid(alpha=0.25)

plt.tight_layout()
plt.savefig(
    HASIL / "scatter_gdp_happiness.png",
    dpi=200
)
plt.close()

# 7. Histogram skor kebahagiaan
plt.figure(figsize=(9, 5))

plt.hist(
    df["Skor_Kebahagiaan"],
    bins=12,
    edgecolor="black"
)

plt.xlabel("Skor Kebahagiaan")
plt.ylabel("Jumlah Negara")
plt.title("Distribusi Skor Kebahagiaan")

plt.tight_layout()
plt.savefig(
    HASIL / "histogram_happiness.png",
    dpi=200
)
plt.close()

# 8. Histogram GDP per kapita
plt.figure(figsize=(9, 5))

plt.hist(
    df["GDP_Per_Kapita_PPP"],
    bins=15,
    edgecolor="black"
)

plt.xlabel("GDP per Kapita PPP 2024")
plt.ylabel("Jumlah Negara")
plt.title("Distribusi GDP per Kapita")

plt.tight_layout()
plt.savefig(
    HASIL / "histogram_gdp.png",
    dpi=200
)
plt.close()

print("\nANALISIS SELESAI!")
print("Hasil disimpan dalam folder 'hasil'.")
