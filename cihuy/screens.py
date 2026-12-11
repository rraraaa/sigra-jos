"""screens.py - semua layar TasteBite.

Alur pembeli : Awal -> Selamat datang -> Masuk / Daftar -> Beranda
               Beranda -> Toko -> Keranjang (banyak toko) -> Pembayaran QRIS -> Sukses (nomor antrian)
Alur admin   : Masuk (admin kios) -> Dashboard penjualan hari ini
"""
import random
from datetime import datetime
from tkinter import messagebox
import customtkinter as ctk

import storage
from data import STORES
from theme import *
from widgets import (rupiah, tanggal_indonesia, brand_font, muat_gambar, panel_foto,
                     buat_qr, buat_chip, bind_klik, header_kembali, AreaGulir,
                     NavBawah, Stepper, KartuToko, tombol_keranjang)

STATUS_WARNA = {"Diproses": ("#fff0d5", "#8f540c"),
                "Siap diambil": ("#e9f2e7", "#456543"),
                "Selesai": ("#ece7ee", "#6b5d70")}


# =====================================================================
#  Dasar
# =====================================================================
class Layar(ctk.CTkFrame):
    """Class induk semua layar. Menyimpan referensi ke aplikasi (self.app)."""

    def __init__(self, parent, app, warna=KRIM):
        super().__init__(parent, fg_color=warna, corner_radius=0)
        self.app = app


def kolom_input(parent, judul, placeholder, rahasia=False):
    """Satu kolom isian bergaya TasteBite. Mengembalikan CTkEntry-nya."""
    ctk.CTkLabel(parent, text=judul, font=font(12), text_color=UNGU_LOGIN,
                 anchor="w").pack(fill="x", pady=(10, 4))
    kotak = ctk.CTkFrame(parent, fg_color=INPUT_BG, border_color=UNGU_LOGIN,
                         border_width=1, corner_radius=20, height=51)
    kotak.pack(fill="x")
    kotak.pack_propagate(False)
    entri = ctk.CTkEntry(kotak, placeholder_text=placeholder,
                         show="•" if rahasia else "", fg_color="transparent",
                         border_width=0, text_color=UNGU_LOGIN,
                         placeholder_text_color=INPUT_TEKS_HINT, font=font(13), height=40)
    entri.pack(side="left", fill="x", expand=True, padx=(12, 4))
    if rahasia:
        terlihat = [False]

        def ganti(_event=None):
            terlihat[0] = not terlihat[0]
            entri.configure(show="" if terlihat[0] else "•")

        mata = ctk.CTkLabel(kotak, text="👁", font=font(16), text_color=UNGU_LOGIN)
        mata.pack(side="right", padx=(0, 14))
        mata.bind("<Button-1>", ganti)
    return entri


def tombol_utama(parent, teks, perintah):
    return ctk.CTkButton(parent, text=teks, height=51, corner_radius=26,
                         fg_color=UNGU_LOGIN, hover_color=UNGU_GELAP,
                         text_color=KRIM, font=font(16, True), command=perintah)


def lencana_status(parent, status):
    bg, teks = STATUS_WARNA.get(status, ("#ece7ee", "#6b5d70"))
    return ctk.CTkLabel(parent, text=f"  {status}  ", font=font(9, True), text_color=teks,
                        fg_color=bg, corner_radius=7, height=20)


def kartu_putih(parent, **opsi):
    return ctk.CTkFrame(parent, fg_color=PUTIH, corner_radius=18,
                        border_width=1, border_color=GARIS, **opsi)


def pindah_tab(app, kunci):
    peta = {"beranda": LayarBeranda, "jelajah": LayarJelajah,
            "pesanan": LayarPesanan, "profil": LayarProfil}
    app.tampilkan(peta[kunci])


# =====================================================================
#  Awal, selamat datang, masuk
# =====================================================================
class LayarAwal(Layar):
    def __init__(self, parent, app):
        super().__init__(parent, app, UNGU_GELAP)
        tengah = ctk.CTkFrame(self, fg_color="transparent")
        tengah.place(relx=0.5, rely=0.42, anchor="center")
        ctk.CTkLabel(tengah, text="TasteBite", font=brand_font(72),
                     text_color=KRIM).pack()
        ctk.CTkLabel(tengah, text="Pesan makanan kantin favoritmu tanpa antre\n"
                                  "lama, pantau estimasi langsung dari HP.",
                     font=font(12), text_color="#efdefa", justify="center"
                     ).pack(pady=(10, 0))
        ctk.CTkButton(self, text="Mulai pesan", width=361, height=49, corner_radius=25,
                      fg_color=KRIM, hover_color="#f1e5f6", text_color=UNGU_GELAP,
                      font=font(15, True),
                      command=lambda: app.tampilkan(LayarSelamatDatang)
                      ).place(relx=0.5, rely=1.0, y=-60, anchor="center")


class LayarSelamatDatang(Layar):
    def __init__(self, parent, app):
        super().__init__(parent, app, UNGU_GELAP)
        ctk.CTkLabel(self, text="TasteBite", font=brand_font(72),
                     text_color=KRIM).place(relx=0.5, rely=0.36, anchor="center")
        # panel bawah: sebagian turun keluar layar (30px) supaya sudut bawahnya tidak terlihat
        sheet = ctk.CTkFrame(self, fg_color=KRIM_SHEET, corner_radius=30,
                             width=LEBAR, height=260)
        sheet.pack_propagate(False)
        sheet.place(x=0, rely=1.0, y=30, anchor="sw")
        ctk.CTkLabel(sheet, text="Welcome to TasteBite!", font=font(22, True),
                     text_color=UNGU_LOGIN).pack(anchor="w", padx=26, pady=(30, 0))
        ctk.CTkLabel(sheet, text="Masuk atau buat akun baru untuk mulai\n"
                                 "menjelajahi berbagai pilihan makanan.",
                     font=font(12), text_color=UNGU_LOGIN, justify="left"
                     ).pack(anchor="w", padx=26, pady=(4, 0))
        # tombol menempel di bawah panel
        baris = ctk.CTkFrame(sheet, fg_color="transparent")
        baris.pack(side="bottom", fill="x", padx=26, pady=(0, 52))
        baris.grid_columnconfigure((0, 1), weight=1, uniform="a")
        ctk.CTkButton(baris, text="Login", height=50, corner_radius=25,
                      fg_color=UNGU_LOGIN, hover_color=UNGU_GELAP, text_color=KRIM,
                      font=font(14, True), command=lambda: app.tampilkan(LayarMasuk)
                      ).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(baris, text="Daftar", height=50, corner_radius=25,
                      fg_color="transparent", border_width=2, border_color=UNGU_LOGIN,
                      hover_color=INPUT_BG, text_color=UNGU_LOGIN, font=font(14, True),
                      command=lambda: app.tampilkan(LayarDaftar)
                      ).grid(row=0, column=1, sticky="ew", padx=(8, 0))


