from django import forms
from .models import CustomUser, Produk, Kategori, Transaksi, JadwalPendakian, LaporanKerusakan, Ulasan, Brand, Dokumentasi

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = CustomUser
        fields = ['first_name', 'username', 'alamat', 'gender', 'no_telepon', 'no_ktp', 'email', 'password']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama Lengkap'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'alamat': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'no_telepon': forms.TextInput(attrs={'class': 'form-control'}),
            'no_ktp': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProdukForm(forms.ModelForm):
    class Meta:
        model = Produk
        fields = ['kategori', 'nama_produk', 'deskripsi', 'harga_sewa', 'denda', 'stok_total', 'stok', 'stok_rusak', 'gambar_produk', 'gambar_url', 'status']
        widgets = {
            'kategori': forms.Select(attrs={'class': 'form-select'}),
            'nama_produk': forms.TextInput(attrs={'class': 'form-control'}),
            'deskripsi': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'harga_sewa': forms.NumberInput(attrs={'class': 'form-control'}),
            'denda': forms.NumberInput(attrs={'class': 'form-control'}),
            'stok_total': forms.NumberInput(attrs={'class': 'form-control'}),
            'stok': forms.NumberInput(attrs={'class': 'form-control'}),
            'stok_rusak': forms.NumberInput(attrs={'class': 'form-control'}),
            'gambar_produk': forms.FileInput(attrs={'class': 'form-control'}),
            'gambar_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'status': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class KategoriForm(forms.ModelForm):
    class Meta:
        model = Kategori
        fields = ['nama_kategori', 'deskripsi']
        widgets = {
            'nama_kategori': forms.TextInput(attrs={'class': 'form-control'}),
            'deskripsi': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class BookingForm(forms.ModelForm):
    class Meta:
        model = Transaksi
        fields = ['tgl_rental', 'tgl_kembali', 'jumlah_unit', 'catatan']
        widgets = {
            'tgl_rental': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tgl_kembali': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'jumlah_unit': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'catatan': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Catatan tambahan (opsional)'}),
        }

class JadwalForm(forms.ModelForm):
    class Meta:
        model = JadwalPendakian
        fields = ['gunung_tujuan', 'produk', 'tgl_berangkat', 'tgl_pulang', 'catatan']
        widgets = {
            'gunung_tujuan': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: Gunung Ciremai via Apuy'}),
            'produk': forms.Select(attrs={'class': 'form-select'}),
            'tgl_berangkat': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tgl_pulang': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'catatan': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Rencana pos / tim'}),
        }

class KerusakanForm(forms.ModelForm):
    class Meta:
        model = LaporanKerusakan
        fields = ['produk', 'jumlah_rusak', 'deskripsi_kerusakan', 'foto_kerusakan']
        widgets = {
            'produk': forms.Select(attrs={'class': 'form-select'}),
            'jumlah_rusak': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'deskripsi_kerusakan': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Jelaskan kondisi kerusakan alat...'}),
            'foto_kerusakan': forms.FileInput(attrs={'class': 'form-control'}),
        }


class UlasanForm(forms.ModelForm):
    class Meta:
        model = Ulasan
        fields = ['produk', 'rating', 'komentar']
        widgets = {
            'produk': forms.Select(attrs={'class': 'form-select'}),
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'komentar': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ceritakan pengalamanmu menyewa alat di Rakha Outdoor...'}),
        }


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['nama_brand', 'logo', 'logo_url', 'urutan', 'aktif']
        widgets = {
            'nama_brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: EIGER'}),
            'logo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'logo_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://... (opsional)'}),
            'urutan': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'aktif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DokumentasiForm(forms.ModelForm):
    class Meta:
        model = Dokumentasi
        fields = ['judul', 'keterangan', 'foto', 'foto_url']
        widgets = {
            'judul': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: Sunrise Gunung Ciremai'}),
            'keterangan': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Keterangan singkat (opsional)'}),
            'foto': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'foto_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://... (opsional)'}),
        }
