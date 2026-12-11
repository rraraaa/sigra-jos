"""main.py - titik masuk aplikasi TasteBite.

Jalankan dengan:  py main.py   (Windows)   atau   python main.py
"""
import customtkinter as ctk

import storage
import notifikasi
from data import STORES, ADMIN_AWAL
from theme import LEBAR, TINGGI, KRIM
from models import Keranjang
from screens import LayarAwal, LayarPesanan


class Aplikasi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TasteBite")
        # Tinggi jendela menyesuaikan layar supaya tombol bawah tidak tertutup taskbar
        try:
            skala = self._get_window_scaling()
        except Exception:
            skala = 1.0
        try:
            import ctypes
            from ctypes import wintypes
            area = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(area), 0)  # area kerja tanpa taskbar
            tinggi_fisik = area.bottom - area.top
        except Exception:
            tinggi_fisik = self.winfo_screenheight() - 80
        tinggi = int(min(TINGGI, tinggi_fisik / skala - 50))
        tinggi = max(tinggi, 560)
        self.geometry(f"{LEBAR}x{tinggi}+40+10")
        self.resizable(False, False)
        self.configure(fg_color=KRIM)

        storage.siapkan(STORES, ADMIN_AWAL)   # siapkan database SQLite
        STORES.extend(storage.muat_warung_tambahan())   # warung yang didaftarkan lewat aplikasi
        storage.muat_menu_tambahan(STORES)

        # hapus (sembunyikan) toko yang namanya ditulis di toko_dihapus.txt
        from pathlib import Path
        berkas = Path(__file__).parent / "toko_dihapus.txt"
        if berkas.exists():
            dihapus = {baris.strip().lower()
                       for baris in berkas.read_text(encoding="utf-8-sig").splitlines()
                       if baris.strip()}
            STORES[:] = [t for t in STORES if t.nama.strip().lower() not in dihapus]
        print("Toko yang tampil:", [t.nama for t in STORES])

        self.user = None              # data user yang sedang login
        self.keranjang = Keranjang()  # keranjang belanja (bisa banyak toko)
        self.layar = None             # layar yang sedang tampil
        self.sudah_toast = set()      # notifikasi yang sudah dimunculkan di sesi ini
        self.tampilkan(LayarAwal)
        self.after(5000, self.cek_notifikasi)

    def tampilkan(self, kelas_layar, **opsi):
        """Ganti layar. Contoh: self.app.tampilkan(LayarToko, toko=toko)"""
        lama = self.layar
        if lama is not None:
            lama.pack_forget()
            self.after(300, lama.destroy)     # dihancurkan sesaat kemudian supaya aman
        self.layar = kelas_layar(self, self, **opsi)
        self.layar.pack(fill="both", expand=True)
        notifikasi.angkat_toast(self)
        self.after(400, self.periksa_notifikasi)   # lonceng langsung terisi di layar baru

    def periksa_notifikasi(self):
        try:
            notifikasi.periksa(self, lambda: self.tampilkan(LayarPesanan))
        except Exception as e:
            print("notifikasi:", e)

    def cek_notifikasi(self):
        """Dijalankan berulang tiap 5 detik: cek apakah ada pesanan yang sudah siap."""
        self.periksa_notifikasi()
        self.after(5000, self.cek_notifikasi)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    Aplikasi().mainloop()