class LayarMasuk(Layar):
    """Login dengan 2 tab: Pembeli dan Admin toko (sesuai desain Figma).

    Tab Admin toko : masuk dengan Kode Unik + PIN, atau daftar warung baru.
    """

    def __init__(self, parent, app, admin=False):
        super().__init__(parent, app, KRIM)
        self.mode = "admin" if admin else "pembeli"
        self.in_id = None
        self.in_sandi = None

        # --- kepala ungu (sudut atasnya disembunyikan di luar layar) ---
        kepala = ctk.CTkFrame(self, fg_color=UNGU_GELAP, corner_radius=32, height=196)
        kepala.place(x=0, y=-32, relwidth=1.0)
        ctk.CTkLabel(kepala, text="SENANG KAMU DI SINI", font=font(9, True),
                     text_color=ORANYE).place(x=26, y=32 + 40)
        ctk.CTkLabel(kepala, text="Halo, Bitters! 👋", font=brand_font(36),
                     text_color=KRIM).place(x=24, y=32 + 62)
        ctk.CTkLabel(kepala, text="Pilih peranmu, sebelum masuk ke arena kuliner.",
                     font=font(11), text_color="#efdefa").place(x=26, y=32 + 122)
        ctk.CTkButton(kepala, text="←", width=34, height=34, corner_radius=17,
                      fg_color="#512969", hover_color=UNGU, text_color=KRIM, font=font(15, True),
                      command=lambda: app.tampilkan(LayarSelamatDatang)
                      ).place(relx=1.0, x=-20, y=32 + 14, anchor="ne")
        ctk.CTkFrame(self, fg_color="transparent", height=164).pack(fill="x")   # ruang kepala

        # --- pilihan peran ---
        pilih = ctk.CTkFrame(self, fg_color=PUTIH, corner_radius=20, height=62,
                             border_width=1, border_color=GARIS)
        pilih.pack(fill="x", padx=14, pady=(14, 0))
        pilih.pack_propagate(False)
        pilih.grid_propagate(False)
        pilih.grid_columnconfigure((0, 1), weight=1, uniform="peran")
        pilih.grid_rowconfigure(0, weight=1)
        self.tab = {}
        for kol, (kunci, teks) in enumerate((("pembeli", "🛍  Pembeli"),
                                             ("admin", "🏪  Admin toko"))):
            t = ctk.CTkButton(pilih, text=teks, height=44, corner_radius=16, font=font(13, True),
                              command=lambda k=kunci: self.ganti_mode(k))
            t.grid(row=0, column=kol, sticky="nsew", padx=8, pady=9)
            self.tab[kunci] = t

        # --- kartu formulir (bisa digulir kalau layarnya pendek) ---
        self.isi = AreaGulir(self, fg_color="transparent", corner_radius=0)
        self.isi.pack(fill="both", expand=True, pady=(8, 0))
        self.kartu = ctk.CTkFrame(self.isi, fg_color=PUTIH, corner_radius=22,
                                  border_width=1, border_color=GARIS)
        self.kartu.pack(fill="x", padx=14, pady=(4, 18))
        self.ganti_mode(self.mode)
        kepala.tkraise()

    # ---------- isi yang berubah sesuai tab ----------
    def ganti_mode(self, mode):
        self.mode = mode
        for kunci, tombol in self.tab.items():
            if kunci == mode:
                tombol.configure(fg_color=UNGU_GELAP, hover_color=UNGU_GELAP, text_color="white")
            else:
                tombol.configure(fg_color="transparent", hover_color=UNGU_MUDA, text_color=TEKS)
        for w in self.kartu.winfo_children():
            w.destroy()
        isi = ctk.CTkFrame(self.kartu, fg_color="transparent")
        isi.pack(fill="x", padx=20, pady=(16, 20))

        ctk.CTkLabel(isi, text="Login", font=font(28, True), text_color=UNGU_GELAP,
                     anchor="w").pack(fill="x")
        if mode == "admin":
            ctk.CTkLabel(isi, text="Lihat perkembangan akunmu!", font=font(12),
                         text_color=UNGU_LOGIN, anchor="w").pack(fill="x")
            self.in_id = kolom_input(isi, "Kode Unik", "contoh: BURGER01")
            self.in_sandi = kolom_input(isi, "PIN ADMIN", "masukkan PIN", rahasia=True)
            ctk.CTkLabel(isi, text="Akun contoh:  BURGER01  ·  PIN 123456", font=font(10),
                         text_color=ABU, anchor="w").pack(fill="x", pady=(8, 0))
            ctk.CTkFrame(isi, height=10, fg_color="transparent").pack()
            tombol_utama(isi, "Masuk Login Terverifikasi", self.masuk).pack(fill="x")
            ctk.CTkButton(isi, text="+ Daftar Warung Baru di TasteBite", height=51,
                          corner_radius=26, fg_color="#bfae8f", hover_color="#ab9a7b",
                          text_color="white", font=font(13, True),
                          command=self.buka_daftar_warung).pack(fill="x", pady=(10, 0))
        else:
            ctk.CTkLabel(isi, text="Selamat datang kembali. Yuk, lanjut cari makan.",
                         font=font(12), text_color=UNGU_LOGIN, anchor="w").pack(fill="x")
            self.in_id = kolom_input(isi, "Email atau nomor HP", "nama@email.com atau nomor HP")
            self.in_sandi = kolom_input(isi, "Kata sandi", "masukkan kata sandi", rahasia=True)
            lupa = ctk.CTkLabel(isi, text="Lupa kata sandi ?", font=font(10), text_color=UNGU_LOGIN)
            lupa.pack(anchor="e", pady=(8, 0))
            lupa.bind("<Button-1>", lambda e: messagebox.showinfo(
                "Lupa kata sandi", "Fitur ini belum tersedia. Hubungi admin kampus."))
            ctk.CTkFrame(isi, height=10, fg_color="transparent").pack()
            tombol_utama(isi, "Masuk", self.masuk).pack(fill="x")
            bawah = ctk.CTkFrame(isi, fg_color="transparent")
            bawah.pack(pady=(14, 0))
            ctk.CTkLabel(bawah, text="Belum punya akun?", font=font(12),
                         text_color="#6b6b6b").pack(side="left")
            daftar = ctk.CTkLabel(bawah, text=" Daftar", font=font(12, True), text_color=UNGU_LOGIN)
            daftar.pack(side="left")
            daftar.bind("<Button-1>", lambda e: self.app.tampilkan(LayarDaftar))
        self.in_sandi.bind("<Return>", lambda e: self.masuk())

    def masuk(self):
        identitas = self.in_id.get().strip()
        sandi = self.in_sandi.get()
        admin = self.mode == "admin"
        if identitas == "" or sandi == "":
            messagebox.showwarning("Belum lengkap", "Isi kode unik dan PIN dulu ya." if admin
                                   else "Isi email/nomor HP dan kata sandi dulu ya.")
            return
        user, pesan = storage.masuk(identitas, sandi, "admin" if admin else "pembeli")
        if user is None:
            messagebox.showerror("Gagal masuk", pesan)
            return
        self.app.user = user
        self.app.tampilkan(LayarAdmin if admin else LayarBeranda)

    # ---------- jendela "Tambah Warung Baru" ----------
    def buka_daftar_warung(self):
        lapis = ctk.CTkFrame(self, fg_color="#e6dce8", corner_radius=0)
        lapis.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        kartu = ctk.CTkFrame(lapis, fg_color=KRIM, corner_radius=22,
                             border_width=1, border_color=GARIS)
        kartu.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9)
        dalam = ctk.CTkFrame(kartu, fg_color="transparent")
        dalam.pack(fill="x", padx=20, pady=18)
        ctk.CTkLabel(dalam, text="MITRA BARU", font=font(9, True), text_color=ORANYE,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(dalam, text="Tambah Warung Baru", font=font(19, True),
                     text_color=TEKS, anchor="w").pack(fill="x", pady=(0, 6))

        def isian(induk, judul, hint, rahasia=False):
            ctk.CTkLabel(induk, text=judul, font=font(11), text_color=TEKS,
                         anchor="w").pack(fill="x", pady=(8, 3))
            e = ctk.CTkEntry(induk, placeholder_text=hint, height=38, corner_radius=14,
                             fg_color=INPUT_BG, border_color=UNGU_LOGIN, border_width=1,
                             text_color=UNGU_LOGIN, placeholder_text_color=INPUT_TEKS_HINT,
                             font=font(12), show="•" if rahasia else "")
            e.pack(fill="x")
            return e

        def dua_kolom():
            b = ctk.CTkFrame(dalam, fg_color="transparent")
            b.pack(fill="x")
            b.grid_columnconfigure((0, 1), weight=1, uniform="k")
            kiri = ctk.CTkFrame(b, fg_color="transparent")
            kiri.grid(row=0, column=0, sticky="ew", padx=(0, 6))
            kanan = ctk.CTkFrame(b, fg_color="transparent")
            kanan.grid(row=0, column=1, sticky="ew", padx=(6, 0))
            return kiri, kanan

        e_nama = isian(dalam, "Nama Warung", "contoh: Bakso Pak Slamet")
        kiri, kanan = dua_kolom()
        e_kode = isian(kiri, "Kode Login Unik", "BAKSO01")
        e_tag = isian(kanan, "Tagline Singkat", "Bakso urat jumbo")
        kiri, kanan = dua_kolom()
        e_ikon = isian(kiri, "Ikon/Logo Warung", "🍜")
        e_pin = isian(kanan, "PIN Admin (4-8 angka)", "1234", rahasia=True)
        ctk.CTkLabel(dalam, text="Menu Andalan Utama", font=font(11), text_color=TEKS,
                     anchor="w").pack(fill="x", pady=(8, 3))
        kiri, kanan = dua_kolom()
        e_menu = ctk.CTkEntry(kiri, placeholder_text="Nama menu", height=38, corner_radius=14,
                              fg_color=INPUT_BG, border_color=UNGU_LOGIN, border_width=1,
                              text_color=UNGU_LOGIN, placeholder_text_color=INPUT_TEKS_HINT,
                              font=font(12))
        e_menu.pack(fill="x")
        e_harga = ctk.CTkEntry(kanan, placeholder_text="Harga (Rp)", height=38, corner_radius=14,
                               fg_color=INPUT_BG, border_color=UNGU_LOGIN, border_width=1,
                               text_color=UNGU_LOGIN, placeholder_text_color=INPUT_TEKS_HINT,
                               font=font(12))
        e_harga.pack(fill="x")

        def simpan():
            nama = e_nama.get().strip()
            kode = e_kode.get().strip().upper()
            pin = e_pin.get().strip()
            menu = e_menu.get().strip()
            harga = e_harga.get().strip().replace(".", "")
            if len(nama) < 3:
                messagebox.showwarning("Nama warung", "Nama warung minimal 3 huruf.")
            elif not (4 <= len(kode) <= 12 and kode.isalnum()):
                messagebox.showwarning("Kode unik", "Kode unik 4-12 karakter, huruf/angka saja.")
            elif not storage.kode_tersedia(kode):
                messagebox.showerror("Kode unik", "Kode itu sudah dipakai warung lain.")
            elif not (pin.isdigit() and 4 <= len(pin) <= 8):
                messagebox.showwarning("PIN", "PIN admin harus 4-8 angka.")
            elif menu == "":
                messagebox.showwarning("Menu", "Isi nama menu andalan dulu ya.")
            elif not harga.isdigit() or int(harga) < 1000:
                messagebox.showwarning("Harga", "Harga menu minimal Rp1.000 (angka saja).")
            else:
                toko = storage.daftar_warung(nama, kode, e_tag.get(), e_ikon.get(),
                                             menu, int(harga), pin)
                STORES.append(toko)
                messagebox.showinfo("Warung aktif!",
                                    f"{toko.nama} sudah aktif di TasteBite.\n\n"
                                    f"Masuk dengan Kode Unik: {kode}\nPIN: {pin}")
                lapis.destroy()
                self.ganti_mode("admin")
                self.in_id.insert(0, kode)

        ctk.CTkButton(dalam, text="SIMPAN DAN AKTIFKAN WARUNG", height=46, corner_radius=23,
                      fg_color=UNGU_GELAP, hover_color=UNGU, text_color="white",
                      font=font(11, True), command=simpan).pack(fill="x", pady=(16, 0))
        batal = ctk.CTkLabel(dalam, text="Batal", font=font(11, True), text_color=ABU)
        batal.pack(pady=(10, 0))
        batal.bind("<Button-1>", lambda e: lapis.destroy())


# =====================================================================
#  Daftar (3 langkah): data diri -> kata sandi -> verifikasi
# =====================================================================
class LayarDaftar(Layar):
    def __init__(self, parent, app):
        super().__init__(parent, app, KRIM_SHEET)
        ctk.CTkButton(self, text="←", width=40, height=40, corner_radius=20,
                      fg_color=INPUT_BG, hover_color="#d4c2da", text_color=UNGU_LOGIN,
                      font=font(16, True), command=lambda: app.tampilkan(LayarSelamatDatang)
                      ).pack(anchor="w", padx=26, pady=(24, 0))

        # tombol bawah dipasang lebih dulu supaya selalu terlihat
        bawah = ctk.CTkFrame(self, fg_color="transparent")
        bawah.pack(side="bottom", pady=(0, 14))
        ctk.CTkLabel(bawah, text="Sudah punya akun ?", font=font(12),
                     text_color="#6b6b6b").pack(side="left")
        masuk = ctk.CTkLabel(bawah, text=" Masuk", font=font(12, True), text_color=UNGU_LOGIN)
        masuk.pack(side="left")
        masuk.bind("<Button-1>", lambda e: app.tampilkan(LayarMasuk))
        tombol_utama(self, "Lanjut", self.lanjut).pack(side="bottom", fill="x",
                                                       padx=26, pady=(8, 8))

        isi = AreaGulir(self, fg_color="transparent")
        isi.pack(fill="both", expand=True, padx=16)
        ctk.CTkLabel(isi, text="Daftar akun TasteBite kamu", font=font(26, True),
                     text_color=UNGU_LOGIN, anchor="w", justify="left",
                     wraplength=340).pack(fill="x", pady=(12, 0))
        ctk.CTkLabel(isi, text="Isi data dirimu untuk mulai pesan makanan",
                     font=font(12), text_color=UNGU_LOGIN, anchor="w").pack(fill="x")

        self.in_nama = kolom_input(isi, "Nama panjang", "Nama lengkap")
        self.in_telepon = kolom_input(isi, "Nomor telepon", "08xxxxxxxxxx")
        self.in_email = kolom_input(isi, "Email", "nama@email.com")
        self.in_nim = kolom_input(isi, "NIM", "Nomor induk mahasiswa")

        ctk.CTkLabel(isi, text="Status", font=font(12), text_color=UNGU_LOGIN,
                     anchor="w").pack(fill="x", pady=(14, 4))
        self.status = ctk.StringVar(value="Mahasiswa")
        baris = ctk.CTkFrame(isi, fg_color="transparent")
        baris.pack(fill="x")
        for nilai in ("Mahasiswa", "Umum"):
            ctk.CTkRadioButton(baris, text=nilai, variable=self.status, value=nilai,
                               fg_color=UNGU_LOGIN, hover_color=UNGU,
                               text_color=UNGU_LOGIN, font=font(12),
                               command=self.ubah_status).pack(side="left", padx=(0, 30))

    def ubah_status(self):
        # Umum tidak punya NIM -> kolom NIM dimatikan
        if self.status.get() == "Umum":
            self.in_nim.delete(0, "end")
            self.in_nim.configure(state="disabled")
        else:
            self.in_nim.configure(state="normal")

    def lanjut(self):
        nama = self.in_nama.get().strip()
        telepon = self.in_telepon.get().strip().replace(" ", "").replace("-", "")
        email = self.in_email.get().strip().lower()
        nim = self.in_nim.get().strip()
        status = self.status.get()

        if nama == "":
            messagebox.showwarning("Belum lengkap", "Nama panjang wajib diisi.")
        elif not telepon.isdigit() or not (9 <= len(telepon) <= 14):
            messagebox.showwarning("Nomor telepon", "Nomor telepon harus 9-14 angka.")
        elif "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showwarning("Email", "Format email belum benar.")
        elif status == "Mahasiswa" and not nim.isdigit():
            messagebox.showwarning("NIM", "NIM wajib diisi (angka saja) untuk mahasiswa.")
        elif storage.sudah_terdaftar(email, telepon):
            messagebox.showerror("Sudah terdaftar", "Email atau nomor telepon ini sudah dipakai.")
        else:
            data = {"nama": nama, "telepon": telepon, "email": email,
                    "nim": nim, "status": status}
            self.app.tampilkan(LayarSandi, data=data)


class LayarSandi(Layar):
    def __init__(self, parent, app, data):
        super().__init__(parent, app, KRIM_SHEET)
        self.data = data
        ctk.CTkButton(self, text="←", width=40, height=40, corner_radius=20,
                      fg_color=INPUT_BG, hover_color="#d4c2da", text_color=UNGU_LOGIN,
                      font=font(16, True), command=lambda: app.tampilkan(LayarDaftar)
                      ).pack(anchor="w", padx=26, pady=(24, 0))
        tombol_utama(self, "Buat Akun", self.buat).pack(fill="x", padx=26, pady=(0, 30), side="bottom")
        isi = ctk.CTkFrame(self, fg_color="transparent")
        isi.pack(fill="both", expand=True, padx=26)
        ctk.CTkLabel(isi, text="Buat kata sandi", font=font(26, True),
                     text_color=UNGU_LOGIN, anchor="w").pack(fill="x", pady=(12, 0))
        ctk.CTkLabel(isi, text="Minimal 6 karakter. Jaga kerahasiaannya ya.",
                     font=font(12), text_color=UNGU_LOGIN, anchor="w").pack(fill="x")
        self.in_sandi = kolom_input(isi, "Buat Kata Sandi", "minimal 6 karakter", rahasia=True)
        self.in_ulang = kolom_input(isi, "Konfirmasi Kata Sandi", "ulangi kata sandi", rahasia=True)

    def buat(self):
        sandi = self.in_sandi.get()
        if len(sandi) < 6:
            messagebox.showwarning("Kata sandi", "Kata sandi minimal 6 karakter.")
        elif sandi != self.in_ulang.get():
            messagebox.showwarning("Kata sandi", "Konfirmasi kata sandi tidak sama.")
        else:
            self.app.tampilkan(LayarVerifikasi, data=self.data, sandi=sandi)


class LayarVerifikasi(Layar):
    """Verifikasi 5 digit. Pengiriman SMS-nya disimulasikan lewat jendela pesan."""

    def __init__(self, parent, app, data, sandi):
        self._job = None
        super().__init__(parent, app, KRIM_SHEET)
        self.data = data
        self.sandi = sandi
        self.sisa = 35
        self.kode = ""

        ctk.CTkButton(self, text="←", width=40, height=40, corner_radius=20,
                      fg_color=INPUT_BG, hover_color="#d4c2da", text_color=UNGU_LOGIN,
                      font=font(16, True), command=lambda: app.tampilkan(LayarSandi, data=data)
                      ).pack(anchor="w", padx=26, pady=(24, 0))
        tombol_utama(self, "Verifikasi", self.verifikasi).pack(
            fill="x", padx=26, pady=(0, 6), side="bottom")
        salah = ctk.CTkLabel(self, text="Salah nomor ? Ulangi", font=font(12, True),
                             text_color=UNGU_LOGIN)
        salah.pack(side="bottom", pady=(0, 24))
        salah.bind("<Button-1>", lambda e: app.tampilkan(LayarDaftar))

        ctk.CTkLabel(self, text="Verifikasi akunmu", font=font(26, True),
                     text_color=UNGU_LOGIN, anchor="w").pack(fill="x", padx=26, pady=(12, 0))
        ctk.CTkLabel(self, text="Masukkan kode verifikasi 5 digit yang telah kami\n"
                                "kirimkan ke nomor telepon Anda",
                     font=font(12), text_color=UNGU_LOGIN, anchor="w",
                     justify="left").pack(fill="x", padx=26)

        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.pack(pady=(34, 0))
        self.kotak = []
        for i in range(5):
            e = ctk.CTkEntry(baris, width=56, height=80, corner_radius=18, justify="center",
                             font=font(28, True), fg_color=INPUT_BG, border_color=UNGU_LOGIN,
                             border_width=1, text_color=UNGU_LOGIN)
            e.pack(side="left", padx=5)
            e.bind("<KeyRelease>", lambda ev, n=i: self.ketik(n))
            self.kotak.append(e)

        self.label_timer = ctk.CTkLabel(self, text="", font=font(12), text_color=UNGU_LOGIN)
        self.label_timer.pack(pady=(22, 0))
        self.label_timer.bind("<Button-1>", lambda e: self.kirim_ulang())

        self.kirim_kode()
        self.tik()

    # --- kode verifikasi ---
    def kirim_kode(self):
        self.kode = str(random.randint(10000, 99999))
        self.sisa = 35
        # Di aplikasi sungguhan kode dikirim lewat SMS. Di sini kita tampilkan saja.
        self.after(200, lambda: messagebox.showinfo(
            "Simulasi SMS", f"Kode verifikasi TasteBite kamu: {self.kode}"))

    def kirim_ulang(self):
        if self.sisa == 0:
            self.kirim_kode()
            self.tik()

    def tik(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        if self.sisa > 0:
            self.label_timer.configure(text=f"Kirim ulang kode dalam 00 . {self.sisa:02d}")
            self.sisa -= 1
            self._job = self.after(1000, self.tik)
        else:
            self.label_timer.configure(text="Kirim ulang kode", font=font(12, True))

    def destroy(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        super().destroy()

    def ketik(self, i):
        teks = self.kotak[i].get()
        if len(teks) > 1:                    # hanya 1 karakter per kotak
            self.kotak[i].delete(0, "end")
            self.kotak[i].insert(0, teks[-1])
        if teks and i < 4:
            self.kotak[i + 1].focus()

    def verifikasi(self):
        isi = "".join(kotak.get() for kotak in self.kotak)
        if isi != self.kode:
            messagebox.showerror("Kode salah", "Kode verifikasi tidak cocok. Coba lagi.")
            return
        d = self.data
        user = storage.daftar(d["nama"], d["telepon"], d["email"], d["status"], d["nim"], self.sandi)
        self.app.user = user
        messagebox.showinfo("Berhasil", f"Akunmu sudah jadi, {user['nama'].split()[0]}!")
        self.app.tampilkan(LayarBeranda)


# =====================================================================
#  Layar dengan navigasi bawah: Beranda, Jelajah, Pesanan, Profil
# =====================================================================
class LayarTab(Layar):
    TAB = ""

    def __init__(self, parent, app):
        super().__init__(parent, app, KRIM)
        NavBawah(self, self.TAB, lambda k: pindah_tab(self.app, k)).pack(side="bottom", fill="x")
        self.isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        self.isi.pack(fill="both", expand=True)


class LayarBeranda(LayarTab):
    TAB = "beranda"
    CHIP = ["Semua", "Burger", "Nusantara", "Jus"]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.atas = ctk.CTkFrame(self, fg_color=KRIM, corner_radius=0)
        self.atas.pack(fill="x", before=self.isi._parent_frame)

        self.kategori = "Semua"
        self.kata = ""
        self.chip_tombol = {}
        self.bangun_atas()
        self.bangun_pencarian()
        self.bangun_promo()
        self.bangun_chip()
        self.daftar = ctk.CTkFrame(self.isi, fg_color="transparent")
        self.daftar.pack(fill="x")
        self.tampilkan_toko()

    # --- bagian-bagian layar ---
    def bangun_atas(self):
        baris = ctk.CTkFrame(self.atas, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(10, 0))
        kiri = ctk.CTkFrame(baris, fg_color="transparent")
        kiri.pack(side="left")
        nama_depan = self.app.user["nama"].split()[0]
        ctk.CTkLabel(kiri, text=f"Halo {nama_depan}, mau makan apa?", font=font(12),
                     text_color=ABU, anchor="w").pack(anchor="w")
        ctk.CTkLabel(kiri, text="tastebite", font=font(30, True),
                     text_color=UNGU).pack(anchor="w")
        
        kanan = ctk.CTkFrame(baris, fg_color="transparent")
        kanan.pack(side="right")
        ctk.CTkButton(kanan, text="🔔", width=42, height=42, corner_radius=14,
                      fg_color=PUTIH, hover_color=UNGU_MUDA, text_color=TEKS, font=font(15),
                      command=lambda: messagebox.showinfo("Notifikasi", "Belum ada notifikasi baru.")
                      ).pack(side="left", padx=(0, 8))
        tombol_keranjang(kanan, self.app,
                         lambda: self.app.tampilkan(LayarKeranjang)).pack(side="left")

    def bangun_pencarian(self):
        baris = ctk.CTkFrame(self.atas, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(14, 0))
        kotak = ctk.CTkFrame(baris, fg_color=PUTIH, corner_radius=16, height=44)
        kotak.pack(side="left", fill="x", expand=True)
        kotak.pack_propagate(False)
        ctk.CTkLabel(kotak, text="🔍", font=font(14)).pack(side="left", padx=(12, 0))
        self.cari = ctk.CTkEntry(kotak, placeholder_text="Cari makanan, minuman, atau toko",
                                 border_width=0, fg_color="transparent", text_color=TEKS,
                                 placeholder_text_color=ABU, font=font(12), height=40)
        self.cari.pack(side="left", fill="x", expand=True, padx=(4, 8))
        self.cari.bind("<KeyRelease>", lambda e: self.saat_cari())
        if self.TAB == "beranda":
            ctk.CTkButton(baris, text="⚙", width=43, height=44, corner_radius=14,
                          fg_color=PUTIH, hover_color=UNGU_MUDA, text_color=UNGU, font=font(16),
                          command=lambda: pindah_tab(self.app, "jelajah")
                          ).pack(side="left", padx=(8, 0))

    def bangun_promo(self):
        promo = ctk.CTkFrame(self.atas, fg_color=UNGU_GELAP, corner_radius=24, height=176)
        promo.pack(fill="x", padx=14, pady=(14, 0))
        promo.pack_propagate(False)
        foto = muat_gambar("promo|Burger, Nasi, dan Jus Jeruk", 190, 150, 24)
        if foto:
            ctk.CTkLabel(promo, text="", image=foto, fg_color="transparent"
                         ).place(relx=1.0, rely=1.0, anchor="se")
        else:
            ctk.CTkLabel(promo, text="🍔🍛🍹", font=font(38), text_color="#f4d3ff"
                         ).place(relx=1, x=-14, rely=0.55, anchor="e")
        kiri = ctk.CTkFrame(promo, fg_color="transparent")
        kiri.pack(side="left", padx=18, pady=16, anchor="w")
        ctk.CTkLabel(kiri, text="RASA ENAK, HARGA HEMAT", font=font(8, True),
                     text_color="#f4d3ff").pack(anchor="w")
        ctk.CTkLabel(kiri, text="Satu aplikasi,\nbanyak rasa.", font=font(24, True),
                     text_color="white", justify="left").pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(kiri, text="Diskon hingga 30% hari ini", font=font(10),
                     text_color="#efdefa").pack(anchor="w", pady=(4, 8))
        ctk.CTkButton(kiri, text="Lihat promo  →", width=114, height=30, corner_radius=15,
                      fg_color=ORANYE, hover_color="#e0951a", text_color=ORANYE_TEKS,
                      font=font(10, True), command=self.lihat_promo).pack(anchor="w")

    def lihat_promo(self):
        baris = []
        for toko in STORES:
            if toko.voucher_teks:
                baris.append(f"• {toko.nama}: {toko.voucher_teks}")
        messagebox.showinfo("Promo hari ini", "\n".join(baris))

    def bangun_chip(self):
        baris = ctk.CTkFrame(self.atas, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(14, 0))
        for nama in self.CHIP:
            tombol = buat_chip(baris, nama, lambda n=nama: self.pilih_chip(n))
            tombol.pack(side="left", padx=(0, 8))
            self.chip_tombol[nama] = tombol
        self.warnai_chip()

    def warnai_chip(self):
        for nama, tombol in self.chip_tombol.items():
            if nama == self.kategori:
                tombol.configure(fg_color=UNGU, text_color="white", hover_color=UNGU_GELAP)
            else:
                tombol.configure(fg_color=PUTIH, text_color=ABU, hover_color=UNGU_MUDA)

    def pilih_chip(self, nama):
        self.kategori = nama
        self.warnai_chip()
        self.tampilkan_toko()

    def saat_cari(self):
        self.kata = self.cari.get().strip().lower()
        self.tampilkan_toko()

    # --- daftar toko ---
    def lolos(self, toko):
        if self.kategori == "Rating 4,5+" and toko.rating < 4.5:
            return False
        if self.kategori == "Di bawah 30rb" and toko.mulai >= 30000:
            return False
        if self.kategori in ("Burger", "Nusantara", "Jus") and toko.grup != self.kategori:
            return False
        if self.kata != "":
            teks = (toko.nama + " " + toko.jenis + " " + toko.tagline).lower()
            for item in toko.menu:
                teks += " " + item.nama.lower()
            if self.kata not in teks:
                return False
        return True

    def tampilkan_toko(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        hasil = [toko for toko in STORES if self.lolos(toko)]

        kepala = ctk.CTkFrame(self.daftar, fg_color="transparent")
        kepala.pack(fill="x", padx=14, pady=(16, 0))
        ctk.CTkLabel(kepala, text="Toko pilihan untukmu", font=font(18, True),
                     text_color=TEKS).pack(side="left")
        ctk.CTkLabel(kepala, text=f"{len(hasil)} toko", font=font(11, True),
                     text_color=UNGU).pack(side="right")
        ctk.CTkLabel(self.daftar, text="Beda selera? Semua ada di sini.", font=font(11),
                     text_color=ABU, anchor="w").pack(fill="x", padx=14, pady=(0, 4))

        if len(hasil) == 0:
            ctk.CTkLabel(self.daftar, text="Toko atau menu yang kamu cari tidak ditemukan.",
                         font=font(12), text_color=ABU).pack(pady=40)
        for toko in hasil:
            KartuToko(self.daftar, toko,
                      lambda t=toko: self.app.tampilkan(LayarToko, toko=t)
                      ).pack(fill="x", padx=14, pady=7)


class LayarJelajah(LayarBeranda):
    """Sama seperti beranda, tapi tanpa banner dan dengan filter rating/harga."""
    TAB = "jelajah"
    CHIP = ["Semua", "Rating 4,5+", "Di bawah 30rb"]

    def bangun_atas(self):
        baris = ctk.CTkFrame(self.atas, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(10, 0))
        kiri = ctk.CTkFrame(baris, fg_color="transparent")
        kiri.pack(side="left")
        ctk.CTkLabel(kiri, text="Jelajah", font=font(30, True),
                     text_color=UNGU).pack(anchor="w")
        ctk.CTkLabel(kiri, text="Temukan warung dan menu favoritmu", font=font(12),
                     text_color=ABU).pack(anchor="w")
        tombol_keranjang(baris, self.app,
                         lambda: self.app.tampilkan(LayarKeranjang)).pack(side="right")

    def bangun_promo(self):
        pass


# =====================================================================
#  Detail toko
# =====================================================================
class LayarToko(Layar):
    def __init__(self, parent, app, toko):
        super().__init__(parent, app, KRIM)
        self.toko = toko
        k = app.keranjang
        self.qty = k.jumlah_di_toko(toko.toko_id)       # lanjutkan pesanan yang tadi
        self.sudah_di_keranjang = k.ada_toko(toko.toko_id)
        self.kat_aktif = toko.kategori_menu[0]
        self.chip_tombol = {}

        # bar bawah dibuat dulu supaya menempel di bawah
        self.bar = ctk.CTkFrame(self, fg_color="#fffcf8", corner_radius=0, height=120)
        self.bar.pack(side="bottom", fill="x")
        self.bar.pack_propagate(False)
        ctk.CTkFrame(self.bar, height=1, fg_color="#f0e5e0", corner_radius=0).pack(fill="x")
        atas = ctk.CTkFrame(self.bar, fg_color="transparent")
        atas.pack(fill="x", padx=24, pady=(10, 6))
        self.lbl_jumlah = ctk.CTkLabel(atas, text="", font=font(11), text_color=ABU)
        self.lbl_jumlah.pack(side="left")
        self.lbl_total = ctk.CTkLabel(atas, text="", font=font(16, True), text_color=UNGU)
        self.lbl_total.pack(side="right")
        self.tombol_tambah = ctk.CTkButton(self.bar, text="", height=52,
                                           corner_radius=26, fg_color=UNGU, hover_color=UNGU_GELAP,
                                           text_color="white", font=font(14, True),
                                           command=self.tambah_ke_keranjang)
        self.tombol_tambah.pack(fill="x", padx=24)
        ctk.CTkLabel(self.bar, text="Harga belum termasuk biaya layanan",
                     font=font(9), text_color=ABU_MUDA).pack(pady=(4, 0))

        header_kembali(self, "Detail toko", lambda: app.tampilkan(LayarBeranda),
                       ikon_kanan="🛍️", saat_kanan=lambda: app.tampilkan(LayarKeranjang))

        self.isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        self.isi.pack(fill="both", expand=True)

        panel_foto(self.isi, toko.gambar, toko.emoji, 352, 176, radius=24
                   ).pack(padx=14, pady=(4, 0))
        self.bangun_info()
        self.bangun_menu()
        self.segarkan_bar()

    def bangun_info(self):
        t = self.toko
        info = ctk.CTkFrame(self.isi, fg_color="transparent")
        info.pack(fill="x", padx=14, pady=(14, 0))
        ctk.CTkLabel(info, text=t.jenis.upper(), font=font(9, True), text_color=ABU_MUDA,
                     anchor="w").pack(fill="x")
        baris = ctk.CTkFrame(info, fg_color="transparent")
        baris.pack(fill="x")
        ctk.CTkLabel(baris, text=t.nama, font=font(22, True), text_color=TEKS).pack(side="left")
        ctk.CTkLabel(baris, text="● Buka", font=font(11, True), text_color=HIJAU).pack(side="right")
        ctk.CTkLabel(info, text=t.tagline, font=font(11), text_color=ABU, anchor="w").pack(fill="x")

        ringkas = ctk.CTkFrame(self.isi, fg_color=PUTIH, corner_radius=16,
                               border_width=1, border_color=GARIS, height=44)
        ringkas.pack(fill="x", padx=14, pady=(12, 0))
        ringkas.pack_propagate(False)
        for teks in (f"★ {t.rating_teks()} ({t.ulasan})", f"⏱ {t.estimasi}"):
            ctk.CTkLabel(ringkas, text=teks, font=font(10, True),
                         text_color=TEKS).pack(side="left", expand=True)

        if t.voucher_teks:
            v = ctk.CTkFrame(self.isi, fg_color=UNGU_MUDA, corner_radius=14, height=43)
            v.pack(fill="x", padx=14, pady=(10, 0))
            v.pack_propagate(False)
            ctk.CTkLabel(v, text=f"🎟  {t.voucher_teks}", font=font(10, True),
                         text_color=UNGU).pack(side="left", padx=14)

    def bangun_menu(self):
        kepala = ctk.CTkFrame(self.isi, fg_color="transparent")
        kepala.pack(fill="x", padx=14, pady=(16, 0))
        ctk.CTkLabel(kepala, text="Menu favorit", font=font(17, True),
                     text_color=TEKS).pack(side="left")
        ctk.CTkLabel(kepala, text=f"{len(self.toko.menu)} menu", font=font(11),
                     text_color=ABU).pack(side="right")
        baris = ctk.CTkFrame(self.isi, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(8, 0))
        for nama in self.toko.kategori_menu:
            tombol = buat_chip(baris, nama, lambda n=nama: self.pilih_kategori(n), tinggi=28)
            tombol.pack(side="left", padx=(0, 8))
            self.chip_tombol[nama] = tombol
        self.warnai_chip()
        self.daftar = ctk.CTkFrame(self.isi, fg_color="transparent")
        self.daftar.pack(fill="x")
        self.tampilkan_menu()

    def warnai_chip(self):
        for nama, tombol in self.chip_tombol.items():
            if nama == self.kat_aktif:
                tombol.configure(fg_color=UNGU, text_color="white", hover_color=UNGU_GELAP)
            else:
                tombol.configure(fg_color=PUTIH, text_color=ABU, hover_color=UNGU_MUDA)

    def pilih_kategori(self, nama):
        self.kat_aktif = nama
        self.warnai_chip()
        self.tampilkan_menu()

    def tampilkan_menu(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        for item in self.toko.menu:
            if self.kat_aktif == "Populer":
                tampil = item.populer
            else:
                tampil = item.kategori == self.kat_aktif
            if tampil:
                self.kartu_menu(item)

    def kartu_menu(self, item):
        kartu = ctk.CTkFrame(self.daftar, fg_color=PUTIH, corner_radius=20,
                             border_width=1, border_color=GARIS)
        kartu.pack(fill="x", padx=14, pady=6)
        panel_foto(kartu, item.gambar, item.emoji, 100, 128, radius=16
                   ).pack(side="left", padx=12, pady=12)
        kanan = ctk.CTkFrame(kartu, fg_color="transparent")
        kanan.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=12)
        if item.badge:
            ctk.CTkLabel(kanan, text=item.badge, font=font(9, True),
                         text_color=UNGU).pack(anchor="w")
        ctk.CTkLabel(kanan, text=item.nama, font=font(14, True), text_color=TEKS,
                     anchor="w", justify="left", wraplength=190).pack(anchor="w")
        ctk.CTkLabel(kanan, text=item.deskripsi, font=font(9), text_color=ABU,
                     anchor="w", justify="left", wraplength=190).pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(kanan, text=rupiah(item.harga), font=font(14, True),
                     text_color=UNGU).pack(anchor="w", pady=(4, 4))
        baris = ctk.CTkFrame(kanan, fg_color="transparent")
        baris.pack(anchor="w")
        Stepper(baris, self.qty.get(item.item_id, 0),
                lambda n, i=item: self.ubah_jumlah(i, n)).pack(side="left")
        ctk.CTkLabel(baris, text=" porsi", font=font(10), text_color=ABU).pack(side="left")

    def ubah_jumlah(self, item, jumlah):
        self.qty[item.item_id] = jumlah
        self.segarkan_bar()

    def hitung(self):
        jumlah = 0
        total = 0
        for item_id, n in self.qty.items():
            if n > 0:
                jumlah += n
                total += self.toko.cari_item(item_id).harga * n
        return jumlah, total

    def segarkan_bar(self):
        jumlah, total = self.hitung()
        self.lbl_jumlah.configure(text=f"{jumlah} item dipilih")
        self.lbl_total.configure(text=rupiah(total))
        if jumlah > 0:
            teks = "Perbarui keranjang  ›" if self.sudah_di_keranjang else "🛍️  Tambah ke keranjang  ›"
            self.tombol_tambah.configure(text=teks, state="normal", fg_color=UNGU)
        elif self.sudah_di_keranjang:
            self.tombol_tambah.configure(text="Hapus toko ini dari keranjang",
                                         state="normal", fg_color=MERAH)
        else:
            self.tombol_tambah.configure(text="🛍️  Tambah ke keranjang  ›",
                                         state="disabled", fg_color="#cfc2d6")

    def tambah_ke_keranjang(self):
        k = self.app.keranjang
        jumlah, _ = self.hitung()
        k.ganti_isi_toko(self.toko, self.qty)         # pesanan toko lain tetap aman
        if jumlah == 0:
            self.app.tampilkan(LayarKeranjang)
            return
        lihat = messagebox.askyesno(
            "Masuk keranjang",
            f"Pesanan dari {self.toko.nama} sudah masuk keranjang.\n\n"
            "Yes = lihat keranjang dan bayar\n"
            "No = lanjut belanja di toko lain")
        self.app.tampilkan(LayarKeranjang if lihat else LayarBeranda)


# =====================================================================
#  Keranjang gabungan (banyak toko, satu checkout)
# =====================================================================
class LayarKeranjang(Layar):
    def __init__(self, parent, app):
        super().__init__(parent, app, KRIM)
        self.bar = ctk.CTkFrame(self, fg_color="#fffcf8", corner_radius=0, height=84)
        self.bar.pack(side="bottom", fill="x")
        self.bar.pack_propagate(False)
        self.tombol_pesan = ctk.CTkButton(self.bar, text="Lanjut ke pembayaran", height=52,
                                          corner_radius=26, fg_color=UNGU,
                                          hover_color=UNGU_GELAP, text_color="white",
                                          font=font(15, True), command=self.lanjut)
        self.tombol_pesan.pack(fill="x", padx=24, pady=16)

        header_kembali(self, "Keranjang", lambda: app.tampilkan(LayarBeranda))
        self.isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        self.isi.pack(fill="both", expand=True)
        self.area = ctk.CTkFrame(self.isi, fg_color="transparent")
        self.area.pack(fill="x")

        self.bawah = ctk.CTkFrame(self.isi, fg_color="transparent")
        self.bawah.pack(fill="x", padx=14, pady=(8, 20))
        ctk.CTkLabel(self.bawah, text="Catatan untuk penjual", font=font(12, True),
                     text_color=TEKS, anchor="w").pack(fill="x")
        self.catatan = ctk.CTkEntry(self.bawah, placeholder_text="Contoh: tidak pakai bawang",
                                    height=44, corner_radius=14, fg_color=PUTIH,
                                    border_color=GARIS, text_color=TEKS, font=font(12))
        self.catatan.pack(fill="x", pady=(6, 0))
        self.render()

    def render(self):
        for w in self.area.winfo_children():
            w.destroy()
        k = self.app.keranjang
        if k.kosong():
            self.bawah.pack_forget()
            self.tombol_pesan.configure(state="disabled", fg_color="#cfc2d6")
            ctk.CTkLabel(self.area, text="🛍️", font=font(54), text_color=UNGU).pack(pady=(70, 6))
            ctk.CTkLabel(self.area, text="Keranjangmu masih kosong", font=font(16, True),
                         text_color=TEKS).pack()
            ctk.CTkLabel(self.area, text="Yuk, pilih makanan favoritmu dulu.", font=font(12),
                         text_color=ABU).pack(pady=(2, 16))
            ctk.CTkButton(self.area, text="Cari makanan", height=44, corner_radius=22,
                          fg_color=UNGU, hover_color=UNGU_GELAP, font=font(13, True),
                          command=lambda: self.app.tampilkan(LayarBeranda)).pack()
            return

        self.tombol_pesan.configure(state="normal", fg_color=UNGU)
        self.bawah.pack(fill="x", padx=14, pady=(8, 20))

        for toko, baris in k.kelompok():
            kepala = ctk.CTkFrame(self.area, fg_color="transparent")
            kepala.pack(fill="x", padx=14, pady=(12, 2))
            ctk.CTkLabel(kepala, text=f"🏪 {toko.nama}", font=font(15, True),
                         text_color=TEKS).pack(side="left")
            tambah = ctk.CTkLabel(kepala, text="+ tambah menu", font=font(10, True),
                                  text_color=UNGU)
            tambah.pack(side="right")
            tambah.bind("<Button-1>", lambda e, t=toko: self.app.tampilkan(LayarToko, toko=t))
            for item, jumlah in baris:
                kartu = kartu_putih(self.area)
                kartu.pack(fill="x", padx=14, pady=5)
                panel_foto(kartu, item.gambar, item.emoji, 64, 64, radius=14
                           ).pack(side="left", padx=12, pady=12)
                tengah = ctk.CTkFrame(kartu, fg_color="transparent")
                tengah.pack(side="left", fill="x", expand=True, pady=12)
                ctk.CTkLabel(tengah, text=item.nama, font=font(12, True), text_color=TEKS,
                             anchor="w", wraplength=130, justify="left").pack(anchor="w")
                ctk.CTkLabel(tengah, text=rupiah(item.harga * jumlah), font=font(12, True),
                             text_color=UNGU).pack(anchor="w")
                Stepper(kartu, jumlah,
                        lambda n, t=toko, i=item: self.ubah(t, i, n)).pack(side="right", padx=12)

        r = k.ringkasan(storage.pesanan_pertama(self.app.user["id"]))
        ringkas = kartu_putih(self.area)
        ringkas.pack(fill="x", padx=14, pady=(14, 0))
        self.baris_ringkas(ringkas, "Subtotal", rupiah(r["subtotal"]))
        self.baris_ringkas(ringkas, "Biaya layanan", rupiah(r["layanan"]))
        if r["diskon"] > 0:
            self.baris_ringkas(ringkas, "Diskon voucher", "−" + rupiah(r["diskon"]), HIJAU)
        ctk.CTkFrame(ringkas, height=1, fg_color="#f1eae5").pack(fill="x", padx=16, pady=6)
        self.baris_ringkas(ringkas, "Total", rupiah(r["total"]), UNGU, tebal=True)
        a, b = k.estimasi_menit()
        ctk.CTkLabel(ringkas, text=f"Estimasi makanan siap ± {a}–{b} menit", font=font(10),
                     text_color=ABU).pack(pady=(0, 12))

    def baris_ringkas(self, parent, kiri, kanan, warna=TEKS, tebal=False):
        baris = ctk.CTkFrame(parent, fg_color="transparent")
        baris.pack(fill="x", padx=16, pady=(8, 0))
        ctk.CTkLabel(baris, text=kiri, font=font(13 if tebal else 12, tebal),
                     text_color=TEKS if tebal else ABU).pack(side="left")
        ctk.CTkLabel(baris, text=kanan, font=font(14 if tebal else 12, True),
                     text_color=warna).pack(side="right")

    def ubah(self, toko, item, jumlah):
        self.app.keranjang.set_jumlah(toko.toko_id, item.item_id, jumlah)
        self.after(150, self.render)       # sedikit ditunda supaya tombol yang ditekan selesai dulu

    def lanjut(self):
        if self.app.keranjang.kosong():
            return
        self.app.tampilkan(LayarPembayaran, catatan=self.catatan.get().strip())


# =====================================================================
#  Pembayaran QRIS -> nomor antrian
# =====================================================================
class LayarPembayaran(Layar):
    DURASI = 300          # QR berlaku 5 menit

    def __init__(self, parent, app, catatan=""):
        self._job = None
        super().__init__(parent, app, KRIM)
        self.catatan = catatan
        self.sisa = self.DURASI
        k = app.keranjang
        user = app.user
        self.ringkasan = k.ringkasan(storage.pesanan_pertama(user["id"]))

        bar = ctk.CTkFrame(self, fg_color="#fffcf8", corner_radius=0, height=84)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        self.tombol_bayar = ctk.CTkButton(bar, text="Saya sudah bayar", height=52,
                                          corner_radius=26, fg_color=UNGU,
                                          hover_color=UNGU_GELAP, text_color="white",
                                          font=font(15, True), command=self.bayar)
        self.tombol_bayar.pack(fill="x", padx=24, pady=16)

        header_kembali(self, "Pembayaran", lambda: app.tampilkan(LayarKeranjang))
        isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        isi.pack(fill="both", expand=True)

        # --- ringkasan tagihan ---
        r = self.ringkasan
        tagihan = kartu_putih(isi)
        tagihan.pack(fill="x", padx=14, pady=(8, 0))
        ctk.CTkLabel(tagihan, text="Total tagihan", font=font(11), text_color=ABU,
                     anchor="w").pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(tagihan, text=rupiah(r["total"]), font=font(28, True), text_color=UNGU,
                     anchor="w").pack(fill="x", padx=16)
        for bagian in r["toko"]:
            baris = ctk.CTkFrame(tagihan, fg_color="transparent")
            baris.pack(fill="x", padx=16, pady=(4, 0))
            ctk.CTkLabel(baris, text=bagian["nama"], font=font(11), text_color=ABU).pack(side="left")
            ctk.CTkLabel(baris, text=rupiah(bagian["subtotal"]), font=font(11, True),
                         text_color=TEKS).pack(side="right")
        ctk.CTkLabel(tagihan, text=f"+ biaya layanan, biaya layanan"
                                   + (f", diskon −{rupiah(r['diskon'])}" if r["diskon"] else ""),
                     font=font(10), text_color=ABU, anchor="w").pack(fill="x", padx=16, pady=(4, 14))

        # --- metode pembayaran ---
        ctk.CTkLabel(isi, text="Metode pembayaran", font=font(15, True), text_color=TEKS,
                     anchor="w").pack(fill="x", padx=14, pady=(16, 6))
        metode = ctk.CTkFrame(isi, fg_color=UNGU_MUDA, corner_radius=18,
                              border_width=2, border_color=UNGU)
        metode.pack(fill="x", padx=14)
        ctk.CTkLabel(metode, text="QRIS", font=font(16, True), text_color=UNGU
                     ).pack(side="left", padx=(16, 10), pady=14)
        ctk.CTkLabel(metode, text="Scan dengan e-wallet atau mobile banking",
                     font=font(10), text_color=TEKS).pack(side="left")
        ctk.CTkLabel(metode, text="●", font=font(16), text_color=UNGU).pack(side="right", padx=16)

        # --- kode QR ---
        qr_kartu = kartu_putih(isi)
        qr_kartu.pack(fill="x", padx=14, pady=(14, 20))
        ctk.CTkLabel(qr_kartu, text="Scan kode QRIS", font=font(13, True), text_color=TEKS
                     ).pack(pady=(16, 8))
        data_qr = f"TASTEBITE|U{user['id']}|{r['total']}|{datetime.now():%Y%m%d%H%M%S}"
        ctk.CTkLabel(qr_kartu, text="", image=buat_qr(data_qr, 220)).pack()
        self.label_timer = ctk.CTkLabel(qr_kartu, text="", font=font(11, True), text_color=UNGU)
        self.label_timer.pack(pady=(10, 0))
        ctk.CTkLabel(qr_kartu, text="Mode simulasi: tekan \"Saya sudah bayar\" setelah memindai.\n"
                                    "Tidak ada uang sungguhan yang diproses.",
                     font=font(9), text_color=ABU, justify="center").pack(pady=(4, 16))
        self.tik()

    def tik(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        if self.sisa > 0:
            menit, detik = divmod(self.sisa, 60)
            self.label_timer.configure(text=f"Selesaikan pembayaran dalam {menit:02d}:{detik:02d}")
            self.sisa -= 1
            self._job = self.after(1000, self.tik)
        else:
            self.label_timer.configure(text="Kode QRIS kedaluwarsa. Kembali ke keranjang lalu ulangi.",
                                       text_color=MERAH)
            self.tombol_bayar.configure(state="disabled", fg_color="#cfc2d6")

    def destroy(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        super().destroy()

    def bayar(self):
        k = self.app.keranjang
        if k.kosong():
            return
        kelompok = k.kelompok()
        a, b = k.estimasi_menit()
        info = storage.buat_pesanan(self.app.user["id"], self.ringkasan, kelompok,
                                    "QRIS", self.catatan, a, b)
        try:
            struk = storage.simpan_struk(self.app.user, info, self.ringkasan, kelompok)
        except OSError:
            struk = ""
        k.kosongkan()
        self.app.tampilkan(LayarSukses, info=info, ringkasan=self.ringkasan,
                           kelompok=kelompok, struk=struk)


class LayarSukses(Layar):
    def __init__(self, parent, app, info, ringkasan, kelompok, struk=""):
        super().__init__(parent, app, KRIM)
        bar = ctk.CTkFrame(self, fg_color="#fffcf8", corner_radius=0, height=130)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        ctk.CTkButton(bar, text="Lihat pesanan saya", height=48, corner_radius=24,
                      fg_color=UNGU, hover_color=UNGU_GELAP, text_color="white",
                      font=font(14, True), command=lambda: app.tampilkan(LayarPesanan)
                      ).pack(fill="x", padx=24, pady=(16, 6))
        ctk.CTkButton(bar, text="Kembali ke beranda", height=40, corner_radius=20,
                      fg_color="transparent", text_color=UNGU, hover_color=UNGU_MUDA,
                      border_width=1, border_color=UNGU, font=font(12, True),
                      command=lambda: app.tampilkan(LayarBeranda)).pack(fill="x", padx=24)

        isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        isi.pack(fill="both", expand=True)
        ctk.CTkLabel(isi, text="✓", width=64, height=64, corner_radius=32, fg_color=HIJAU,
                     text_color="white", font=font(30, True)).pack(pady=(24, 8))
        ctk.CTkLabel(isi, text="Pembayaran berhasil!", font=font(20, True),
                     text_color=TEKS).pack()
        ctk.CTkLabel(isi, text=f"Dibayar dengan {info['metode']}  ·  {info['waktu']}",
                     font=font(11), text_color=ABU).pack(pady=(2, 14))

        # --- nomor antrian ---
        antrian = ctk.CTkFrame(isi, fg_color=UNGU_GELAP, corner_radius=24)
        antrian.pack(fill="x", padx=14)
        ctk.CTkLabel(antrian, text="NOMOR ANTRIAN", font=font(10, True),
                     text_color="#f4d3ff").pack(pady=(16, 0))
        ctk.CTkLabel(antrian, text=info["kode"], font=font(54, True),
                     text_color="white").pack()
        if info["di_depan"] > 0:
            teks = f"Ada {info['di_depan']} pesanan di depanmu"
        else:
            teks = "Pesananmu langsung diproses"
        ctk.CTkLabel(antrian, text=teks, font=font(11), text_color="#efdefa").pack(pady=(0, 16))

        # --- estimasi ---
        est = kartu_putih(isi)
        est.pack(fill="x", padx=14, pady=(12, 0))
        ctk.CTkLabel(est, text="Estimasi makanan siap", font=font(11), text_color=ABU
                     ).pack(pady=(14, 0))
        ctk.CTkLabel(est, text=f"{info['menit_a']}–{info['menit_b']} menit", font=font(22, True),
                     text_color=UNGU).pack()
        ctk.CTkLabel(est, text=f"sekitar pukul {info['siap_dari']} – {info['siap_sampai']}",
                     font=font(11), text_color=TEKS).pack(pady=(0, 14))

        # --- rincian ---
        rin = kartu_putih(isi)
        rin.pack(fill="x", padx=14, pady=(12, 0))
        for toko, baris in kelompok:
            ctk.CTkLabel(rin, text=f"🏪 {toko.nama}", font=font(13, True), text_color=TEKS,
                         anchor="w").pack(fill="x", padx=16, pady=(12, 0))
            for item, jumlah in baris:
                b = ctk.CTkFrame(rin, fg_color="transparent")
                b.pack(fill="x", padx=16, pady=(3, 0))
                ctk.CTkLabel(b, text=f"{jumlah}× {item.nama}", font=font(11),
                             text_color=TEKS).pack(side="left")
                ctk.CTkLabel(b, text=rupiah(item.harga * jumlah), font=font(11),
                             text_color=ABU).pack(side="right")
        ctk.CTkFrame(rin, height=1, fg_color="#f1eae5").pack(fill="x", padx=16, pady=(10, 4))
        t = ctk.CTkFrame(rin, fg_color="transparent")
        t.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(t, text="Total dibayar", font=font(12, True), text_color=TEKS).pack(side="left")
        ctk.CTkLabel(t, text=rupiah(ringkasan["total"]), font=font(14, True),
                     text_color=UNGU).pack(side="right")
        if struk:
            ctk.CTkLabel(isi, text=f"Struk tersimpan di:\n{struk}", font=font(9),
                         text_color=ABU, wraplength=340, justify="center"
                         ).pack(pady=(10, 20))


# =====================================================================
#  Pesanan & profil
# =====================================================================
class LayarPesanan(LayarTab):
    TAB = "pesanan"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(10, 0))
        ctk.CTkLabel(atas, text="Pesanan", font=font(30, True), text_color=UNGU).pack(side="left")
        ctk.CTkButton(atas, text="↻ Segarkan", width=90, height=34, corner_radius=17,
                      fg_color=UNGU_MUDA, hover_color="#e6d3ee", text_color=UNGU,
                      font=font(11, True), command=lambda: app.tampilkan(LayarPesanan)
                      ).pack(side="right")
        ctk.CTkLabel(self.isi, text="Riwayat dan status pesananmu", font=font(12),
                     text_color=ABU, anchor="w").pack(fill="x", padx=14)

        semua = storage.ambil_pesanan(app.user["id"])
        if len(semua) == 0:
            ctk.CTkLabel(self.isi, text="Belum ada pesanan.\nYuk, pesan makanan pertamamu!",
                         font=font(13), text_color=ABU).pack(pady=80)
            return
        for p in semua:
            kartu = kartu_putih(self.isi)
            kartu.pack(fill="x", padx=14, pady=7)
            atas = ctk.CTkFrame(kartu, fg_color="transparent")
            atas.pack(fill="x", padx=16, pady=(14, 0))
            ctk.CTkLabel(atas, text=f"Antrian {p['kode']}", font=font(16, True),
                         text_color=UNGU).pack(side="left")
            ctk.CTkLabel(atas, text=f"{p['tanggal']}  {p['waktu']}", font=font(10),
                         text_color=ABU).pack(side="right")
            ctk.CTkLabel(kartu, text=f"Estimasi siap pukul {p['siap_dari']} – {p['siap_sampai']}",
                         font=font(10), text_color=ABU, anchor="w").pack(fill="x", padx=16)
            for bagian in p["bagian"]:
                kepala = ctk.CTkFrame(kartu, fg_color="transparent")
                kepala.pack(fill="x", padx=16, pady=(10, 0))
                ctk.CTkLabel(kepala, text=bagian["nama_toko"], font=font(13, True),
                             text_color=TEKS).pack(side="left")
                lencana_status(kepala, bagian["status"]).pack(side="right")
                for item in bagian["item"]:
                    ctk.CTkLabel(kartu, text=f"{item['jumlah']}× {item['nama_item']}",
                                 font=font(11), text_color=TEKS, anchor="w"
                                 ).pack(fill="x", padx=16, pady=(2, 0))
            if p["catatan"]:
                ctk.CTkLabel(kartu, text=f"Catatan: {p['catatan']}", font=font(10),
                             text_color=ABU, anchor="w").pack(fill="x", padx=16, pady=(6, 0))
            ctk.CTkLabel(kartu, text=f"Total {rupiah(p['total'])}  ·  {p['metode']}",
                         font=font(13, True), text_color=UNGU,
                         anchor="e").pack(fill="x", padx=16, pady=(8, 14))


class LayarProfil(LayarTab):
    TAB = "profil"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        u = app.user
        ctk.CTkLabel(self.isi, text=u["nama"][0].upper(), width=84, height=84,
                     corner_radius=42, fg_color=UNGU, text_color="white",
                     font=font(34, True)).pack(pady=(40, 10))
        ctk.CTkLabel(self.isi, text=u["nama"], font=font(20, True), text_color=TEKS).pack()
        ctk.CTkLabel(self.isi, text=u["status"], font=font(12), text_color=UNGU).pack(pady=(0, 18))

        kartu = kartu_putih(self.isi)
        kartu.pack(fill="x", padx=14)
        data = [("Email", u["email"]), ("Nomor telepon", u["telepon"])]
        if u["status"] == "Mahasiswa":
            data.append(("NIM", u["nim"]))
        for label, nilai in data:
            baris = ctk.CTkFrame(kartu, fg_color="transparent")
            baris.pack(fill="x", padx=16, pady=10)
            ctk.CTkLabel(baris, text=label, font=font(12), text_color=ABU).pack(side="left")
            ctk.CTkLabel(baris, text=nilai, font=font(12, True),
                         text_color=TEKS).pack(side="right")

        ctk.CTkButton(self.isi, text="Keluar", height=48, corner_radius=24,
                      fg_color="transparent", border_width=2, border_color=MERAH,
                      text_color=MERAH, hover_color="#fbe9e7", font=font(14, True),
                      command=self.keluar).pack(fill="x", padx=14, pady=(24, 0))

    def keluar(self):
        if messagebox.askyesno("Keluar", "Yakin mau keluar dari akunmu?"):
            self.app.user = None
            self.app.keranjang.kosongkan()
            self.app.tampilkan(LayarSelamatDatang)


# =====================================================================
#  Admin kios: dashboard penjualan hari ini
# =====================================================================
class LayarAdmin(Layar):
    def __init__(self, parent, app):
        super().__init__(parent, app, KRIM)
        self.toko_id = app.user["toko_id"]
        self.nama_toko = self.toko_id
        for t in STORES:
            if t.toko_id == self.toko_id:
                self.nama_toko = t.nama

        bar = ctk.CTkFrame(self, fg_color=UNGU_GELAP, corner_radius=0, height=84)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        kiri = ctk.CTkFrame(bar, fg_color="transparent")
        kiri.pack(side="left", padx=20)
        ctk.CTkLabel(kiri, text="DASHBOARD ADMIN", font=font(9, True),
                     text_color="#f4d3ff").pack(anchor="w", pady=(18, 0))
        ctk.CTkLabel(kiri, text=self.nama_toko, font=font(20, True),
                     text_color="white").pack(anchor="w")
        ctk.CTkButton(bar, text="Keluar", width=76, height=36, corner_radius=18,
                      fg_color=ORANYE, hover_color="#e0951a", text_color=ORANYE_TEKS,
                      font=font(12, True), command=self.keluar).pack(side="right", padx=20)

        self.isi = AreaGulir(self, fg_color=KRIM, corner_radius=0)
        self.isi.pack(fill="both", expand=True)
        self.area = ctk.CTkFrame(self.isi, fg_color="transparent")
        self.area.pack(fill="x")
        self.render()

    def render(self):
        for w in self.area.winfo_children():
            w.destroy()
        lap = storage.laporan_hari_ini(self.toko_id)

        ctk.CTkLabel(self.area, text="Penjualan hari ini", font=font(20, True),
                     text_color=TEKS, anchor="w").pack(fill="x", padx=14, pady=(14, 0))
        ctk.CTkLabel(self.area, text=tanggal_indonesia(datetime.now()), font=font(11),
                     text_color=ABU, anchor="w").pack(fill="x", padx=14)

        baris = ctk.CTkFrame(self.area, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(12, 0))
        baris.grid_columnconfigure((0, 1, 2), weight=1, uniform="stat")
        data = [("Pesanan", str(lap["jumlah_pesanan"])),
                ("Menu terjual", str(lap["menu_terjual"])),
                ("Penjualan", rupiah(lap["penjualan"]))]
        for i, (label, nilai) in enumerate(data):
            kartu = kartu_putih(baris)
            kartu.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0 if i == 2 else 0))
            ctk.CTkLabel(kartu, text=nilai, font=font(18 if i < 2 else 14, True),
                         text_color=UNGU).pack(pady=(14, 0), padx=6)
            ctk.CTkLabel(kartu, text=label, font=font(10), text_color=ABU).pack(pady=(0, 14))

        # --- menu terlaris ---
        terlaris = kartu_putih(self.area)
        terlaris.pack(fill="x", padx=14, pady=(12, 0))
        ctk.CTkLabel(terlaris, text="Menu terlaris hari ini", font=font(13, True),
                     text_color=TEKS, anchor="w").pack(fill="x", padx=16, pady=(12, 4))
        if len(lap["terlaris"]) == 0:
            ctk.CTkLabel(terlaris, text="Belum ada penjualan.", font=font(11),
                         text_color=ABU, anchor="w").pack(fill="x", padx=16, pady=(0, 12))
        for no, t in enumerate(lap["terlaris"], start=1):
            b = ctk.CTkFrame(terlaris, fg_color="transparent")
            b.pack(fill="x", padx=16, pady=(0, 4 if no < len(lap["terlaris"]) else 12))
            ctk.CTkLabel(b, text=f"{no}. {t['nama']}", font=font(12), text_color=TEKS).pack(side="left")
            ctk.CTkLabel(b, text=f"{t['jumlah']} porsi", font=font(12, True),
                         text_color=UNGU).pack(side="right")

        # --- tombol ---
        alat = ctk.CTkFrame(self.area, fg_color="transparent")
        alat.pack(fill="x", padx=14, pady=(12, 0))
        ctk.CTkButton(alat, text="↻ Segarkan", height=38, corner_radius=19, width=110,
                      fg_color=UNGU_MUDA, hover_color="#e6d3ee", text_color=UNGU,
                      font=font(11, True), command=self.render).pack(side="left")
        ctk.CTkButton(alat, text="Ekspor laporan (.csv)", height=38, corner_radius=19,
                      fg_color=UNGU, hover_color=UNGU_GELAP, text_color="white",
                      font=font(11, True), command=self.ekspor).pack(side="right")

        # --- daftar pesanan ---
        ctk.CTkLabel(self.area, text="Pesanan masuk", font=font(16, True), text_color=TEKS,
                     anchor="w").pack(fill="x", padx=14, pady=(18, 4))
        if len(lap["pesanan"]) == 0:
            ctk.CTkLabel(self.area, text="Belum ada pesanan hari ini.", font=font(12),
                         text_color=ABU).pack(pady=30)
        alur = storage.STATUS_ALUR
        for p in lap["pesanan"]:
            kartu = kartu_putih(self.area)
            kartu.pack(fill="x", padx=14, pady=6)
            atas = ctk.CTkFrame(kartu, fg_color="transparent")
            atas.pack(fill="x", padx=16, pady=(12, 0))
            ctk.CTkLabel(atas, text=p["kode"], font=font(18, True), text_color=UNGU).pack(side="left")
            lencana_status(atas, p["status"]).pack(side="right")
            ctk.CTkLabel(kartu, text=f"{p['pembeli']}  ·  pukul {p['waktu']}", font=font(10),
                         text_color=ABU, anchor="w").pack(fill="x", padx=16)
            for item in p["item"]:
                ctk.CTkLabel(kartu, text=f"{item['jumlah']}× {item['nama_item']}", font=font(12),
                             text_color=TEKS, anchor="w").pack(fill="x", padx=16, pady=(3, 0))
            if p["catatan"]:
                ctk.CTkLabel(kartu, text=f"Catatan: {p['catatan']}", font=font(10),
                             text_color=ABU, anchor="w").pack(fill="x", padx=16, pady=(4, 0))
            bawah = ctk.CTkFrame(kartu, fg_color="transparent")
            bawah.pack(fill="x", padx=16, pady=(8, 12))
            ctk.CTkLabel(bawah, text=rupiah(p["subtotal"]), font=font(13, True),
                         text_color=TEKS).pack(side="left")
            idx = alur.index(p["status"]) if p["status"] in alur else len(alur) - 1
            if idx < len(alur) - 1:
                baru = alur[idx + 1]
                ctk.CTkButton(bawah, text=f"Tandai {baru.lower()}", height=32, corner_radius=16,
                              fg_color=UNGU, hover_color=UNGU_GELAP, text_color="white",
                              font=font(11, True),
                              command=lambda pid=p["id"], st=baru: self.ganti(pid, st)
                              ).pack(side="right")

        self.bagian_menu()

    # ---------- kelola menu ----------
    def toko_saya(self):
        for t in STORES:
            if t.toko_id == self.toko_id:
                return t
        return None

    def bagian_menu(self):
        toko = self.toko_saya()
        if toko is None:
            return
        ctk.CTkLabel(self.area, text="Daftar menu", font=font(16, True), text_color=TEKS,
                     anchor="w").pack(fill="x", padx=14, pady=(18, 4))
        for m in toko.menu:
            kartu = kartu_putih(self.area)
            kartu.pack(fill="x", padx=14, pady=4)
            if "~" in m.item_id:
                ctk.CTkButton(kartu, text="Hapus", width=60, height=28, corner_radius=14,
                              fg_color=UNGU_MUDA, hover_color="#e6d3ee", text_color=UNGU,
                              font=font(10, True),
                              command=lambda i=m.item_id, n=m.nama: self.buang_menu(i, n)
                              ).pack(side="right", padx=12, pady=10)
            ctk.CTkLabel(kartu, text=f"{m.nama}\n{rupiah(m.harga)}  ·  {m.kategori}",
                         font=font(11), text_color=TEKS, justify="left", anchor="w",
                         wraplength=250).pack(side="left", padx=16, pady=8)

        form = kartu_putih(self.area)
        form.pack(fill="x", padx=14, pady=(10, 20))
        ctk.CTkLabel(form, text="Tambah menu", font=font(13, True), text_color=TEKS,
                     anchor="w").pack(fill="x", padx=16, pady=(12, 0))
        isian = []
        for petunjuk in ("Nama menu", "Harga, contoh: 15000",
                         "Kategori (boleh kosong)", "Deskripsi (boleh kosong)"):
            ctk.CTkLabel(form, text=petunjuk, font=font(10), text_color=ABU,
                         anchor="w").pack(fill="x", padx=16, pady=(6, 0))
            e = ctk.CTkEntry(form, height=36, corner_radius=14, fg_color=INPUT_BG,
                             border_color=UNGU_LOGIN, border_width=1,
                             text_color=UNGU_LOGIN, font=font(12))
            e.pack(fill="x", padx=16)
            isian.append(e)
        ctk.CTkButton(form, text="Simpan menu", height=40, corner_radius=20,
                      fg_color=UNGU, hover_color=UNGU_GELAP, text_color="white",
                      font=font(12, True),
                      command=lambda: self.simpan_menu(*isian)
                      ).pack(fill="x", padx=16, pady=14)

    def simpan_menu(self, e_nama, e_harga, e_kategori, e_deskripsi):
        toko = self.toko_saya()
        nama = e_nama.get().strip()
        harga = e_harga.get().strip().replace(".", "")
        kategori = e_kategori.get().strip().title()
        if kategori == "":
            kategori = toko.kategori_menu[0] if toko.kategori_menu else "Populer"
        if nama == "":
            messagebox.showwarning("Menu", "Nama menu wajib diisi.")
        elif not harga.isdecimal() or int(harga) < 1000:
            messagebox.showwarning("Harga", "Harga minimal 1000 (angka saja).")
        else:
            storage.tambah_menu(toko, nama, int(harga), kategori, e_deskripsi.get().strip())
            messagebox.showinfo("Tersimpan", f"{nama} sudah ditambahkan.")
            self.after(150, self.render)

    def buang_menu(self, item_id, nama):
        if messagebox.askyesno("Hapus menu", f"Hapus {nama}?"):
            storage.hapus_menu(self.toko_saya(), item_id)
            self.after(150, self.render)

    def ganti(self, pesanan_id, status):

        storage.ubah_status(pesanan_id, self.toko_id, status)
        self.after(150, self.render)

    def ekspor(self):
        try:
            path = storage.ekspor_laporan_csv(self.toko_id, self.nama_toko)
            messagebox.showinfo("Laporan tersimpan", f"Laporan hari ini disimpan di:\n{path}")
        except OSError as e:
            messagebox.showerror("Gagal menyimpan", str(e))

    def keluar(self):
        if messagebox.askyesno("Keluar", "Yakin mau keluar dari akun admin?"):
            self.app.user = None
            self.app.tampilkan(LayarSelamatDatang)