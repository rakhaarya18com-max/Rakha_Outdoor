# Sistem Informasi Penyewaan Alat Pendakian — Cerita Outdoor Majalengka (v5)

Sistem berbasis **Python, Django, dan SQLite** dengan pemisahan hak akses (**Customer/Penyewa** dan **Admin**), dilengkapi:
- **20 Katalog Alat Pendakian** dalam 6 kategori lengkap dengan gambar per jenis alat (`seed_produk`).
- **Tampilan Modern & Animasi Bertema Pendakian** (Ken Burns mountain background, fade-in-up, hover glow, animated counters, Chart.js interaktif).
- **Aturan Bisnis Lengkap**:
  1. Pencatatan rencana/jadwal pendakian **tidak mengurangi stok**.
  2. Pengajuan penyewaan (booking) **harus disetujui admin**.
  3. **1 transaksi = 1 jenis alat**, jumlah unit bisa > 1.
  4. **Batas maksimal penyewaan 7 hari**.
  5. **Stok berkurang saat admin menyetujui** penyewaan (bukan saat penyerahan).
  6. **Penyerahan alat** tidak mengurangi stok untuk kedua kalinya.
  7. **Stok bertambah kembali** setelah pengembalian diverifikasi admin.
  8. **Alat rusak** tidak dihitung sebagai stok tersedia.
  9. **Pelaporan kerusakan** tidak langsung mengubah stok sebelum diperiksa admin.

## Cara Menjalankan

1. Ekstrak zip dan masuk ke folder `cerita_outdoor`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Migrasi database:
   ```bash
   python manage.py makemigrations rental
   python manage.py migrate
   ```
4. Isi otomatis 20 katalog alat pendakian + gambar:
   ```bash
   python manage.py seed_produk
   ```
5. Buat akun Admin:
   ```bash
   python manage.py createsuperuser
   ```
6. Jalankan server:
   ```bash
   python manage.py runserver
   ```
7. Akses di browser: `http://127.0.0.1:8000/`
