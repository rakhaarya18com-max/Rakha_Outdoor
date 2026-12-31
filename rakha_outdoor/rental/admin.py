from django.contrib import admin
from .models import CustomUser, Kategori, Produk, Transaksi, JadwalPendakian, LaporanKerusakan, Ulasan, Brand, Dokumentasi

admin.site.register(CustomUser)
admin.site.register(Kategori)
admin.site.register(Produk)
admin.site.register(Transaksi)
admin.site.register(JadwalPendakian)
admin.site.register(LaporanKerusakan)
admin.site.register(Ulasan)
admin.site.register(Brand)
admin.site.register(Dokumentasi)
