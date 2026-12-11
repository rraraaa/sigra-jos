"""notifikasi.py - notifikasi untuk pembeli saat pesanannya siap diambil / selesai.

Cara kerja (singkat):
1. Admin kios mengubah status pesanan di dashboard (Diproses -> Siap diambil -> Selesai).
2. Tiap 5 detik main.py memanggil periksa(). Fungsi ini membaca database.
3. Kalau ada status "Siap diambil" / "Selesai" yang BELUM diberitahukan ke pembeli:
   - muncul kotak pemberitahuan di atas layar (hilang sendiri setelah 7 detik),
   - lonceng di beranda mendapat angka jumlah notifikasi baru.
4. Lonceng ditekan -> daftar notifikasi terbuka dan semuanya ditandai sudah dibaca.

File ini berdiri sendiri: tidak mengubah tabel lama, hanya membuat satu tabel kecil
bernama notif_dilihat untuk mencatat notifikasi mana yang sudah dibaca.
"""
import customtkinter as ctk

import storage
from theme import *

STATUS_NOTIF = ("Siap diambil", "Selesai")
LAMA_TOAST = 7000          # milidetik kotak pemberitahuan tampil


# ---------------------------------------------------------------------
#  Database
# ---------------------------------------------------------------------
def _pastikan_tabel(k):
    k.execute("""CREATE TABLE IF NOT EXISTS notif_dilihat (
                     user_id    INTEGER NOT NULL,
                     pesanan_id INTEGER NOT NULL,
                     toko_id    TEXT NOT NULL,
                     status     TEXT NOT NULL,
                     PRIMARY KEY (user_id, pesanan_id, toko_id, status))""")


def _teks(status, toko, kode):
    if status == "Siap diambil":
        return f"Pesanan {kode} dari {toko} sudah siap diambil!"
    return f"Pesanan {kode} dari {toko} sudah selesai. Selamat menikmati!"


def daftar(user_id, hanya_baru=False, batas=30):
    """Notifikasi pembeli, terbaru di atas.
    Tiap item: {pesanan_id, toko_id, status, kode, toko, waktu, baru, teks}."""
    with storage._db() as k:
        _pastikan_tabel(k)
        baris = k.execute(
            "SELECT p.id AS pesanan_id, p.nomor_antrian, p.tanggal, p.waktu, "
            "       pt.toko_id, pt.status, t.nama AS nama_toko, "
            "       (SELECT COUNT(*) FROM notif_dilihat n WHERE n.user_id = p.user_id "
            "          AND n.pesanan_id = p.id AND n.toko_id = pt.toko_id "
            "          AND n.status = pt.status) AS dilihat "
            "FROM pesanan p "
            "JOIN pesanan_toko pt ON pt.pesanan_id = p.id "
            "JOIN toko t ON t.id = pt.toko_id "
            "WHERE p.user_id = ? AND pt.status IN ('Siap diambil', 'Selesai') "
            "ORDER BY p.id DESC LIMIT ?", (user_id, batas)).fetchall()
    hasil = []
    for r in baris:
        kode = storage.kode_antrian(r["nomor_antrian"])
        item = {"pesanan_id": r["pesanan_id"], "toko_id": r["toko_id"], "status": r["status"],
                "kode": kode, "toko": r["nama_toko"], "waktu": f"{r['tanggal']} {r['waktu']}",
                "baru": r["dilihat"] == 0, "teks": _teks(r["status"], r["nama_toko"], kode)}
        if hanya_baru and not item["baru"]:
            continue
        hasil.append(item)
    return hasil


def tandai_dibaca(user_id, items):
    with storage._db() as k:
        _pastikan_tabel(k)
        for n in items:
            k.execute("INSERT OR IGNORE INTO notif_dilihat(user_id, pesanan_id, toko_id, status) "
                      "VALUES (?, ?, ?, ?)", (user_id, n["pesanan_id"], n["toko_id"], n["status"]))


# ---------------------------------------------------------------------
#  Tampilan
# ---------------------------------------------------------------------
def segarkan_lonceng(app, jumlah):
    """Ubah angka di tombol lonceng layar yang sedang tampil (kalau layarnya punya lonceng)."""
    tombol = getattr(app.layar, "tombol_lonceng", None)
    if tombol is None:
        return
    try:
        if jumlah > 0:
            tombol.configure(text=f"🔔 {jumlah}", width=64, text_color=MERAH)
        else:
            tombol.configure(text="🔔", width=42, text_color=TEKS)
    except Exception:
        pass


def tampilkan_toast(app, judul, teks, saat_klik=None):
    """Kotak pemberitahuan kecil di atas layar. Ditekan -> saat_klik(); hilang sendiri."""
    tutup_toast(app)
    kotak = ctk.CTkFrame(app, fg_color=UNGU_GELAP, corner_radius=18,
                         border_width=1, border_color=UNGU)
    ctk.CTkLabel(kotak, text="🔔", font=font(22), width=40).pack(side="left", padx=(12, 0), pady=12)
    isi = ctk.CTkFrame(kotak, fg_color="transparent")
    isi.pack(side="left", fill="x", expand=True, padx=(4, 14), pady=10)
    ctk.CTkLabel(isi, text=judul, font=font(12, True), text_color=ORANYE,
                 anchor="w").pack(fill="x")
    ctk.CTkLabel(isi, text=teks, font=font(11), text_color="white", anchor="w",
                 justify="left", wraplength=270).pack(fill="x")

    def diklik(_event=None):
        tutup_toast(app)
        if saat_klik:
            saat_klik()

    for w in (kotak, isi) + tuple(isi.winfo_children()):
        w.bind("<Button-1>", diklik)
    kotak.place(relx=0.5, y=14, anchor="n", relwidth=0.92)
    kotak.lift()
    app._toast = kotak
    app._toast_job = app.after(LAMA_TOAST, lambda: tutup_toast(app))


