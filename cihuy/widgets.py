"""widgets.py - komponen UI yang dipakai berulang di banyak layar."""
import os
import math
import time
import random
import re
import tkinter
import tkinter.font as tkfont
import customtkinter as ctk
from theme import *

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_EKSTENSI = (".png", ".jpg", ".jpeg", ".webp")
_daftar_asset = None
_cache_gambar = {}

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


# ---------- fungsi bantu ----------
def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def tanggal_indonesia(dt):
    return f"{HARI[dt.weekday()]}, {dt.day} {BULAN[dt.month - 1]} {dt.year}"


def brand_font(ukuran):
    """Font logo 'TasteBite'. Pakai Italianno kalau terpasang, kalau tidak pakai font miring lain."""
    daftar = tkfont.families()
    for nama in ("Italianno", "Segoe Script", "Brush Script MT", "Apple Chancery"):
        if nama in daftar:
            return ctk.CTkFont(family=nama, size=ukuran)
    return ctk.CTkFont(size=ukuran, weight="bold", slant="italic")


def bind_klik(widget, perintah):
    """Membuat widget beserta semua anaknya bisa diklik."""
    widget.bind("<Button-1>", lambda e: perintah(), add="+")
    for anak in widget.winfo_children():
        bind_klik(anak, perintah)


# ---------- foto ----------
def _kunci(teks):
    """Nama disederhanakan: huruf kecil, tanpa .png/.jpg, tanpa @2x, tanpa spasi/tanda baca."""
    t = teks.strip().lower()
    for e in _EKSTENSI:
        if t.endswith(e):
            t = t[:-len(e)]
            break
    t = re.sub(r"@\d+(\.\d+)?x$", "", t)
    return re.sub(r"[^0-9a-z]", "", t)


def cari_file_gambar(nama):
    """Cari foto di folder assets/ berdasarkan nama (boleh beberapa nama dipisah |)."""
    global _daftar_asset
    if not nama:
        return None
    if _daftar_asset is None:
        _daftar_asset = []
        if os.path.isdir(ASSETS):
            # cari di assets/ DAN semua sub-foldernya (burger bros, foto jus, dst.)
            for akar, folder, berkas in os.walk(ASSETS):
                folder.sort()
                for f in sorted(berkas):
                    if f.lower().endswith(_EKSTENSI):
                        _daftar_asset.append((_kunci(f), os.path.join(akar, f)))
    for calon in nama.split("|"):
        k = _kunci(calon)
        if k == "":
            continue
        for kf, path in _daftar_asset:
            if kf == k:
                return path
        for kf, path in _daftar_asset:
            if kf.startswith(k):
                return path
    return None


