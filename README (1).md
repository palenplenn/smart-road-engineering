# Smart Road Engineering

Aplikasi web edukatif untuk perhitungan awal teknik jalan menggunakan Python, Streamlit, SQLite3, dan Matplotlib.

## Fitur
- Dashboard interaktif
- Road Calculator: luas, volume, berat campuran aspal dan waste, dilengkapi tabel rincian dan diagram
- Asphalt Selector: rekomendasi awal dan grafik indikator evaluasi berdasarkan iklim (boleh lebih dari satu), lalu lintas, lingkungan jalan, dan drainase
- Pavement Design: visualisasi konseptual lapisan perkerasan
- Cost Estimator: estimasi biaya berbasis harga satuan input pengguna, dilengkapi diagram komposisi biaya
- Project History: riwayat perhitungan tersimpan di SQLite3; data bisa diedit langsung di tabel, dihapus satu per satu (dengan konfirmasi), lengkap dengan tabel ringkasan dan diagram
- Engineering Guide: materi dasar teknik perkerasan

## Menjalankan aplikasi
1. Install Python 3.10 atau lebih baru.
2. Buka terminal pada folder proyek.
3. Install dependensi:
   `pip install -r requirements.txt`
4. Jalankan:
   `streamlit run app.py`
5. Buka alamat lokal yang ditampilkan Streamlit (biasanya http://localhost:8501).

## Database
Riwayat disimpan di `smart_road.db` pada folder yang sama dengan `app.py`. File dibuat otomatis jika belum ada. Semua pengguna aplikasi berbagi satu database yang sama, dan pada layanan hosting tertentu file ini dapat hilang saat aplikasi di-restart.

## Catatan teknis
Aplikasi ini merupakan prototipe pembelajaran dan estimasi awal. Hasilnya bukan desain perkerasan final atau dokumen RAB resmi. Untuk desain nyata, gunakan data investigasi tanah, lalu lintas dan beban sumbu, iklim, drainase, spesifikasi material, standar Bina Marga yang berlaku, serta pemeriksaan tenaga ahli.