def tutup_toast(app):
    job = getattr(app, "_toast_job", None)
    if job is not None:
        try:
            app.after_cancel(job)
        except Exception:
            pass
        app._toast_job = None
    kotak = getattr(app, "_toast", None)
    if kotak is not None:
        try:
            kotak.destroy()
        except Exception:
            pass
        app._toast = None


def angkat_toast(app):
    """Pastikan kotak pemberitahuan tetap di atas setelah layar diganti."""
    kotak = getattr(app, "_toast", None)
    if kotak is not None:
        try:
            kotak.lift()
        except Exception:
            pass


def buka_daftar(layar, app, buka_pesanan=None):
    """Jendela daftar notifikasi (dipanggil saat lonceng ditekan)."""
    user = app.user
    items = daftar(user["id"], batas=20)
    tandai_dibaca(user["id"], items)
    segarkan_lonceng(app, 0)

    lapis = ctk.CTkFrame(layar, fg_color="#e6dce8", corner_radius=0)
    lapis.place(x=0, y=0, relwidth=1.0, relheight=1.0)
    kartu = ctk.CTkFrame(lapis, fg_color=KRIM, corner_radius=22, border_width=1, border_color=GARIS)
    kartu.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.92)
    dalam = ctk.CTkFrame(kartu, fg_color="transparent")
    dalam.pack(fill="x", padx=18, pady=16)

    ctk.CTkLabel(dalam, text="NOTIFIKASI", font=font(9, True), text_color=ORANYE,
                 anchor="w").pack(fill="x")
    ctk.CTkLabel(dalam, text="Status pesananmu", font=font(19, True), text_color=TEKS,
                 anchor="w").pack(fill="x", pady=(0, 8))

    if not items:
        ctk.CTkLabel(dalam, text="Belum ada notifikasi.\nKamu akan diberi tahu saat pesananmu\n"
                                 "siap diambil.", font=font(12), text_color=ABU,
                     justify="center").pack(pady=24)
    for n in items[:6]:
        baris = ctk.CTkFrame(dalam, fg_color=UNGU_MUDA if n["baru"] else PUTIH, corner_radius=14,
                             border_width=1, border_color=GARIS)
        baris.pack(fill="x", pady=4)
        ikon = "🍽️" if n["status"] == "Siap diambil" else "✅"
        ctk.CTkLabel(baris, text=ikon, font=font(20), width=40).pack(side="left", padx=(8, 0), pady=10)
        teks = ctk.CTkFrame(baris, fg_color="transparent")
        teks.pack(side="left", fill="x", expand=True, padx=(2, 10), pady=8)
        ctk.CTkLabel(teks, text=n["teks"], font=font(11, n["baru"]), text_color=TEKS,
                     anchor="w", justify="left", wraplength=250).pack(fill="x")
        ctk.CTkLabel(teks, text=n["waktu"], font=font(9), text_color=ABU,
                     anchor="w").pack(fill="x")
    if len(items) > 6:
        ctk.CTkLabel(dalam, text=f"+ {len(items) - 6} notifikasi lain di tab Pesanan",
                     font=font(10), text_color=ABU).pack(pady=(4, 0))

    def tutup():
        layar.after(150, lapis.destroy)

    def ke_pesanan():
        lapis.destroy()
        if buka_pesanan:
            buka_pesanan()

    if buka_pesanan:
        ctk.CTkButton(dalam, text="Lihat pesananku", height=44, corner_radius=22,
                      fg_color=UNGU_GELAP, hover_color=UNGU, text_color="white",
                      font=font(12, True), command=lambda: layar.after(150, ke_pesanan)
                      ).pack(fill="x", pady=(12, 0))
    ctk.CTkButton(dalam, text="Tutup", height=38, corner_radius=19, fg_color="transparent",
                  hover_color=UNGU_MUDA, text_color=ABU, font=font(11, True),
                  command=tutup).pack(fill="x", pady=(6, 0))


def periksa(app, buka_pesanan=None):
    """Dipanggil tiap beberapa detik dari main.py."""
    user = app.user
    if not user or user.get("toko_id"):          # belum login, atau akun admin kios
        return
    baru = daftar(user["id"], hanya_baru=True)
    segarkan_lonceng(app, len(baru))
    if not hasattr(app, "sudah_toast"):
        app.sudah_toast = set()
    belum = []
    for n in baru:
        kunci = (user["id"], n["pesanan_id"], n["toko_id"], n["status"])
        if kunci not in app.sudah_toast:
            app.sudah_toast.add(kunci)
            belum.append(n)
    if belum:
        n = belum[0]
        judul = "Pesananmu siap diambil!" if n["status"] == "Siap diambil" else "Pesanan selesai"
        teks = n["teks"]
        if len(belum) > 1:
            teks += f"  (+{len(belum) - 1} lagi)"
        tampilkan_toast(app, judul, teks, buka_pesanan)