from django.core.management.base import BaseCommand
from rental.models import Kategori, Produk

class Command(BaseCommand):
    help = 'Mengisi 6 kategori dan 20 katalog alat pendakian beserta gambar sesuai jenis alat'

    def handle(self, *args, **kwargs):
        kategori_data = [
            ('Tenda & Shelter', 'Berbagai pilihan tenda camping tahan angin dan hujan'),
            ('Carrier & Tas', 'Tas gunung ergonomis berbagai kapasitas liter'),
            ('Alat Tidur', 'Sleeping bag, matras, bantal angin, dan hammock'),
            ('Alat Masak', 'Kompor portable, nesting, gas, dan perlengkapan makan'),
            ('Penerangan & Navigasi', 'Headlamp, lentera tenda, senter, dan kompas'),
            ('Sepatu & Trekking', 'Sepatu gunung, trekking pole, gaiter, dan jas hujan'),
        ]
        kat_map = {}
        for nama, desk in kategori_data:
            obj, _ = Kategori.objects.get_or_create(nama_kategori=nama, defaults={'deskripsi': desk})
            kat_map[nama] = obj

        produk_data = [
            # Tenda & Shelter (4)
            ('Tenda & Shelter', 'Tenda Kap 4 Double Layer', 'Tenda kapasitas 4 orang, waterproof 3000mm, frame alloy kokoh cocok untuk puncak gunung.', 45000, 25000, 8, 'https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=800&q=80'),
            ('Tenda & Shelter', 'Tenda Kap 2 Single Layer', 'Tenda ringan dan ringkas untuk 2 pendaki, mudah dipasang dalam 5 menit.', 30000, 15000, 10, 'https://images.unsplash.com/photo-1537905569824-f89f14cceb68?auto=format&fit=crop&w=800&q=80'),
            ('Tenda & Shelter', 'Tenda Kap 6 Family Camp', 'Tenda luas dengan vestibule depan untuk rombongan atau camping keluarga.', 65000, 35000, 5, 'https://images.unsplash.com/photo-1478131143081-80f7f84ca84d?auto=format&fit=crop&w=800&q=80'),
            ('Tenda & Shelter', 'Flysheet Waterproof 3x4m', 'Pelindung ekstra dari hujan dan angin untuk area masak di camp.', 20000, 10000, 12, 'https://images.unsplash.com/photo-1523987355523-c7b5b0dd90a7?auto=format&fit=crop&w=800&q=80'),
            # Carrier & Tas (4)
            ('Carrier & Tas', 'Carrier Eiger 60L', 'Tas gunung kapasitas 60 liter dengan backsystem breathable dan include raincover.', 35000, 20000, 6, 'https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=800&q=80'),
            ('Carrier & Tas', 'Carrier Consina 45L', 'Tas gunung medium ringan untuk pendakian tektok atau 2 hari 1 malam.', 28000, 15000, 8, 'https://images.unsplash.com/photo-1501555088652-021faa106b9b?auto=format&fit=crop&w=800&q=80'),
            ('Carrier & Tas', 'Daypack 25L Summit', 'Tas harian ringan untuk summit attack dari pos camp ke puncak.', 15000, 10000, 12, 'https://images.unsplash.com/photo-1547949003-9792a18a2601?auto=format&fit=crop&w=800&q=80'),
            ('Carrier & Tas', 'Dry Bag Waterproof 10L', 'Tas kedap air untuk menjaga pakaian dan elektronik tetap kering.', 10000, 5000, 15, 'https://images.unsplash.com/photo-1501555088652-021faa106b9b?auto=format&fit=crop&w=800&q=80'),
            # Alat Tidur (4)
            ('Alat Tidur', 'Sleeping Bag Polar Warm', 'Kantong tidur bahan polar hangat dan lembut, nyaman hingga suhu 5°C.', 15000, 10000, 15, 'https://images.unsplash.com/photo-1517824806704-9040b037703b?auto=format&fit=crop&w=800&q=80'),
            ('Alat Tidur', 'Matras Foil Aluminium', 'Matras ringan penahan dingin tanah untuk alas di dalam tenda.', 10000, 5000, 20, 'https://images.unsplash.com/photo-1525811902-f2342640856e?auto=format&fit=crop&w=800&q=80'),
            ('Alat Tidur', 'Hammock Ultralight Single', 'Ayunan santai bahan parasut kuat hingga beban 150kg lengkap dengan webbing.', 15000, 10000, 10, 'https://images.unsplash.com/photo-1523987355523-c7b5b0dd90a7?auto=format&fit=crop&w=800&q=80'),
            ('Alat Tidur', 'Bantal Tiup Compact', 'Bantal angin ergonomis ringan agar istirahat di tenda makin nyenyak.', 8000, 5000, 14, 'https://images.unsplash.com/photo-1496545672447-f699b503d270?auto=format&fit=crop&w=800&q=80'),
            # Alat Masak (3)
            ('Alat Masak', 'Kompor Portable & Nesting', 'Set kompor gas portable + panci nesting aluminium lengkap untuk masak di gunung.', 20000, 15000, 12, 'https://images.unsplash.com/photo-1504851149312-7a075b496cc7?auto=format&fit=crop&w=800&q=80'),
            ('Alat Masak', 'Kompor Windproof Ultralight', 'Kompor mini lipat dengan pelindung angin, hemat bahan bakar.', 15000, 10000, 9, 'https://images.unsplash.com/photo-1445308394109-4ec2920981b1?auto=format&fit=crop&w=800&q=80'),
            ('Alat Masak', 'Set Gelas & Sendok Titanium', 'Peralatan makan ultralight tahan panas untuk 2 orang.', 10000, 5000, 16, 'https://images.unsplash.com/photo-1487730116645-74489c95b41b?auto=format&fit=crop&w=800&q=80'),
            # Penerangan & Navigasi (3)
            ('Penerangan & Navigasi', 'Headlamp LED Rechargeable', 'Lampu kepala terang 300 lumens dengan mode SOS, tahan percikan air.', 10000, 10000, 18, 'https://images.unsplash.com/photo-1510312305653-8ed496efae75?auto=format&fit=crop&w=800&q=80'),
            ('Penerangan & Navigasi', 'Lentera Tenda LED Lipat', 'Lampu gantung tenda terang dengan 3 mode cahaya tahan lama.', 12000, 8000, 11, 'https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=800&q=80'),
            ('Penerangan & Navigasi', 'Kompas Bidik & Peta Jalur', 'Alat navigasi akurat untuk keamanan orientasi medan di gunung.', 10000, 10000, 7, 'https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80'),
            # Sepatu & Trekking (2)
            ('Sepatu & Trekking', 'Trekking Pole Carbon (Pair)', 'Sepasang tongkat pendakian ringan anti-slip untuk menjaga keseimbangan.', 15000, 10000, 14, 'https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=800&q=80'),
            ('Sepatu & Trekking', 'Sepatu Gunung Waterproof', 'Sepatu hiking mid-cut dengan sol Vibram grip kuat untuk jalur berbatu & lumpur.', 35000, 25000, 6, 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=800&q=80'),
        ]

        updated_count = 0
        created_count = 0
        for kat, nama, desk, harga, denda, stok, img_url in produk_data:
            obj, created = Produk.objects.update_or_create(
                nama_produk=nama,
                defaults={
                    'kategori': kat_map[kat],
                    'deskripsi': desk,
                    'harga_sewa': harga,
                    'denda': denda,
                    'gambar_url': img_url,
                    'status': True,
                }
            )
            if created:
                obj.stok_total = stok
                obj.stok = stok
                obj.stok_rusak = 0
                obj.save()
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(f'Berhasil! Ditambahkan: {created_count}, Diperbarui gambar & data: {updated_count} produk alat pendakian.'))
