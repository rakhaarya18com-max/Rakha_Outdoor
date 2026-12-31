from django.urls import path
from . import views

urlpatterns = [
    path('', views.beranda, name='beranda'),
    path('produk/', views.produk_list, name='produk_list'),
    path('rekomendasi/', views.rekomendasi_pintar, name='rekomendasi_pintar'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Customer
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('booking/<int:pk>/', views.booking_produk, name='booking_produk'),
    path('transaksi/', views.customer_transaksi, name='customer_transaksi'),
    path('transaksi/upload/<int:pk>/', views.upload_bukti, name='upload_bukti'),
    path('transaksi/kembali/<int:pk>/', views.ajukan_pengembalian, name='ajukan_pengembalian'),
    path('jadwal/', views.customer_jadwal, name='customer_jadwal'),
    path('lapor-kerusakan/', views.customer_lapor_kerusakan, name='customer_lapor_kerusakan'),
    path('dokumentasi/', views.customer_dokumentasi, name='customer_dokumentasi'),
    path('ulasan/', views.beri_ulasan, name='beri_ulasan'),

    # Admin
    path('panel-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('panel-admin/produk/', views.admin_produk, name='admin_produk'),
    path('panel-admin/produk/toggle/<int:pk>/', views.admin_toggle_produk, name='admin_toggle_produk'),
    path('panel-admin/produk/edit/<int:pk>/', views.admin_edit_produk, name='admin_edit_produk'),
    path('panel-admin/produk/perbaiki/<int:pk>/', views.admin_perbaiki_produk, name='admin_perbaiki_produk'),
    path('panel-admin/kategori/', views.admin_kategori, name='admin_kategori'),
    path('panel-admin/transaksi/', views.admin_transaksi, name='admin_transaksi'),
    path('panel-admin/transaksi/<int:pk>/<str:aksi>/', views.admin_verifikasi_transaksi, name='admin_verifikasi_transaksi'),
    path('panel-admin/kerusakan/', views.admin_kerusakan, name='admin_kerusakan'),
    path('panel-admin/kerusakan/<int:pk>/<str:aksi>/', views.admin_verifikasi_kerusakan, name='admin_verifikasi_kerusakan'),
    path('panel-admin/jadwal/', views.admin_jadwal, name='admin_jadwal'),
    path('panel-admin/dokumentasi/', views.admin_dokumentasi, name='admin_dokumentasi'),
    path('panel-admin/ulasan/', views.admin_ulasan, name='admin_ulasan'),
    path('panel-admin/ulasan/hapus/<int:pk>/', views.admin_hapus_ulasan, name='admin_hapus_ulasan'),
    path('panel-admin/customer/', views.admin_customer, name='admin_customer'),
    path('admin-panel/brand/', views.admin_brand, name='admin_brand'),
    path('admin-panel/brand/<int:pk>/hapus/', views.admin_hapus_brand, name='admin_hapus_brand'),
    path('admin-panel/dokumentasi/<int:pk>/hapus/', views.admin_hapus_dokumentasi, name='admin_hapus_dokumentasi'),
    path('ai-chat/', views.ai_chat, name='ai_chat'),
]
