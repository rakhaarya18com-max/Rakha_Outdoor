import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models.functions import ExtractMonth
from django.db.models import Count, Sum, Avg, Q
from .models import CustomUser, Produk, Kategori, Transaksi, JadwalPendakian, LaporanKerusakan, Ulasan, Brand, Dokumentasi
from .forms import RegisterForm, ProdukForm, KategoriForm, BookingForm, JadwalForm, KerusakanForm, UlasanForm, BrandForm, DokumentasiForm

def is_admin(user):
    return user.is_authenticated and (user.role == 'admin' or user.is_superuser)

def is_customer(user):
    return user.is_authenticated and user.role == 'customer'

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.role = 'customer'
            user.save()
            messages.success(request, 'Registrasi berhasil! Silakan login.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'rental/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        user = authenticate(request, username=uname, password=pwd)
        if user is not None:
            login(request, user)
            if user.role == 'admin' or user.is_superuser:
                return redirect('admin_dashboard')
            return redirect('customer_dashboard')
        else:
            messages.error(request, 'Username atau password salah.')
    return render(request, 'rental/login.html')

def logout_view(request):
    logout(request)
    return redirect('beranda')

def beranda(request):
    if not Brand.objects.exists():
        for i, nama in enumerate(['AREI', 'CONSINA', 'EIGER', 'MERAPI MOUNTAIN', 'MOKZHAWARE', 'RUBTRACK', 'TENDAKI'], start=1):
            Brand.objects.create(nama_brand=nama, urutan=i, aktif=True)
    produk_terbaru = Produk.objects.filter(status=True).order_by('-created_at')[:8]
    ulasan_list = Ulasan.objects.select_related('customer', 'produk').order_by('-created_at')[:6]
    total_ulasan = Ulasan.objects.count()
    rata_rating = Ulasan.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    brand_list = Brand.objects.filter(aktif=True).order_by('urutan', 'id')
    return render(request, 'rental/beranda.html', {
        'produk_list': produk_terbaru,
        'total_produk': Produk.objects.filter(status=True).count(),
        'total_kategori': Kategori.objects.count(),
        'ulasan_list': ulasan_list,
        'total_ulasan': total_ulasan,
        'rata_rating': round(rata_rating, 1),
        'brand_list': brand_list,
    })

def produk_list(request):
    kat_id = request.GET.get('kategori')
    produk = Produk.objects.filter(status=True)
    if kat_id:
        produk = produk.filter(kategori_id=kat_id)
    kategori = Kategori.objects.all()
    return render(request, 'rental/produk_list.html', {'produk_list': produk, 'kategori_list': kategori, 'active_kat': kat_id})

# ==================== FITUR CUSTOMER ====================

@login_required
@user_passes_test(is_customer, login_url='login')
def customer_dashboard(request):
    transaksi_saya = Transaksi.objects.filter(customer=request.user).order_by('-created_at')
    jadwal_saya = JadwalPendakian.objects.filter(customer=request.user).order_by('-created_at')
    laporan_saya = LaporanKerusakan.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'rental/customer/dashboard.html', {
        'total_sewa': transaksi_saya.count(),
        'sedang_disewa': transaksi_saya.filter(status_rental='disewa').count(),
        'menunggu': transaksi_saya.filter(status_rental='menunggu').count(),
        'total_jadwal': jadwal_saya.count(),
        'transaksi_terbaru': transaksi_saya[:5],
        'jadwal_terbaru': jadwal_saya[:4],
        'laporan_terbaru': laporan_saya[:4],
    })

@login_required
@user_passes_test(is_customer, login_url='login')
def booking_produk(request, pk):
    produk = get_object_or_404(Produk, pk=pk, status=True)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            transaksi = form.save(commit=False)
            durasi = (transaksi.tgl_kembali - transaksi.tgl_rental).days
            if durasi <= 0:
                messages.error(request, 'Tanggal kembali harus lebih dari tanggal rental.')
                return render(request, 'rental/customer/booking_form.html', {'form': form, 'produk': produk})
            if durasi > 7:
                messages.error(request, 'Batas maksimal penyewaan adalah 7 hari per transaksi.')
                return render(request, 'rental/customer/booking_form.html', {'form': form, 'produk': produk})
            if transaksi.jumlah_unit > produk.stok:
                messages.error(request, 'Stok alat tersedia tidak mencukupi.')
                return render(request, 'rental/customer/booking_form.html', {'form': form, 'produk': produk})

            transaksi.customer = request.user
            transaksi.produk = produk
            transaksi.total_harga = durasi * transaksi.jumlah_unit * produk.harga_sewa
            transaksi.status_rental = 'menunggu'
            transaksi.save()
            messages.success(request, 'Pengajuan penyewaan berhasil! Silakan upload bukti pembayaran atau tunggu persetujuan admin.')
            return redirect('customer_transaksi')
    else:
        form = BookingForm()
    return render(request, 'rental/customer/booking_form.html', {'form': form, 'produk': produk})

@login_required
@user_passes_test(is_customer, login_url='login')
def customer_transaksi(request):
    transaksi_list = Transaksi.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'rental/customer/transaksi_list.html', {'transaksi_list': transaksi_list})

@login_required
@user_passes_test(is_customer, login_url='login')
def upload_bukti(request, pk):
    transaksi = get_object_or_404(Transaksi, pk=pk, customer=request.user)
    if request.method == 'POST' and request.FILES.get('bukti_pembayaran'):
        transaksi.bukti_pembayaran = request.FILES['bukti_pembayaran']
        transaksi.status_pembayaran = 'verifikasi'
        transaksi.save()
        messages.success(request, 'Bukti pembayaran berhasil diunggah. Menunggu konfirmasi admin.')
    return redirect('customer_transaksi')

