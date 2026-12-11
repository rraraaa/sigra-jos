"""models.py - class utama TasteBite: MenuItem, Toko, Keranjang.

Keranjang sekarang bisa berisi pesanan dari BANYAK toko sekaligus
(misal Burger Bros + Jus Segar) dan dibayar dalam satu kali checkout.
"""
import re

ONGKIR_STANDAR = 5000
BIAYA_LAYANAN = 2000


class MenuItem:
    """Satu menu makanan/minuman di dalam toko."""

    def __init__(self, item_id, nama, deskripsi, harga, kategori,
                 badge="", emoji="🍽️", populer=False, gambar=""):
        self.item_id = item_id
        self.nama = nama
        self.deskripsi = deskripsi
        self.harga = harga
        self.kategori = kategori
        self.badge = badge
        self.emoji = emoji        # dipakai kalau foto belum ada
        self.populer = populer
        self.gambar = gambar      # nama foto di folder assets/ (boleh beberapa, pisah dengan |)


class Toko:
    """Satu toko/kios di foodcourt."""

    def __init__(self, toko_id, nama, jenis, grup, tagline, badge, badge_bg,
                 badge_teks, rating, ulasan, estimasi, jarak, mulai, emoji,
                 kategori_menu, menu, gambar="", voucher_teks="",
                 voucher_tipe="", voucher_nilai=0, voucher_min=0,
                 ongkir=ONGKIR_STANDAR):
        self.toko_id = toko_id
        self.nama = nama
        self.jenis = jenis              # contoh: "Burger & Fast Food"
        self.grup = grup                # untuk chip kategori: Burger/Nusantara/Jus
        self.tagline = tagline
        self.badge = badge
        self.badge_bg = badge_bg
        self.badge_teks = badge_teks
        self.rating = rating
        self.ulasan = ulasan
        self.estimasi = estimasi        # contoh: "15–25 mnt"
        self.jarak = jarak
        self.mulai = mulai              # harga "Mulai Rp..." di kartu
        self.emoji = emoji
        self.kategori_menu = kategori_menu
        self.menu = menu                # list of MenuItem
        self.gambar = gambar
        self.voucher_teks = voucher_teks
        self.voucher_tipe = voucher_tipe    # "persen" / "nominal" / ""
        self.voucher_nilai = voucher_nilai
        self.voucher_min = voucher_min
        self.ongkir = ongkir

    def rating_teks(self):
        return str(self.rating).replace(".", ",")

    def menit(self):
        """Estimasi dalam menit sebagai (min, maks), dari teks '15–25 mnt'."""
        angka = [int(a) for a in re.findall(r"\d+", self.estimasi)]
        if len(angka) == 0:
            return (15, 25)
        return (angka[0], angka[-1])

    def cari_item(self, item_id):
        for item in self.menu:
            if item.item_id == item_id:
                return item
        return None

    def hitung_diskon(self, subtotal, pesanan_pertama):
        """Voucher: persen (khusus pesanan pertama) atau nominal (ada minimal belanja)."""
        if self.voucher_tipe == "persen" and pesanan_pertama:
            return int(subtotal * self.voucher_nilai / 100)
        if self.voucher_tipe == "nominal" and subtotal >= self.voucher_min:
            return self.voucher_nilai
        return 0


class Keranjang:
    """Keranjang belanja gabungan banyak toko.

    isi  = {toko_id: {item_id: jumlah}}
    toko = {toko_id: objek Toko}
    """

    def __init__(self):
        self.isi = {}
        self.toko = {}

    # ---------- info dasar ----------
    def kosong(self):
        return len(self.isi) == 0

    def jumlah_item(self):
        total = 0
        for items in self.isi.values():
            for jumlah in items.values():
                total += jumlah
        return total

    def ada_toko(self, toko_id):
        return toko_id in self.isi

    def jumlah_di_toko(self, toko_id):
        """Salinan {item_id: jumlah} untuk satu toko."""
        return dict(self.isi.get(toko_id, {}))

    # ---------- ubah isi ----------
    def ganti_isi_toko(self, toko, jumlah_per_item):
        """Ganti seluruh pesanan dari satu toko. Jumlah 0 semua = toko dihapus dari keranjang."""
        bersih = {}
        for item_id, jumlah in jumlah_per_item.items():
            if jumlah > 0:
                bersih[item_id] = jumlah
        if bersih:
            self.isi[toko.toko_id] = bersih
            self.toko[toko.toko_id] = toko
        else:
            self.isi.pop(toko.toko_id, None)
            self.toko.pop(toko.toko_id, None)

    def set_jumlah(self, toko_id, item_id, jumlah):
        if toko_id not in self.isi:
            return
        if jumlah <= 0:
            self.isi[toko_id].pop(item_id, None)
        else:
            self.isi[toko_id][item_id] = jumlah
        if len(self.isi[toko_id]) == 0:
            self.isi.pop(toko_id)
            self.toko.pop(toko_id, None)

    def kosongkan(self):
        self.isi = {}
        self.toko = {}

    # ---------- hitung ----------
    def kelompok(self):
        """List of (Toko, [(MenuItem, jumlah), ...]) - satu elemen per toko."""
        hasil = []
        for toko_id, items in self.isi.items():
            toko = self.toko[toko_id]
            baris = []
            for item_id, jumlah in items.items():
                baris.append((toko.cari_item(item_id), jumlah))
            hasil.append((toko, baris))
        return hasil

    def ringkasan(self, pesanan_pertama):
        """Rincian biaya seluruh keranjang (satu checkout)."""
        rincian = []
        subtotal = 0
        ongkir = 0
        diskon = 0
        for toko, baris in self.kelompok():
            sub = 0
            for item, jumlah in baris:
                sub += item.harga * jumlah
            d = toko.hitung_diskon(sub, pesanan_pertama)
            rincian.append({"toko_id": toko.toko_id, "nama": toko.nama,
                            "subtotal": sub, "ongkir": toko.ongkir, "diskon": d})
            subtotal += sub
            ongkir += toko.ongkir
            diskon += d
        layanan = BIAYA_LAYANAN if len(rincian) > 0 else 0
        total = subtotal + ongkir + layanan - diskon
        return {"toko": rincian, "subtotal": subtotal, "ongkir": ongkir,
                "layanan": layanan, "diskon": diskon, "total": total}

    def estimasi_menit(self):
        """Estimasi makanan siap: ikut toko yang paling lama."""
        if self.kosong():
            return (0, 0)
        terkecil = 0
        terbesar = 0
        for toko in self.toko.values():
            a, b = toko.menit()
            terkecil = max(terkecil, a)
            terbesar = max(terbesar, b)
        return (terkecil, terbesar)