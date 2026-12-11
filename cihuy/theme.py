"""theme.py - warna dan ukuran TasteBite (diambil dari desain Figma)."""
import customtkinter as ctk

# ---------- Warna ----------
UNGU_GELAP = "#3a1451"    # latar splash / login / banner promo
UNGU_LOGIN = "#512969"    # tombol Masuk & teks form
UNGU = "#652387"          # warna utama: logo, harga, chip aktif
UNGU_MUDA = "#f2e7f7"     # tombol kecil, panel foto
KRIM = "#fffaf2"          # latar beranda
KRIM_SHEET = "#f4f2ee"    # latar bottom sheet login / daftar
INPUT_BG = "#e2d4e6"      # latar kolom input
INPUT_TEKS_HINT = "#9a7fa8"
PUTIH = "#ffffff"
TEKS = "#281b2e"
ABU = "#8b7c8d"
ABU_MUDA = "#9b8c9a"
GARIS = "#f1e8e0"
ORANYE = "#f6a528"
ORANYE_TEKS = "#39200e"
BINTANG = "#e9a026"
HIJAU = "#4c9a52"
MERAH = "#c0392b"

# ---------- Ukuran jendela (meniru layar HP di Figma) ----------
LEBAR = 412
TINGGI = 860


def font(ukuran=12, tebal=False, miring=False):
    """Pembuat font singkat: font(14, tebal=True)."""
    return ctk.CTkFont(
        size=ukuran,
        weight="bold" if tebal else "normal",
        slant="italic" if miring else "roman",
    )