@login_required
@user_passes_test(is_customer, login_url='login')
def ajukan_pengembalian(request, pk):
    transaksi = get_object_or_404(Transaksi, pk=pk, customer=request.user)
    if transaksi.status_rental == 'disewa':
        transaksi.status_rental = 'ajukan_kembali'
        transaksi.save()
        messages.success(request, 'Pengajuan pengembalian dikirim. Silakan serahkan alat ke admin untuk verifikasi.')
    return redirect('customer_transaksi')

@login_required
@user_passes_test(is_customer, login_url='login')
def customer_jadwal(request):
    if request.method == 'POST':
        form = JadwalForm(request.POST)
        if form.is_valid():
            jadwal = form.save(commit=False)
            jadwal.customer = request.user
            jadwal.save()
            messages.success(request, 'Jadwal pendakian dicatat (tidak mengurangi stok alat).')
            return redirect('customer_jadwal')
    else:
        form = JadwalForm()
    jadwal_list = JadwalPendakian.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'rental/customer/jadwal.html', {'form': form, 'jadwal_list': jadwal_list})

@login_required
@user_passes_test(is_customer, login_url='login')
def customer_lapor_kerusakan(request):
    if request.method == 'POST':
        form = KerusakanForm(request.POST, request.FILES)
        if form.is_valid():
            laporan = form.save(commit=False)
            laporan.customer = request.user
            laporan.save()
            messages.success(request, 'Laporan kerusakan dikirim. Stok tidak berubah sebelum diperiksa admin.')
            return redirect('customer_lapor_kerusakan')
    else:
        form = KerusakanForm()
    laporan_list = LaporanKerusakan.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'rental/customer/lapor_kerusakan.html', {'form': form, 'laporan_list': laporan_list})

