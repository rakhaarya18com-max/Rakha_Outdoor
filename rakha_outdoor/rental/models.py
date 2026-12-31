from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('customer', 'Customer'),
    )
    GENDER_CHOICES = (
        ('Laki-laki', 'Laki-laki'),
        ('Perempuan', 'Perempuan'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    alamat = models.TextField(blank=True, null=True)
    gender = models.CharField(max_length=15, choices=GENDER_CHOICES, blank=True, null=True)
    no_telepon = models.CharField(max_length=20, blank=True, null=True)
    no_ktp = models.CharField(max_length=30, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Kategori(models.Model):
    nama_kategori = models.CharField(max_length=100)
    deskripsi = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nama_kategori


class Produk(models.Model):
    kategori = models.ForeignKey(Kategori, on_delete=models.CASCADE, related_name='produk_list')
    nama_produk = models.CharField(max_length=150)
    deskripsi = models.TextField()
    harga_sewa = models.DecimalField(max_digits=10, decimal_places=2)
    denda = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stok_total = models.PositiveIntegerField(default=0)
    stok = models.PositiveIntegerField(default=0, help_text='Stok tersedia siap sewa')
    stok_rusak = models.PositiveIntegerField(default=0, help_text='Alat rusak tidak dihitung tersedia')
    gambar_produk = models.ImageField(upload_to='produk/', blank=True, null=True)
    gambar_url = models.URLField(max_length=500, blank=True, null=True)
    status = models.BooleanField(default=True, help_text='Aktif / Nonaktif')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nama_produk


    @property
    def get_gambar(self):
        if self.gambar_produk:
            return self.gambar_produk.url
        if self.gambar_url:
            return self.gambar_url
        return ''


class Transaksi(models.Model):
    STATUS_PEMBAYARAN = (
        ('pending', 'Menunggu Pembayaran'),
        ('verifikasi', 'Menunggu Verifikasi Admin'),
        ('lunas', 'Lunas / Disetujui'),
        ('ditolak', 'Ditolak'),
    )
    STATUS_RENTAL = (
        ('menunggu', 'Menunggu Persetujuan'),
        ('disetujui', 'Disetujui (Siap Diambil)'),
        ('disewa', 'Sedang Disewa'),
        ('ajukan_kembali', 'Pengajuan Pengembalian'),
        ('selesai', 'Selesai / Dikembalikan'),
        ('ditolak', 'Ditolak'),
    )

    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='transaksi_list')
    produk = models.ForeignKey(Produk, on_delete=models.CASCADE)
    tgl_rental = models.DateField()
    tgl_kembali = models.DateField()
    jumlah_unit = models.PositiveIntegerField(default=1)
    total_harga = models.DecimalField(max_digits=12, decimal_places=2)
    total_denda = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tgl_pengembalian = models.DateField(blank=True, null=True)
    bukti_pembayaran = models.ImageField(upload_to='bukti_bayar/', blank=True, null=True)
    status_pembayaran = models.CharField(max_length=20, choices=STATUS_PEMBAYARAN, default='pending')
    status_rental = models.CharField(max_length=20, choices=STATUS_RENTAL, default='menunggu')
    catatan = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"TRX-{self.id} | {self.customer.username} - {self.produk.nama_produk}"


class JadwalPendakian(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='jadwal_list')
    gunung_tujuan = models.CharField(max_length=150)
    produk = models.ForeignKey(Produk, on_delete=models.SET_NULL, null=True, blank=True)
    tgl_berangkat = models.DateField()
    tgl_pulang = models.DateField()
    catatan = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} -> {self.gunung_tujuan}"


class LaporanKerusakan(models.Model):
    STATUS_CHOICES = (
        ('menunggu', 'Menunggu Pemeriksaan'),
        ('diperiksa', 'Sedang Diperiksa'),
        ('terkonfirmasi', 'Kerusakan Terkonfirmasi'),
        ('ditolak', 'Tidak Ditemukan Kerusakan'),
    )
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='laporan_list')
    transaksi = models.ForeignKey(Transaksi, on_delete=models.SET_NULL, null=True, blank=True)
    produk = models.ForeignKey(Produk, on_delete=models.CASCADE)
    jumlah_rusak = models.PositiveIntegerField(default=1)
    deskripsi_kerusakan = models.TextField()
    foto_kerusakan = models.ImageField(upload_to='kerusakan/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    catatan_admin = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"RUSAK-{self.id} | {self.produk.nama_produk} ({self.jumlah_rusak} unit)"


class Ulasan(models.Model):
    RATING_CHOICES = (
        (5, '5 - Sangat Baik'),
        (4, '4 - Baik'),
        (3, '3 - Cukup'),
        (2, '2 - Kurang'),
        (1, '1 - Sangat Kurang'),
    )
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='ulasan_list')
    produk = models.ForeignKey(Produk, on_delete=models.SET_NULL, null=True, blank=True, related_name='ulasan_list')
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=5)
    komentar = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer.username} - {self.rating} bintang"


class Brand(models.Model):
    nama_brand = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='brand/', blank=True, null=True)
    logo_url = models.URLField(max_length=500, blank=True, null=True)
    urutan = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['urutan', 'id']

    def __str__(self):
        return self.nama_brand

    @property
    def get_logo(self):
        if self.logo:
            return self.logo.url
        if self.logo_url:
            return self.logo_url
        return ''


class Dokumentasi(models.Model):
    judul = models.CharField(max_length=150)
    keterangan = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='dokumentasi/', blank=True, null=True)
    foto_url = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.judul

    @property
    def get_foto(self):
        if self.foto:
            return self.foto.url
        if self.foto_url:
            return self.foto_url
        return ''
