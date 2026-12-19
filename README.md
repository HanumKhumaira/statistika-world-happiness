# Analisis Hubungan GDP per Kapita dan Tingkat Kebahagiaan Negara

Project UAS mata kuliah Statistika — Kelompok 6, Universitas Esa Unggul, 2026.

## Tujuan

Mengetahui apakah negara dengan GDP per kapita lebih tinggi cenderung memiliki skor kebahagiaan lebih tinggi.

## Sumber Data

- World Happiness Report 2026: skor kebahagiaan rata-rata 2023–2025.
- World Bank: GDP per kapita berdasarkan PPP tahun 2024.

## Metode

Pengambilan data menggunakan Python dan BeautifulSoup, validasi data, penggabungan dataset, data cleaning, statistik deskriptif, korelasi Pearson dan Spearman, serta visualisasi grafik.

## Hasil

- Data awal: 147 negara.
- Data lengkap yang dianalisis: 144 negara.
- Korelasi Pearson (Log GDP): 0,7917.
- Korelasi Spearman (GDP): 0,8042.
- Kesimpulan: terdapat hubungan positif kuat antara GDP per kapita dan skor kebahagiaan pada negara yang dianalisis, tetapi hubungan tersebut tidak membuktikan sebab-akibat.

## Anggota Kelompok 6

- Hanum Hawa Khumaira Awisno (20240801099)
- Muhammad Naufal Febrian (20240801068)
- Niken Rahma Diasri (20240803018)

**Dosen Pengampu:** Ir. Nixon Erzed, M.T.

## Cara Menjalankan

Install library dari `requirements.txt`, lalu jalankan script Python sesuai urutan pengambilan, penggabungan, dan analisis data.