# ==================== FITUR ADMIN ====================

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_dashboard(request):
    transaksi_per_bulan = (
        Transaksi.objects
        .annotate(bulan=ExtractMonth('tgl_rental'))
        .values('bulan')
        .annotate(total=Count('id'))
        .order_by('bulan')
    )
    bulan_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
    data_grafik = [0] * 12
    for item in transaksi_per_bulan:
        if item['bulan']:
            data_grafik[item['bulan'] - 1] = item['total']

    is_sample_data = False
    if sum(data_grafik) == 0:
        data_grafik = [35, 47, 39, 25, 29, 31, 27, 38, 36, 28, 34, 49]
        is_sample_data = True

    total_pendapatan = (
        Transaksi.objects.filter(status_pembayaran='lunas')
        .aggregate(total=Sum('total_harga'))['total'] or 0
    )
    kategori_stats = Kategori.objects.annotate(jumlah=Count('produk_list'))
    top_produk_qs = (
        Transaksi.objects.values('produk__nama_produk')
        .annotate(jumlah=Sum('jumlah_unit'))
        .order_by('-jumlah')[:5]
    )
    if top_produk_qs.exists():
        top_labels = [p['produk__nama_produk'] for p in top_produk_qs]
        top_data = [p['jumlah'] for p in top_produk_qs]
    else:
        produk_awal = Produk.objects.all()[:5]
        top_labels = [p.nama_produk for p in produk_awal]
        top_data = [p.stok for p in produk_awal]

    context = {
        'total_produk': Produk.objects.count(),
        'total_kategori': Kategori.objects.count(),
        'total_customer': CustomUser.objects.filter(role='customer').count(),
        'total_transaksi': Transaksi.objects.count(),
        'total_pendapatan': total_pendapatan,
        'total_verifikasi': Transaksi.objects.filter(status_rental='menunggu').count() + Transaksi.objects.filter(status_pembayaran='verifikasi').count(),
        'total_disewa': Transaksi.objects.filter(status_rental='disewa').count(),
        'total_kerusakan': LaporanKerusakan.objects.filter(status='menunggu').count(),
        'transaksi_terbaru': Transaksi.objects.all().order_by('-created_at')[:8],
        'stok_menipis': Produk.objects.filter(stok__lte=6).order_by('stok')[:6],
        'perlu_verifikasi': Transaksi.objects.filter(status_rental='menunggu').order_by('-created_at')[:5],
        'sedang_disewa': Transaksi.objects.filter(status_rental__in=['disewa', 'ajukan_kembali']).order_by('tgl_kembali')[:5],
        'customer_terbaru': CustomUser.objects.filter(role='customer').annotate(jumlah_sewa=Count('transaksi_list')).order_by('-date_joined')[:5],
        'chart_labels': json.dumps(bulan_labels),
        'chart_data': json.dumps(data_grafik),
        'kat_labels': json.dumps([k.nama_kategori for k in kategori_stats]),
        'kat_data': json.dumps([k.jumlah for k in kategori_stats]),
        'top_labels': json.dumps(top_labels),
        'top_data': json.dumps(top_data),
        'is_sample_data': is_sample_data,
    }
    return render(request, 'rental/admin_panel/dashboard.html', context)

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_produk(request):
    if request.method == 'POST':
        form = ProdukForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Alat pendakian berhasil ditambahkan.')
            return redirect('admin_produk')
    else:
        form = ProdukForm()
    return render(request, 'rental/admin_panel/produk_manage.html', {'produk_list': Produk.objects.all(), 'form': form})

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_toggle_produk(request, pk):
    p = get_object_or_404(Produk, pk=pk)
    p.status = not p.status
    p.save()
    messages.info(request, f'Status alat {p.nama_produk} diubah menjadi {"Aktif" if p.status else "Nonaktif"}.')
    return redirect('admin_produk')

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_kategori(request):
    if request.method == 'POST':
        form = KategoriForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategori berhasil ditambahkan.')
            return redirect('admin_kategori')
    else:
        form = KategoriForm()
    return render(request, 'rental/admin_panel/kategori_manage.html', {'kategori_list': Kategori.objects.all(), 'form': form})

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_transaksi(request):
    tgl_awal = request.GET.get('tgl_awal')
    tgl_akhir = request.GET.get('tgl_akhir')
    transaksi_list = Transaksi.objects.all().order_by('-created_at')
    if tgl_awal and tgl_akhir:
        transaksi_list = transaksi_list.filter(tgl_rental__range=[tgl_awal, tgl_akhir])
    return render(request, 'rental/admin_panel/transaksi_manage.html', {'transaksi_list': transaksi_list})

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_verifikasi_transaksi(request, pk, aksi):
    transaksi = get_object_or_404(Transaksi, pk=pk)
    produk = transaksi.produk
    if aksi == 'setujui':
        # Aturan: Stok berkurang ketika admin menyetujui penyewaan
        if transaksi.status_rental == 'menunggu':
            if produk.stok >= transaksi.jumlah_unit:
                produk.stok -= transaksi.jumlah_unit
                produk.save()
                transaksi.status_pembayaran = 'lunas'
                transaksi.status_rental = 'disetujui'
                transaksi.save()
                messages.success(request, 'Penyewaan disetujui & stok tersedia berkurang otomatis.')
            else:
                messages.error(request, 'Stok tidak mencukupi untuk menyetujui transaksi ini.')
    elif aksi == 'serahkan':
        # Aturan: Penyerahan alat tidak mengurangi stok kedua kalinya
        if transaksi.status_rental == 'disetujui':
            transaksi.status_rental = 'disewa'
            transaksi.save()
            messages.success(request, 'Alat telah diserahkan ke penyewa (stok tidak dikurangi lagi).')
    elif aksi == 'tolak':
        transaksi.status_pembayaran = 'ditolak'
        transaksi.status_rental = 'ditolak'
        transaksi.save()
        messages.warning(request, 'Pengajuan penyewaan ditolak.')
    elif aksi == 'selesai':
        # Aturan: Stok bertambah setelah pengembalian diverifikasi admin
        if transaksi.status_rental in ['disewa', 'ajukan_kembali']:
            transaksi.status_rental = 'selesai'
            transaksi.tgl_pengembalian = timezone.now().date()
            produk.stok += transaksi.jumlah_unit
            produk.save()
            transaksi.save()
            messages.success(request, 'Pengembalian diverifikasi & stok tersedia bertambah kembali.')
    return redirect('admin_transaksi')

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_kerusakan(request):
    laporan_list = LaporanKerusakan.objects.all().order_by('-created_at')
    return render(request, 'rental/admin_panel/kerusakan_manage.html', {'laporan_list': laporan_list})

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_verifikasi_kerusakan(request, pk, aksi):
    laporan = get_object_or_404(LaporanKerusakan, pk=pk)
    produk = laporan.produk
    if aksi == 'konfirmasi' and laporan.status == 'menunggu':
        # Alat rusak tidak dihitung stok tersedia
        pengurangan = min(produk.stok, laporan.jumlah_rusak)
        produk.stok -= pengurangan
        produk.stok_rusak += laporan.jumlah_rusak
        produk.save()
        laporan.status = 'terkonfirmasi'
        laporan.save()
        messages.success(request, f'Kerusakan dikonfirmasi. {laporan.jumlah_rusak} unit dipindahkan ke stok rusak.')
    elif aksi == 'tolak' and laporan.status == 'menunggu':
        laporan.status = 'ditolak'
        laporan.save()
        messages.info(request, 'Laporan kerusakan ditolak (stok tidak berubah).')
    return redirect('admin_kerusakan')

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_jadwal(request):
    jadwal_list = JadwalPendakian.objects.all().order_by('-created_at')
    return render(request, 'rental/admin_panel/jadwal_manage.html', {'jadwal_list': jadwal_list})

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_edit_produk(request, pk):
    produk = get_object_or_404(Produk, pk=pk)
    if request.method == 'POST':
        form = ProdukForm(request.POST, request.FILES, instance=produk)
        if form.is_valid():
            form.save()
            messages.success(request, f'Data alat "{produk.nama_produk}" berhasil diperbarui.')
            return redirect('admin_produk')
    else:
        form = ProdukForm(instance=produk)
    return render(request, 'rental/admin_panel/produk_edit.html', {
        'form': form,
        'produk': produk,
    })

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_perbaiki_produk(request, pk):
    produk = get_object_or_404(Produk, pk=pk)
    if produk.stok_rusak > 0:
        produk.stok_rusak -= 1
        produk.stok += 1
        produk.save()
        messages.success(request, f'1 unit "{produk.nama_produk}" selesai diperbaiki dan kembali ke stok Siap.')
    else:
        messages.info(request, f'Tidak ada stok rusak pada "{produk.nama_produk}".')
    return redirect('admin_produk')


