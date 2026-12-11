"""data.py - daftar toko dan menu (data contoh sesuai desain Figma).

FOTO: nama di `gambar=` mengacu ke file di folder assets/ (tanpa .png/.jpg).
Pencariannya tidak peduli huruf besar/kecil, spasi, tanda baca, atau akhiran @2x/@4x.
Boleh beberapa nama dipisah tanda |  (dicoba berurutan). Kalau file belum ada,
aplikasi otomatis memakai emoji sebagai pengganti.
"""
from models import MenuItem, Toko

BURGER_BROS = Toko(
    toko_id="burger-bros",
    nama="Burger Bros",
    jenis="Burger & Fast Food",
    grup="Burger",
    tagline="Signature beef burger",
    badge="Terlaris", badge_bg="#fff0d5", badge_teks="#8f540c",
    rating=4.9, ulasan="200+", estimasi="15–25 mnt", jarak="0,8 km",
    mulai=25000,                      # angka "Mulai" mengikuti desain Figma
    emoji="🍔", gambar="burger_bros| Signature Beef Burger",
    voucher_teks="Diskon 30% untuk pesananmu yang pertama",
    voucher_tipe="persen", voucher_nilai=30,
    kategori_menu=["Populer", "Burger", "Pendamping"],
    menu=[
        MenuItem("b1", "Beef Burger",
                 "Roti burger, 100% daging sapi, saus tomat, acar timun, potongan bawang dan mustard.",
                 25000, "Burger", "Paling laris", "🍔", True,
                 "Beef Burger"),
        MenuItem("b2", "Big Mac",
                 "Dua lapis daging sapi gurih disajikan dengan saus spesial, selada segar, keju, acar timun, bawang, diapit roti bertabur wijen",
                 35000, "Burger", "Renyah & juicy", "🍔", True,
                 "Big Mac"),
        MenuItem("b3", "Cheeseburger deluxe",
                 "Perpaduan roti burger dengan 2 Lapisan daging gurih dan 2 lapisan keju disajikan dengan saus tomat, acar, potongan bawang dan mustard.",
                 38000, "Burger", "Keju ekstra", "🧀", False,
                 "Cheeseburger deluxe"),
        # Menu Pendamping: nama & harga di bawah ini perkiraan (di Figma masih placeholder)
        MenuItem("b4", "Kentang Goreng", "Kentang goreng renyah dengan saus sambal.",
                 15000, "Pendamping", "Cocok dipasangkan", "🍟", True,
                 "kentang"),
        MenuItem("b5", "Coca-Cola", "Minuman bersoda dingin, botol 390 ml.",
                 8000, "Pendamping", "", "🥤", False,
                 "coca cola"),
        MenuItem("b6", "Sprite", "Minuman lemon-lime dingin, botol 390 ml.",
                 8000, "Pendamping", "", "🥤", False,
                 "sprite"),
        MenuItem("b7", "Air Mineral", "Air mineral botol 600 ml.",
                 5000, "Pendamping", "", "💧", False,
                 "mineral"),
    ],
)

DAPUR_NUSANTARA = Toko(
    toko_id="dapur-nusantara",
    nama="Dapur Nusantara",
    jenis="Masakan Indonesia",
    grup="Nusantara",
    tagline="Rasa rumahan dengan bumbu khas Nusantara.",
    badge="Favorit lokal", badge_bg="#e9f2e7", badge_teks="#456543",
    rating=4.8, ulasan="150+", estimasi="20–30 mnt", jarak="1,2 km",
    mulai=22000,
    emoji="🍛", gambar="dapur_nusantara| Nasi Goreng Spesial",
    voucher_teks="Hemat Rp10.000, min. belanja Rp50.000",
    voucher_tipe="nominal", voucher_nilai=10000, voucher_min=50000,
    kategori_menu=["Populer", "Nasi", "Lauk"],
    menu=[
        MenuItem("n1", "Nasi Goreng Spesial",
                 "Nasi goreng berbumbu, telur ceplok, sate, dan kerupuk.",
                 20000, "Nasi", "Favorit lokal", "🍛", True,
                 "Foto Nasi Goreng Spesial"),
        MenuItem("n2", "Ayam Penyet Sambal Ijo",
                 "Ayam goreng empuk, nasi putih, lalapan, dan sambal ijo pedas.",
                 28000, "Lauk", "Pedas nikmat", "🍗", True,
                 "Foto Ayam Penyet Sambal Ijo"),
        MenuItem("n3", "Sate Ayam Madura",
                 "10 tusuk sate ayam, saus kacang, lontong, dan bawang goreng.",
                 30000, "Lauk", "Bumbu khas", "🍢", True,
                 "Foto Sate Ayam Madura"),
    ],
)

# Detail toko Jus Segar belum ada di Figma: menu di bawah ini contoh saja.
JUS_SEGAR = Toko(
    toko_id="jus-segar",
    nama="Jus Segar",
    jenis="Jus Buah Asli",
    grup="Jus",
    tagline="Mangga & alpukat segar",
    badge="100% buah asli", badge_bg="#f0e6f5", badge_teks="#652387",
    rating=4.9, ulasan="100+", estimasi="10–20 mnt", jarak="0,5 km",
    mulai=15000,
    emoji="🍹", gambar="jus_segar|Mangga & alpukat segar",
    kategori_menu=["Populer", "Jus"],
    menu=[
        MenuItem("j1", "Jus Mangga", "Mangga harum manis, tanpa pemanis tambahan.",
                 15000, "Jus", "Paling segar", "🥭", True,
                 "jus_mangga|Foto  Jus Mangga"),
        MenuItem("j2", "Jus Alpukat", "Alpukat mentega dengan susu cokelat.",
                 17000, "Jus", "Creamy", "🥑", True,
                 "jus_alpukat|Foto Jus Alpukat"),
        MenuItem("j3", "Jus Jeruk ", "Jeruk asli, tanpa air.",
                 16000, "Jus", "", "🍊", False, "jus_jeruk|Foto Jus Jeruk"),
    ],
)

STORES = [BURGER_BROS, DAPUR_NUSANTARA, JUS_SEGAR]

# Akun admin kios (dibuat otomatis di database saat aplikasi pertama dijalankan).
# Format: (email, nama, toko_id, PIN, telepon, kode unik)
ADMIN_AWAL = [
    ("admin@burgerbros.com", "Admin Burger Bros", "burger-bros", "123456", "0800000001", "BURGER01"),
    ("admin@dapurnusantara.com", "Admin Dapur Nusantara", "dapur-nusantara", "123456", "0800000002", "NUSANTARA01"),
    ("admin@jussegar.com", "Admin Jus Segar", "jus-segar", "123456", "0800000003", "JUS01"),
]