def muat_gambar(nama, lebar, tinggi, radius=0):
    """Foto dari assets/ sebagai CTkImage, dipotong pas (cover) dan sudut dibulatkan.
    Foto PNG transparan (botol, kentang) diperkecil muat (contain). Hasil None kalau foto belum ada."""
    path = cari_file_gambar(nama)
    if path is None:
        return None
    kunci = (path, lebar, tinggi, radius)
    if kunci in _cache_gambar:
        return _cache_gambar[kunci]
    try:
        from PIL import Image, ImageChops, ImageDraw
        resample = getattr(Image, "Resampling", Image).LANCZOS
        img = Image.open(path).convert("RGBA")
        sk = 2                                  # dibuat 2x lebih besar supaya tajam (HD)
        W, H = lebar * sk, tinggi * sk
        # "transparan" = foto potongan (botol, kentang) yang sebagian besar areanya kosong.
        # Banner dengan sudut membulat dari Figma BUKAN potongan, jadi tetap dipotong pas.
        alfa = img.getchannel("A").histogram()
        transparan = sum(alfa[:250]) / float(img.width * img.height) > 0.35
        if transparan:
            skala = min(W * 0.85 / img.width, H * 0.85 / img.height)
            baru = img.resize((max(1, int(img.width * skala)), max(1, int(img.height * skala))), resample)
            kanvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            kanvas.paste(baru, ((W - baru.width) // 2, (H - baru.height) // 2), baru)
        else:
            skala = max(W / img.width, H / img.height)
            lebar_baru = max(W, int(img.width * skala + 0.5))
            tinggi_baru = max(H, int(img.height * skala + 0.5))
            baru = img.resize((lebar_baru, tinggi_baru), resample)
            kiri = (lebar_baru - W) // 2
            atas = (tinggi_baru - H) // 2
            kanvas = baru.crop((kiri, atas, kiri + W, atas + H))
            if radius > 0:
                topeng = Image.new("L", (W, H), 0)
                ImageDraw.Draw(topeng).rounded_rectangle((0, 0, W - 1, H - 1), radius=radius * sk, fill=255)
                kanvas.putalpha(ImageChops.multiply(kanvas.getchannel("A"), topeng))
        hasil = ctk.CTkImage(light_image=kanvas, size=(lebar, tinggi))
    except Exception:
        hasil = None
    _cache_gambar[kunci] = hasil
    return hasil


def panel_foto(parent, nama, emoji, lebar, tinggi, warna=UNGU_MUDA, radius=16):
    """Kotak foto. Kalau foto belum ada di assets/, tampilkan emoji."""
    bingkai = ctk.CTkFrame(parent, width=lebar, height=tinggi,
                           corner_radius=radius, fg_color=warna)
    bingkai.pack_propagate(False)
    gambar = muat_gambar(nama, lebar, tinggi, radius)
    if gambar:
        ctk.CTkLabel(bingkai, text="", image=gambar, fg_color="transparent"
                     ).pack(fill="both", expand=True)
    else:
        ctk.CTkLabel(bingkai, text=emoji, font=font(int(min(lebar, tinggi) * 0.4)),
                     text_color=UNGU).pack(expand=True)
    return bingkai


def _qr_contoh(teks):
    """Pola mirip QR (dipakai kalau pustaka 'qrcode' belum terpasang)."""
    from PIL import Image, ImageDraw
    n, kotak = 29, 10
    acak = random.Random(teks)
    img = Image.new("RGB", (n * kotak, n * kotak), "white")
    d = ImageDraw.Draw(img)
    for y in range(n):
        for x in range(n):
            if acak.random() < 0.5:
                d.rectangle((x * kotak, y * kotak, (x + 1) * kotak - 1, (y + 1) * kotak - 1), fill=TEKS)
    for ox, oy in ((0, 0), (n - 8, 0), (0, n - 8)):
        d.rectangle((ox * kotak, oy * kotak, (ox + 8) * kotak - 1, (oy + 8) * kotak - 1), fill="white")
        d.rectangle(((ox + 0.5) * kotak, (oy + 0.5) * kotak, (ox + 7) * kotak, (oy + 7) * kotak), fill=TEKS)
        d.rectangle(((ox + 1.5) * kotak, (oy + 1.5) * kotak, (ox + 6) * kotak, (oy + 6) * kotak), fill="white")
        d.rectangle(((ox + 2.5) * kotak, (oy + 2.5) * kotak, (ox + 5) * kotak, (oy + 5) * kotak), fill=TEKS)
    return img


def buat_qr(teks, ukuran):
    """Gambar kode QR sebagai CTkImage."""
    from PIL import Image
    try:
        import qrcode
        qr = qrcode.QRCode(border=2, box_size=10)
        qr.add_data(teks)
        qr.make(fit=True)
        hasil = qr.make_image(fill_color=TEKS, back_color="white")
        img = hasil.get_image() if hasattr(hasil, "get_image") else hasil
        img = img.convert("RGB")
    except Exception:
        img = _qr_contoh(teks)
    img = img.resize((ukuran * 2, ukuran * 2), getattr(Image, "Resampling", Image).NEAREST)
    return ctk.CTkImage(light_image=img, size=(ukuran, ukuran))


# ---------- komponen ----------
class AreaGulir(ctk.CTkScrollableFrame):
    """Area gulir yang HALUS:
    - batang scroll disembunyikan (tidak perlu diklik/ditarik)
    - scroll mouse/touchpad bekerja di MANA SAJA di dalam area ini
    - gulirannya diperhalus (bergerak pelan-pelan menuju tujuan, bukan lompat)
    """
    KECEPATAN = 0.9        # piksel per satuan delta mouse (1 klik roda = 120 -> ~108 px)
    KELEMBUTAN = 0.22      # makin kecil makin halus/lambat berhenti (0.1 - 0.4)
    REDAM = 0.09
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tujuan = None
        self._job_gulir = None
        self._seret = None                         # data saat layar sedang ditarik
        try:
            self._scrollbar.grid_remove()          # sembunyikan batang scroll
        except Exception:
            pass
        try:
            # tarik layar dengan klik-tahan di bagian mana saja (seperti di HP)
            self.bind_all("<ButtonPress-1>", self._seret_mulai, add="+")
            self.bind_all("<B1-Motion>", self._seret_gerak, add="+")
            self.bind_all("<ButtonRelease-1>", self._seret_selesai, add="+")
        except Exception:
            pass

    def _di_dalam(self):
        x, y = self.winfo_pointerxy()
        kiri, atas = self.winfo_rootx(), self.winfo_rooty()
        return kiri <= x <= kiri + self.winfo_width() and atas <= y <= atas + self.winfo_height()

    def _seret_mulai(self, event):
        try:
            if not self.winfo_exists() or not self.winfo_viewable() or not self._di_dalam():
                self._seret = None
                return
            if event.widget.winfo_class() in ("Entry", "Text", "TEntry"):
                self._seret = None                 # di kolom isian: biarkan memilih teks
                return
            total, tampak = self._ukuran()
            self._seret = {"y": event.y_root, "awal": self._parent_canvas.yview()[0] * total,
                           "geser": False}
        except tkinter.TclError:
            self._seret = None

    def _seret_gerak(self, event):
        d = self._seret
        if d is None:
            return
        try:
            selisih = event.y_root - d["y"]
            if not d["geser"] and abs(selisih) < 8:
                return                              # gerakan kecil = klik biasa
            d["geser"] = True
            total, tampak = self._ukuran()
            if total <= 0 or total <= tampak:
                return
            self._tujuan = None
            baru = min(max(d["awal"] - selisih, 0), total - tampak)
            self._parent_canvas.yview_moveto(baru / total)
        except tkinter.TclError:
            self._seret = None

    def _seret_selesai(self, event):
        self._seret = None

    def _ukuran(self):
        """(tinggi seluruh isi, tinggi area yang terlihat) dalam piksel."""
        kanvas = self._parent_canvas
        kotak = kanvas.bbox("all")
        total = (kotak[3] - kotak[1]) if kotak else 0
        return total, kanvas.winfo_height()

    def _mouse_wheel_all(self, event):
        try:
            if not self.winfo_exists() or not self.winfo_viewable():
                return
            x, y = self.winfo_pointerxy()
            kiri, atas = self.winfo_rootx(), self.winfo_rooty()
            if not (kiri <= x <= kiri + self.winfo_width() and atas <= y <= atas + self.winfo_height()):
                return
            if self._parent_canvas.yview() == (0.0, 1.0):
                return                              # isinya muat semua, tidak perlu scroll
            if event.delta == 0:
                return
            total, tampak = self._ukuran()
            maks = max(0, total - tampak)
            sekarang = self._parent_canvas.yview()[0] * total
            if self._tujuan is None:
                self._tujuan = sekarang
            self._tujuan = min(max(self._tujuan - event.delta * self.KECEPATAN, 0), maks)
            if self._job_gulir is None:
                self._waktu = time.perf_counter() - 0.016
                self._animasi()

        except tkinter.TclError:
            pass

    def _animasi(self):
        self._job_gulir = None
        try:
            if not self.winfo_exists() or self._tujuan is None:
                return
            total, _ = self._ukuran()
            if total <= 0:
                self._tujuan = None
                return
            kini = time.perf_counter()
            dt = min(kini - self._waktu, 0.05)
            self._waktu = kini
            sekarang = self._parent_canvas.yview()[0] * total
            selisih = self._tujuan - sekarang
            if abs(selisih) < 1:
                self._parent_canvas.yview_moveto(self._tujuan / total)
                self._tujuan = None
                return
            langkah = selisih * (1 - math.exp(-dt / self.REDAM))
            if abs(langkah) < 1:
                langkah = 1 if selisih > 0 else -1
            self._parent_canvas.yview_moveto((sekarang + langkah) / total)
            self._job_gulir = self.after(10, self._animasi)
        except tkinter.TclError:
            self._tujuan = None

def buat_chip(parent, teks, perintah, tinggi=36):
    """Tombol chip kategori dengan lebar mengikuti panjang teks."""
    lebar = max(64, 26 + 8 * len(teks))
    return ctk.CTkButton(parent, text=teks, width=lebar, height=tinggi,
                         corner_radius=tinggi // 2, font=font(11, True), command=perintah)


def header_kembali(parent, judul, saat_kembali, subjudul="tastebite",
                   ikon_kanan=None, saat_kanan=None):
    bar = ctk.CTkFrame(parent, fg_color=KRIM, corner_radius=0, height=64)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    ctk.CTkButton(bar, text="←", width=42, height=42, corner_radius=14,
                  fg_color=PUTIH, text_color=TEKS, hover_color=UNGU_MUDA,
                  font=font(18, True), command=saat_kembali
                  ).place(x=24, rely=0.5, anchor="w")
    tengah = ctk.CTkFrame(bar, fg_color="transparent")
    tengah.place(relx=0.5, rely=0.5, anchor="center")
    ctk.CTkLabel(tengah, text=judul, font=font(14, True), text_color=TEKS).pack()
    ctk.CTkLabel(tengah, text=subjudul, font=font(10, True), text_color=UNGU).pack()
    if ikon_kanan:
        ctk.CTkButton(bar, text=ikon_kanan, width=42, height=42, corner_radius=14,
                      fg_color=PUTIH, text_color=TEKS, hover_color=UNGU_MUDA,
                      font=font(16), command=saat_kanan
                      ).place(relx=1, x=-24, rely=0.5, anchor="e")
    return bar


class NavBawah(ctk.CTkFrame):
    """Navigasi bawah: Beranda, Jelajah, Pesanan, Profil."""
    TAB = [("beranda", "🏠", "Beranda"), ("jelajah", "🔍", "Jelajah"),
           ("pesanan", "🛍️", "Pesanan"), ("profil", "👤", "Profil")]

    def __init__(self, parent, aktif, saat_pilih):
        super().__init__(parent, fg_color="#fffcf8", corner_radius=0, height=72)
        self.pack_propagate(False)
        ctk.CTkFrame(self, height=1, fg_color="#f0e5e0", corner_radius=0).pack(fill="x")
        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.pack(fill="both", expand=True)
        for kunci, ikon, label in self.TAB:
            aktif_ini = kunci == aktif
            kolom = ctk.CTkFrame(baris, fg_color="transparent")
            kolom.pack(side="left", expand=True, fill="both")
            ctk.CTkLabel(kolom, text=ikon, font=font(18), width=50, height=32,
                         corner_radius=16,
                         fg_color="#f1e5f6" if aktif_ini else "transparent"
                         ).pack(pady=(8, 0))
            ctk.CTkLabel(kolom, text=label, font=font(10, aktif_ini),
                         text_color=UNGU if aktif_ini else ABU).pack()
            bind_klik(kolom, lambda k=kunci: saat_pilih(k))


class Stepper(ctk.CTkFrame):
    """Tombol  −  jumlah  +  . saat_ubah(jumlah_baru) dipanggil tiap berubah."""

    def __init__(self, parent, jumlah, saat_ubah):
        super().__init__(parent, fg_color="transparent")
        self.jumlah = jumlah
        self.saat_ubah = saat_ubah
        ctk.CTkButton(self, text="−", width=32, height=30, corner_radius=10,
                      fg_color=UNGU_MUDA, text_color=UNGU, hover_color="#e6d3ee",
                      font=font(16, True), command=lambda: self._ubah(-1)
                      ).pack(side="left")
        self.label = ctk.CTkLabel(self, text=str(jumlah), width=34,
                                  font=font(13, True), text_color=TEKS)
        self.label.pack(side="left")
        ctk.CTkButton(self, text="+", width=32, height=30, corner_radius=10,
                      fg_color=UNGU, text_color="white", hover_color=UNGU_GELAP,
                      font=font(16, True), command=lambda: self._ubah(1)
                      ).pack(side="left")

    def _ubah(self, selisih):
        baru = max(0, self.jumlah + selisih)
        if baru == self.jumlah:
            return
        self.jumlah = baru
        self.label.configure(text=str(baru))
        self.saat_ubah(baru)


class KartuToko(ctk.CTkFrame):
    """Kartu toko di beranda/jelajah."""

    def __init__(self, parent, toko, saat_klik):
        super().__init__(parent, fg_color=PUTIH, corner_radius=20,
                         border_width=1, border_color=GARIS, height=170)
        self.pack_propagate(False)
        panel_foto(self, toko.gambar, toko.emoji, 112, 148, radius=16
                   ).pack(side="left", padx=(10, 0), pady=10)

        kanan = ctk.CTkFrame(self, fg_color="transparent")
        kanan.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        ctk.CTkLabel(kanan, text=f"  {toko.badge}  ", font=font(9, True),
                     text_color=toko.badge_teks, fg_color=toko.badge_bg,
                     corner_radius=7, height=20).pack(anchor="w")
        ctk.CTkLabel(kanan, text=toko.jenis.upper(), font=font(8, True),
                     text_color=ABU_MUDA).pack(anchor="w", pady=(8, 0))
        ctk.CTkLabel(kanan, text=toko.nama, font=font(16, True),
                     text_color=TEKS).pack(anchor="w")
        ctk.CTkLabel(kanan, text=toko.tagline, font=font(10),
                     text_color=ABU).pack(anchor="w")

        info = ctk.CTkFrame(kanan, fg_color="transparent")
        info.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(info, text="★", font=font(12, True), text_color=BINTANG).pack(side="left")
        ctk.CTkLabel(info, text=f" {toko.rating_teks()} ", font=font(10, True),
                     text_color=TEKS).pack(side="left")
        ctk.CTkLabel(info, text=f"({toko.ulasan}) · {toko.estimasi} · {toko.jarak}",
                     font=font(9), text_color=ABU).pack(side="left")

        ctk.CTkFrame(kanan, height=1, fg_color="#f1eae5").pack(fill="x", pady=(8, 6))
        bawah = ctk.CTkFrame(kanan, fg_color="transparent")
        bawah.pack(fill="x")
        ctk.CTkLabel(bawah, text="Mulai", font=font(9), text_color=ABU).pack(side="left")
        ctk.CTkLabel(bawah, text=" " + rupiah(toko.mulai), font=font(15, True),
                     text_color=UNGU).pack(side="left")
        ctk.CTkLabel(bawah, text="›", width=30, height=28, corner_radius=10,
                     fg_color=UNGU_MUDA, text_color=UNGU,
                     font=font(16, True)).pack(side="right")

        bind_klik(self, saat_klik)


def tombol_keranjang(parent, app, saat_klik):
    """Tombol tas belanja dengan jumlah item di keranjang."""
    jumlah = app.keranjang.jumlah_item()
    teks = "🛍️" if jumlah == 0 else f"🛍️ {jumlah}"
    return ctk.CTkButton(parent, text=teks, width=42 if jumlah == 0 else 64, height=42,
                         corner_radius=14, fg_color=PUTIH, hover_color=UNGU_MUDA,
                         text_color=TEKS, font=font(15), command=saat_klik)