@login_required
def beri_ulasan(request):
    ulasan_saya = Ulasan.objects.filter(customer=request.user).select_related('produk')
    if request.method == 'POST':
        form = UlasanForm(request.POST)
        if form.is_valid():
            ulasan = form.save(commit=False)
            ulasan.customer = request.user
            ulasan.save()
            messages.success(request, 'Terima kasih! Ulasan dan rating kamu berhasil dikirim.')
            return redirect('beri_ulasan')
    else:
        form = UlasanForm()
    return render(request, 'rental/customer/ulasan.html', {
        'form': form,
        'ulasan_saya': ulasan_saya,
    })


@login_required
def customer_dokumentasi(request):
    dok_list = Dokumentasi.objects.all().order_by('-created_at', '-id')
    return render(request, 'rental/customer/dokumentasi.html', {'dok_list': dok_list})


@login_required
def admin_dokumentasi(request):
    if getattr(request.user, 'role', '') != 'admin' and not request.user.is_superuser:
        return redirect('customer_dashboard')

    if request.method == 'POST':
        aksi = request.POST.get('aksi', 'update')
        if aksi == 'tambah':
            form = DokumentasiForm(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request, 'Foto dokumentasi baru berhasil ditambahkan.')
            else:
                messages.error(request, 'Gagal menambahkan dokumentasi. Periksa inputan Anda.')
            return redirect('admin_dokumentasi')
        else:
            dok_id = request.POST.get('dok_id')
            dok = get_object_or_404(Dokumentasi, pk=dok_id)
            judul = request.POST.get('judul', '').strip()
            if judul:
                dok.judul = judul
            dok.keterangan = request.POST.get('keterangan', '').strip()
            foto_url = request.POST.get('foto_url', '').strip()
            if foto_url:
                dok.foto_url = foto_url
            if 'foto' in request.FILES:
                dok.foto = request.FILES['foto']
            dok.save()
            messages.success(request, f'Dokumentasi "{dok.judul}" berhasil diperbarui.')
            return redirect('admin_dokumentasi')

    form_tambah = DokumentasiForm()
    dok_list = Dokumentasi.objects.all().order_by('-created_at', '-id')
    return render(request, 'rental/admin_panel/dokumentasi.html', {
        'dok_list': dok_list,
        'form_tambah': form_tambah,
    })


@login_required
def admin_hapus_dokumentasi(request, pk):
    if getattr(request.user, 'role', '') != 'admin' and not request.user.is_superuser:
        return redirect('customer_dashboard')
    dok = get_object_or_404(Dokumentasi, pk=pk)
    judul = dok.judul
    dok.delete()
    messages.success(request, f'Dokumentasi "{judul}" berhasil dihapus.')
    return redirect('admin_dokumentasi')


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_ulasan(request):
    ulasan_list = Ulasan.objects.select_related('customer', 'produk').order_by('-created_at')
    total_ulasan = ulasan_list.count()
    rata_rating = ulasan_list.aggregate(avg=Avg('rating'))['avg'] or 0
    return render(request, 'rental/admin_panel/ulasan_manage.html', {
        'ulasan_list': ulasan_list,
        'total_ulasan': total_ulasan,
        'rata_rating': round(rata_rating, 1),
    })


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_hapus_ulasan(request, pk):
    ulasan = get_object_or_404(Ulasan, pk=pk)
    ulasan.delete()
    messages.success(request, 'Ulasan pelanggan berhasil dihapus.')
    return redirect('admin_ulasan')


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_customer(request):
    customer_list = (
        CustomUser.objects
        .filter(role='customer')
        .annotate(jumlah_sewa=Count('transaksi_list'))
        .order_by('-last_login', '-date_joined')
    )
    total_customer = customer_list.count()
    sudah_login = customer_list.filter(last_login__isnull=False).count()
    belum_login = total_customer - sudah_login
    return render(request, 'rental/admin_panel/customer_manage.html', {
        'customer_list': customer_list,
        'total_customer': total_customer,
        'sudah_login': sudah_login,
        'belum_login': belum_login,
    })

# ==================== FITUR REKOMENDASI PINTAR V2 (SMART AI ENGINE) ====================

def rekomendasi_pintar(request):
    tab = request.GET.get('tab', 'wizard')

    # --- 0. SMART WIZARD (Combined Multi-Criteria Decision Engine) ---
    w_tujuan = request.GET.get('w_tujuan', 'pemula')
    w_orang_raw = request.GET.get('w_orang', '2')
    w_hari_raw = request.GET.get('w_hari', '2')
    w_budget_raw = request.GET.get('w_budget', '250000')

    try:
        w_orang = max(1, min(20, int(w_orang_raw)))
    except ValueError:
        w_orang = 2
    try:
        w_hari = max(1, min(7, int(w_hari_raw)))
    except ValueError:
        w_hari = 2
    try:
        w_budget = max(0, int(w_budget_raw))
    except ValueError:
        w_budget = 250000

    # Prioritas kategori berdasarkan skenario pendakian (Hash Table)
    aturan_wizard = {
        'tektok': {
            'judul': 'Pendakian Tektok (1 Hari / Tanpa Menginap)',
            'kat_wajib': ['Carrier & Tas', 'Penerangan & Navigasi', 'Sepatu & Trekking'],
            'keywords': ['Daypack', 'Dry Bag', 'Headlamp', 'Trekking Pole', 'Sepatu Gunung', 'Kompas'],
        },
        'pemula': {
            'judul': 'Camp Santai / Pemula (2H1M)',
            'kat_wajib': ['Tenda & Shelter', 'Carrier & Tas', 'Alat Tidur', 'Alat Masak', 'Penerangan & Navigasi'],
            'keywords': ['Tenda Kap 2', 'Carrier Consina 45L', 'Sleeping Bag', 'Matras', 'Kompor Portable', 'Headlamp'],
        },
        'summit': {
            'judul': 'Summit Attack / Gunung Tinggi',
            'kat_wajib': ['Tenda & Shelter', 'Carrier & Tas', 'Alat Tidur', 'Alat Masak', 'Penerangan & Navigasi', 'Sepatu & Trekking'],
            'keywords': ['Tenda Kap 4', 'Carrier Eiger 60L', 'Sleeping Bag', 'Matras', 'Kompor Windproof', 'Trekking Pole', 'Sepatu Gunung'],
        },
        'rombongan': {
            'judul': 'Camping Rombongan / Keluarga',
            'kat_wajib': ['Tenda & Shelter', 'Alat Tidur', 'Alat Masak', 'Penerangan & Navigasi'],
            'keywords': ['Tenda Kap 6', 'Flysheet', 'Lentera Tenda', 'Kompor Portable', 'Set Gelas', 'Hammock', 'Sleeping Bag', 'Matras'],
        },
    }
    profil_w = aturan_wizard.get(w_tujuan, aturan_wizard['pemula'])

    import math
    semua_aktif = list(
        Produk.objects.filter(status=True, stok__gt=0)
        .select_related('kategori')
        .annotate(avg_rating=Avg('ulasan_list__rating'), jml_sewa=Sum('transaksi__jumlah_unit'))
    )

    # Hitung kuantitas pintar sesuai jumlah pendaki
    def hitung_qty_pintar(produk, jumlah_orang):
        nama = produk.nama_produk.lower()
        if 'tenda kap 6' in nama:
            return max(1, math.ceil(jumlah_orang / 6))
        elif 'tenda kap 4' in nama:
            return max(1, math.ceil(jumlah_orang / 4))
        elif 'tenda kap 2' in nama:
            return max(1, math.ceil(jumlah_orang / 2))
        elif 'flysheet' in nama or 'lentera' in nama or 'kompor' in nama or 'kompas' in nama:
            return max(1, math.ceil(jumlah_orang / 4))
        elif 'set gelas' in nama:
            return max(1, math.ceil(jumlah_orang / 2))
        elif 'sleeping bag' in nama or 'matras' in nama or 'headlamp' in nama or 'bantal' in nama or 'carrier' in nama or 'daypack' in nama or 'sepatu' in nama or 'trekking pole' in nama:
            return jumlah_orang
        return 1

    # Scoring + Greedy Selection untuk Smart Wizard
    max_s = max([(p.jml_sewa or 0) for p in semua_aktif], default=1) or 1
    max_p = max([float(p.harga_sewa) for p in semua_aktif], default=1) or 1

    kandidat_wizard = []
    for p in semua_aktif:
        cocok_kat = 1.0 if p.kategori.nama_kategori in profil_w['kat_wajib'] else 0.2
        cocok_kw = 1.0 if any(kw.lower() in p.nama_produk.lower() for kw in profil_w['keywords']) else 0.0
        r_score = (p.avg_rating or 4.0) / 5.0
        pop_score = (p.jml_sewa or 0) / max_s
        price_score = 1.0 - (float(p.harga_sewa) / max_p)
        skor_w = round((cocok_kw * 0.40 + cocok_kat * 0.25 + r_score * 0.15 + pop_score * 0.10 + price_score * 0.10) * 100, 1)

        qty_butuh = min(p.stok, hitung_qty_pintar(p, w_orang))
        biaya_total = int(p.harga_sewa) * w_hari * qty_butuh
        kandidat_wizard.append({
            'produk': p,
            'skor': skor_w,
            'qty': qty_butuh,
            'biaya': biaya_total,
            'alasan': (
                f"Cocok untuk {w_tujuan.title()} ({qty_butuh} unit untuk {w_orang} orang)"
                if cocok_kw > 0 else
                f"Opsi terbaik kategori {p.kategori.nama_kategori}"
            ),
            'cocok_kw': cocok_kw,
        })

    # Urutkan dari skor tertinggi, lalu harga termurah
    kandidat_wizard.sort(key=lambda x: (-x['skor'], x['biaya']))

    wizard_hasil = []
    wizard_total = 0
    wizard_sisa = w_budget
    kat_terpakai = set()

    for k in kandidat_wizard:
        kat_nama = k['produk'].kategori.nama_kategori
        if kat_nama not in profil_w['kat_wajib']:
            continue
        if kat_nama in kat_terpakai and k['cocok_kw'] == 0:
            continue
        if k['biaya'] <= wizard_sisa:
            wizard_hasil.append(k)
            wizard_total += k['biaya']
            wizard_sisa -= k['biaya']
            kat_terpakai.add(kat_nama)

    wizard_per_orang = round(wizard_total / w_orang) if w_orang > 0 else 0

    # --- 1. Greedy Algorithm: Paket Termurah Sesuai Budget (dengan Pilihan Mode) ---
    budget_raw = request.GET.get('budget', '100000')
    hari_raw = request.GET.get('hari', '2')
    try:
        budget = max(0, int(budget_raw))
    except ValueError:
        budget = 100000
    try:
        hari = max(1, min(7, int(hari_raw)))
    except ValueError:
        hari = 2

    rekomendasi_budget = []
    total_biaya = 0
    sisa_budget = budget
    if budget > 0 and hari > 0:
        produk_tersedia = Produk.objects.filter(status=True, stok__gt=0).select_related('kategori').order_by('harga_sewa')
        kategori_sudah_ada = set()
        for p in produk_tersedia:
            biaya_sewa = int(p.harga_sewa) * hari
            if p.kategori_id not in kategori_sudah_ada and biaya_sewa <= sisa_budget:
                rekomendasi_budget.append({
                    'produk': p,
                    'biaya': biaya_sewa,
                    'alasan': f"Termurah di kategori {p.kategori.nama_kategori}",
                })
                kategori_sudah_ada.add(p.kategori_id)
                total_biaya += biaya_sewa
                sisa_budget -= biaya_sewa

    # --- 2. Sorting & Filtering: Alat Termurah ---
    max_harga_raw = request.GET.get('max_harga', '')
    produk_termurah = Produk.objects.filter(status=True, stok__gt=0).select_related('kategori')
    if max_harga_raw:
        try:
            max_harga = max(0, int(max_harga_raw))
            produk_termurah = produk_termurah.filter(harga_sewa__lte=max_harga)
        except ValueError:
            pass
    produk_termurah = produk_termurah.order_by('harga_sewa')

    # --- 3. Weighted Score: Best Value (Rating + Popularitas + Harga) ---
    best_value = []
    for p in semua_aktif:
        r_norm = (p.avg_rating or 0) / 5.0
        s_norm = (p.jml_sewa or 0) / max_s
        h_norm = float(p.harga_sewa) / max_p
        skor = round((r_norm * 0.5 + s_norm * 0.3 - h_norm * 0.2) * 100, 1)
        best_value.append({
            'produk': p,
            'skor': skor,
            'avg_rating': round(p.avg_rating or 0, 1),
            'jml_sewa': p.jml_sewa or 0,
        })
    best_value.sort(key=lambda x: x['skor'], reverse=True)
    best_value = best_value[:8]

    # --- 4. Content-Based Filtering: Alat Pelengkap ---
    produk_utama_id = request.GET.get('produk_id', '')
    all_aktif = Produk.objects.filter(status=True).select_related('kategori').order_by('nama_produk')
    produk_utama = None
    pelengkap_list = []
    peta_pelengkap = {
        'Tenda & Shelter': ['Alat Tidur', 'Penerangan & Navigasi'],
        'Carrier & Tas': ['Alat Masak', 'Sepatu & Trekking'],
        'Alat Tidur': ['Tenda & Shelter', 'Penerangan & Navigasi'],
        'Alat Masak': ['Tenda & Shelter', 'Carrier & Tas'],
        'Penerangan & Navigasi': ['Tenda & Shelter', 'Sepatu & Trekking'],
        'Sepatu & Trekking': ['Carrier & Tas', 'Penerangan & Navigasi'],
    }
    if produk_utama_id:
        produk_utama = Produk.objects.filter(pk=produk_utama_id, status=True).select_related('kategori').first()
    elif all_aktif.exists():
        produk_utama = all_aktif.first()
    if produk_utama:
        kat_terkait = peta_pelengkap.get(produk_utama.kategori.nama_kategori, [])
        pelengkap_list = list(
            Produk.objects.filter(kategori__nama_kategori__in=kat_terkait, status=True, stok__gt=0)
            .exclude(id=produk_utama.id)
            .select_related('kategori')
            .order_by('harga_sewa')[:4]
        )

    # --- 5. Rule-Based Profiling: Sesuai Kebutuhan Pendakian ---
    kebutuhan = request.GET.get('kebutuhan', 'pemula')
    aturan_kebutuhan = {
        'tektok': {
            'judul': 'Pendakian Tektok (1 Hari / Tanpa Menginap)',
            'deskripsi': 'Fokus pada tas ringan, navigasi, penerangan, dan perlindungan jalur.',
            'kata_kunci': ['Daypack', 'Dry Bag', 'Headlamp', 'Trekking Pole', 'Sepatu Gunung', 'Kompas'],
        },
        'pemula': {
            'judul': 'Camp Santai / Pemula (2H1M)',
            'deskripsi': 'Perlengkapan lengkap namun nyaman dan mudah dipasang.',
            'kata_kunci': ['Tenda Kap 2', 'Carrier Consina 45L', 'Sleeping Bag', 'Matras', 'Kompor Portable', 'Headlamp'],
        },
        'summit': {
            'judul': 'Summit Attack / Gunung Tinggi',
            'deskripsi': 'Alat tahan cuaca ekstrem, hangat, dan ultralight untuk puncak.',
            'kata_kunci': ['Tenda Kap 4', 'Carrier Eiger 60L', 'Sleeping Bag', 'Matras', 'Kompor Windproof', 'Trekking Pole', 'Sepatu Gunung'],
        },
        'rombongan': {
            'judul': 'Camping Rombongan / Keluarga',
            'deskripsi': 'Kapasitas tenda besar dan perlengkapan bersama.',
            'kata_kunci': ['Tenda Kap 6', 'Flysheet', 'Lentera Tenda', 'Kompor Portable', 'Set Gelas', 'Hammock'],
        },
    }
    profil = aturan_kebutuhan.get(kebutuhan, aturan_kebutuhan['pemula'])
    query_kw = Q()
    for kw in profil['kata_kunci']:
        query_kw |= Q(nama_produk__icontains=kw)
    hasil_kebutuhan = list(
        Produk.objects.filter(query_kw, status=True, stok__gt=0)
        .select_related('kategori')
        .order_by('kategori__nama_kategori', 'harga_sewa')
    )

    return render(request, 'rental/customer/rekomendasi.html', {
        'tab': tab,
        # Wizard
        'w_tujuan': w_tujuan,
        'w_orang': w_orang,
        'w_hari': w_hari,
        'w_budget': w_budget,
        'profil_w': profil_w,
        'wizard_hasil': wizard_hasil,
        'wizard_total': wizard_total,
        'wizard_sisa': wizard_sisa,
        'wizard_per_orang': wizard_per_orang,
        # Existing 5 tabs
        'budget': budget,
        'hari': hari,
        'rekomendasi_budget': rekomendasi_budget,
        'total_biaya': total_biaya,
        'sisa_budget': sisa_budget,
        'max_harga': max_harga_raw,
        'produk_termurah': produk_termurah,
        'best_value': best_value,
        'all_aktif': all_aktif,
        'produk_utama': produk_utama,
        'pelengkap_list': pelengkap_list,
        'kebutuhan': kebutuhan,
        'profil': profil,
        'aturan_kebutuhan': aturan_kebutuhan,
        'hasil_kebutuhan': hasil_kebutuhan,
    })


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_brand(request):
    if not Brand.objects.exists():
        for i, nama in enumerate(['AREI', 'CONSINA', 'EIGER', 'MERAPI MOUNTAIN', 'MOKZHAWARE', 'RUBTRACK', 'TENDAKI'], start=1):
            Brand.objects.create(nama_brand=nama, urutan=i, aktif=True)

    if request.method == 'POST':
        aksi = request.POST.get('aksi', 'update')
        if aksi == 'tambah':
            form = BrandForm(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request, 'Brand baru berhasil ditambahkan.')
            else:
                messages.error(request, 'Gagal menambahkan brand. Periksa inputan.')
            return redirect('admin_brand')
        else:
            brand_id = request.POST.get('brand_id')
            brand = get_object_or_404(Brand, pk=brand_id)
            nama = request.POST.get('nama_brand', '').strip()
            if nama:
                brand.nama_brand = nama
            urutan = request.POST.get('urutan')
            if urutan is not None and urutan.isdigit():
                brand.urutan = int(urutan)
            logo_url = request.POST.get('logo_url', '').strip()
            if logo_url:
                brand.logo_url = logo_url
            if 'logo' in request.FILES:
                brand.logo = request.FILES['logo']
            brand.aktif = request.POST.get('aktif') == 'on'
            brand.save()
            messages.success(request, f'Brand "{brand.nama_brand}" berhasil diperbarui.')
            return redirect('admin_brand')

    form_tambah = BrandForm()
    brand_list = Brand.objects.all().order_by('urutan', 'id')
    return render(request, 'rental/admin_panel/brand_manage.html', {
        'brand_list': brand_list,
        'form_tambah': form_tambah,
    })


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_hapus_brand(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    nama = brand.nama_brand
    brand.delete()
    messages.success(request, f'Brand "{nama}" berhasil dihapus.')
    return redirect('admin_brand')


# ==================== FLOATING AI ASSISTANT (RAKHA AI) ====================
from django.http import JsonResponse

def ai_chat(request):
    if request.method != 'POST':
        return JsonResponse({'reply': 'Gunakan metode POST.'}, status=405)

    try:
        body = json.loads(request.body.decode('utf-8'))
        pesan = (body.get('message') or '').strip()
    except Exception:
        pesan = request.POST.get('message', '').strip()

    if not pesan:
        return JsonResponse({'reply': 'Halo! Ada yang bisa Rakha AI bantu tentang sewa alat pendakian? 😊'})

    q = pesan.lower()
    produk_aktif = list(Produk.objects.filter(status=True).select_related('kategori'))

    # 1. Cek jika user bertanya spesifik tentang produk yang ada di database
    cocok_produk = []
    for p in produk_aktif:
        nama_l = p.nama_produk.lower()
        kata_penting = [w for w in nama_l.replace('&', ' ').split() if len(w) >= 4]
        if any(k in q for k in kata_penting) or nama_l in q:
            cocok_produk.append(p)

    # 2. Sapaan
    if any(w in q for w in ['halo', 'hai', 'hi', 'selamat', 'assalam', 'p ']):
        if len(q.split()) <= 3:
            return JsonResponse({
                'reply': (
                    'Halo! 👋 Saya <b>Rakha AI</b>, asisten virtual Rakha Outdoor.<br>'
                    'Kamu bisa tanya saya tentang:<br>'
                    '• <b>Stok & harga alat</b> (misal: <i>"harga tenda"</i> atau <i>"stok carrier"</i>)<br>'
                    '• <b>Rekomendasi alat</b> (misal: <i>"rekomendasi buat pemula"</i> atau <i>"tektok"</i>)<br>'
                    '• <b>Cara sewa, syarat & batas hari</b><br>'
                    '• <b>Alamat & jam buka toko</b>'
                )
            })

    # 3. Lokasi / Alamat / Jam buka / Kontak / WA
    if any(w in q for w in ['alamat', 'lokasi', 'dimana', 'di mana', 'jam buka', 'buka', 'tutup', 'kontak', 'wa', 'whatsapp', 'nomor', 'telepon']):
        return JsonResponse({
            'reply': (
                '<b>📍 Lokasi & Kontak Rakha Outdoor:</b><br>'
                '• Alamat: Jl. H. Jian No.38, Cipete Utara, Kebayoran Baru, Jakarta Selatan 12150<br>'
                '• Jam Buka: Setiap hari, <b>09:00 - 21:00 WIB</b><br>'
                '• WhatsApp: <a href="https://wa.me/6281237536434" target="_blank" style="color:#6ef7b2;">0812 3753 6434</a><br>'
                '• Email: rakhaoutdoor@gmail.com'
            )
        })

    # 4. Cara sewa / Syarat / Durasi / Maksimal hari / Pembayaran
    if any(w in q for w in ['cara sewa', 'syarat', 'aturan', 'maks', 'maksimal', 'berapa hari', 'bayar', 'pembayaran', 'booking']):
        return JsonResponse({
            'reply': (
                '<b>📋 Cara Sewa di Rakha Outdoor:</b><br>'
                '1. Login / Register akun member.<br>'
                '2. Pilih alat di <b>Katalog Alat</b> lalu klik <b>Ajukan Sewa</b>.<br>'
                '3. Tentukan tanggal rental & kembali (<b>maksimal 7 hari</b> per transaksi).<br>'
                '4. Upload bukti pembayaran di menu <b>Transaksi</b>.<br>'
                '5. Tunggu persetujuan admin, lalu ambil alat di toko!'
            )
        })

    # 5. Rekomendasi / Paket / Pemula / Tektok / Summit / Rombongan / Murah
    if any(w in q for w in ['rekomendasi', 'paket', 'pemula', 'tektok', 'summit', 'rombongan', 'keluarga', 'budget']):
        if 'tektok' in q:
            return JsonResponse({
                'reply': (
                    '<b>🎒 Rekomendasi Pendakian Tektok (1 Hari):</b><br>'
                    'Fokus pada alat ringan: <b>Daypack</b>, <b>Headlamp</b>, <b>Trekking Pole</b>, dan <b>Sepatu Gunung</b>.<br>'
                    'Cek paket otomatis sesuai budgetmu di menu <a href="/rekomendasi/?tab=wizard&w_tujuan=tektok" style="color:#6ef7b2;">Rekomendasi Pintar</a>!'
                )
            })
        elif 'rombongan' in q or 'keluarga' in q:
            return JsonResponse({
                'reply': (
                    '<b>🏕️ Rekomendasi Camping Rombongan:</b><br>'
                    'Cocok pakai <b>Tenda Kap 6</b>, <b>Flysheet</b>, <b>Lentera Tenda</b>, dan <b>Kompor Portable</b>.<br>'
                    'Hitung otomatis jumlah unit di menu <a href="/rekomendasi/?tab=wizard&w_tujuan=rombongan" style="color:#6ef7b2;">Rekomendasi Pintar</a>!'
                )
            })
        elif 'summit' in q or 'ekstrem' in q:
            return JsonResponse({
                'reply': (
                    '<b>⛰️ Rekomendasi Summit Attack:</b><br>'
                    'Gunakan <b>Tenda Kap 4</b>, <b>Carrier 60L</b>, <b>Sleeping Bag</b>, <b>Kompor Windproof</b>, dan <b>Trekking Pole</b>.<br>'
                    'Lihat simulasi biaya lengkapnya di <a href="/rekomendasi/?tab=wizard&w_tujuan=summit" style="color:#6ef7b2;">Rekomendasi Pintar</a>!'
                )
            })
        return JsonResponse({
            'reply': (
                '<b>✨ Rekomendasi Untuk Pemula (2H1M):</b><br>'
                'Paket standar: <b>Tenda Kap 2</b>, <b>Carrier 45L</b>, <b>Sleeping Bag</b>, <b>Matras</b>, <b>Kompor Portable</b>, & <b>Headlamp</b>.<br>'
                'Kamu bisa atur jumlah orang & budget di halaman <a href="/rekomendasi/" style="color:#6ef7b2;">Rekomendasi Pintar</a>.'
            )
        })

    # 6. Daftar termurah
    if any(w in q for w in ['murah', 'termurah', 'terjangkau']):
        termurah = sorted([p for p in produk_aktif if p.stok > 0], key=lambda x: x.harga_sewa)[:5]
        if termurah:
            baris = '<br>'.join([f'• <b>{p.nama_produk}</b> — Rp {int(p.harga_sewa):,}/hari (stok: {p.stok})'.replace(',', '.') for p in termurah])
            return JsonResponse({'reply': f'<b>💰 Alat Paling Terjangkau (Stok Ready):</b><br>{baris}'})

    # 7. Jawaban spesifik produk jika ditemukan
    if cocok_produk:
        baris = []
        for p in cocok_produk[:5]:
            status_stok = f'Ready ({p.stok} unit)' if p.stok > 0 else 'Habis'
            baris.append(f'• <b>{p.nama_produk}</b> — Rp {int(p.harga_sewa):,}/hari • {status_stok}'.replace(',', '.'))
        return JsonResponse({
            'reply': '<b>📦 Info Alat yang Ditemukan:</b><br>' + '<br>'.join(baris) + '<br><a href="/produk/" style="color:#6ef7b2;">Lihat semua di Katalog Alat →</a>'
        })

    # 8. Default fallback
    return JsonResponse({
        'reply': (
            f'Saya belum menemukan detail spesifik untuk <i>"{pesan}"</i>. Coba ketik kata kunci seperti:<br>'
            '• <b>"harga tenda"</b> / <b>"stok carrier"</b><br>'
            '• <b>"alat termurah"</b><br>'
            '• <b>"rekomendasi pemula"</b><br>'
            '• <b>"cara sewa"</b> atau <b>"alamat toko"</b>'
        )
    })
