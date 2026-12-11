"""storage.py - DATABASE TasteBite (SQLite) + file handling (struk & laporan).

File database : data_app/tastebite.db
Struk (.txt)  : data_app/struk/
Laporan (.csv): data_app/laporan/

Tabel:
  users         akun pembeli & admin kios
  toko, menu    daftar kios dan menunya (diisi dari data.py)
  pesanan       satu kali checkout (bisa banyak kios) + nomor antrian
  pesanan_toko  bagian pesanan untuk tiap kios + status per kios
  pesanan_item  menu yang dipesan
"""
import csv
import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_app")
FILE_DB = os.path.join(FOLDER, "tastebite.db")
FOLDER_STRUK = os.path.join(FOLDER, "struk")
FOLDER_LAPORAN = os.path.join(FOLDER, "laporan")

SKEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nama        TEXT NOT NULL,
    telepon     TEXT NOT NULL UNIQUE,
    email       TEXT NOT NULL UNIQUE,
    status      TEXT NOT NULL DEFAULT 'Umum',
    nim         TEXT NOT NULL DEFAULT '',
    garam       TEXT NOT NULL,
    sandi_hash  TEXT NOT NULL,
    peran       TEXT NOT NULL DEFAULT 'pembeli',
    toko_id     TEXT,
    kode        TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS toko (
    id    TEXT PRIMARY KEY,
    nama  TEXT NOT NULL,
    jenis TEXT NOT NULL,
    tagline TEXT NOT NULL DEFAULT '',
    emoji   TEXT NOT NULL DEFAULT '',
    mulai   INTEGER NOT NULL DEFAULT 0,
    dinamis INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS menu (
    id       TEXT PRIMARY KEY,
    toko_id  TEXT NOT NULL REFERENCES toko(id),
    nama     TEXT NOT NULL,
    harga    INTEGER NOT NULL,
    kategori TEXT NOT NULL,
    deskripsi TEXT NOT NULL DEFAULT '',
    emoji     TEXT NOT NULL DEFAULT '',
    populer   INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS pesanan (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES users(id),
    tanggal       TEXT NOT NULL,
    waktu         TEXT NOT NULL,
    nomor_antrian INTEGER NOT NULL,
    metode        TEXT NOT NULL,
    subtotal      INTEGER NOT NULL,
    ongkir        INTEGER NOT NULL,
    layanan       INTEGER NOT NULL,
    diskon        INTEGER NOT NULL,
    total         INTEGER NOT NULL,
    siap_dari     TEXT NOT NULL,
    siap_sampai   TEXT NOT NULL,
    catatan       TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS pesanan_toko (
    pesanan_id INTEGER NOT NULL REFERENCES pesanan(id),
    toko_id    TEXT NOT NULL REFERENCES toko(id),
    subtotal   INTEGER NOT NULL,
    ongkir     INTEGER NOT NULL,
    diskon     INTEGER NOT NULL,
    status     TEXT NOT NULL DEFAULT 'Diproses',
    PRIMARY KEY (pesanan_id, toko_id)
);
CREATE TABLE IF NOT EXISTS pesanan_item (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    pesanan_id INTEGER NOT NULL REFERENCES pesanan(id),
    toko_id    TEXT NOT NULL REFERENCES toko(id),
    item_id    TEXT NOT NULL,
    nama_item  TEXT NOT NULL,
    harga      INTEGER NOT NULL,
    jumlah     INTEGER NOT NULL
);
"""

STATUS_ALUR = ["Diproses", "Siap diambil", "Selesai"]


# ---------- koneksi ----------
@contextmanager
def _db():
    os.makedirs(FOLDER, exist_ok=True)
    k = sqlite3.connect(FILE_DB)
    k.row_factory = sqlite3.Row
    k.execute("PRAGMA foreign_keys = ON")
    try:
        yield k
        k.commit()
    except Exception:
        k.rollback()
        raise
    finally:
        k.close()


def _hash(sandi, garam):
    return hashlib.sha256((garam + sandi).encode("utf-8")).hexdigest()


def _bersihkan_telepon(telepon):
    return telepon.replace(" ", "").replace("-", "")


def _rp(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def kode_antrian(nomor):
    return f"A{nomor:03d}"


def _user(row):
    return {"id": row["id"], "nama": row["nama"], "telepon": row["telepon"],
            "email": row["email"], "status": row["status"], "nim": row["nim"],
            "peran": row["peran"], "toko_id": row["toko_id"]}


# ---------- persiapan ----------
def _tambah_kolom(k, tabel, kolom, definisi):
    """Migrasi: tambah kolom ke tabel lama kalau belum ada (database versi sebelumnya)."""
    ada = [r["name"] for r in k.execute(f"PRAGMA table_info({tabel})")]
    if kolom not in ada:
        k.execute(f"ALTER TABLE {tabel} ADD COLUMN {kolom} {definisi}")


def siapkan(stores, admin_awal):
    """Buat tabel (kalau belum ada), isi daftar toko/menu, dan buat akun admin kios."""
    with _db() as k:
        k.executescript(SKEMA)
        _tambah_kolom(k, "users", "kode", "TEXT NOT NULL DEFAULT ''")
        _tambah_kolom(k, "toko", "tagline", "TEXT NOT NULL DEFAULT ''")
        _tambah_kolom(k, "toko", "emoji", "TEXT NOT NULL DEFAULT ''")
        _tambah_kolom(k, "toko", "mulai", "INTEGER NOT NULL DEFAULT 0")
        _tambah_kolom(k, "toko", "dinamis", "INTEGER NOT NULL DEFAULT 0")
        _tambah_kolom(k, "menu", "deskripsi", "TEXT NOT NULL DEFAULT ''")
        _tambah_kolom(k, "menu", "emoji", "TEXT NOT NULL DEFAULT ''")
        _tambah_kolom(k, "menu", "populer", "INTEGER NOT NULL DEFAULT 0")
        for t in stores:
            # UPSERT (bukan REPLACE) supaya riwayat pesanan yang sudah ada tidak rusak
            k.execute("INSERT INTO toko(id, nama, jenis) VALUES (?, ?, ?) "
                      "ON CONFLICT(id) DO UPDATE SET nama = excluded.nama, jenis = excluded.jenis",
                      (t.toko_id, t.nama, t.jenis))
            for m in t.menu:
                k.execute("INSERT INTO menu(id, toko_id, nama, harga, kategori) "
                          "VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET "
                          "nama = excluded.nama, harga = excluded.harga, "
                          "kategori = excluded.kategori",
                          (m.item_id, t.toko_id, m.nama, m.harga, m.kategori))
        for email, nama, toko_id, sandi, telepon, kode in admin_awal:
            row = k.execute("SELECT id, kode FROM users WHERE email = ?", (email,)).fetchone()
            garam = secrets.token_hex(8)
            if row is None:
                k.execute("INSERT INTO users(nama, telepon, email, status, nim, garam, "
                          "sandi_hash, peran, toko_id, kode) "
                          "VALUES (?, ?, ?, 'Admin', '', ?, ?, 'admin', ?, ?)",
                          (nama, telepon, email, garam, _hash(sandi, garam), toko_id, kode))
            elif row["kode"] == "":
                # akun admin dari versi lama: beri kode unik + PIN baru
                k.execute("UPDATE users SET kode = ?, garam = ?, sandi_hash = ? WHERE id = ?",
                          (kode, garam, _hash(sandi, garam), row["id"]))


# ---------- warung baru (didaftarkan dari layar login admin) ----------
def kode_tersedia(kode):
    with _db() as k:
        row = k.execute("SELECT 1 FROM users WHERE UPPER(kode) = ?", (kode.strip().upper(),)).fetchone()
    return row is None


def daftar_warung(nama, kode, tagline, ikon, nama_menu, harga_menu, pin):
    """Simpan warung baru + menu andalannya + akun admin-nya. Mengembalikan objek Toko."""
    from models import MenuItem, Toko
    kode = kode.strip().upper()
    toko_id = "w-" + kode.lower()
    item_id = toko_id + "-1"
    tagline = tagline.strip() or "Warung baru di TasteBite"
    ikon = ikon.strip()[:4] or "🍽️"
    garam = secrets.token_hex(8)
    with _db() as k:
        k.execute("INSERT INTO toko(id, nama, jenis, tagline, emoji, mulai, dinamis) "
                  "VALUES (?, ?, 'Warung Baru', ?, ?, ?, 1)",
                  (toko_id, nama.strip(), tagline, ikon, harga_menu))
        k.execute("INSERT INTO menu(id, toko_id, nama, harga, kategori, deskripsi, emoji, populer) "
                  "VALUES (?, ?, ?, ?, 'Populer', ?, ?, 1)",
                  (item_id, toko_id, nama_menu.strip(), harga_menu,
                   "Menu andalan " + nama.strip(), ikon))
        k.execute("INSERT INTO users(nama, telepon, email, status, nim, garam, sandi_hash, "
                  "peran, toko_id, kode) VALUES (?, ?, ?, 'Admin', '', ?, ?, 'admin', ?, ?)",
                  ("Admin " + nama.strip(), "adm-" + kode.lower(),
                   kode.lower() + "@admin.tastebite", garam, _hash(pin, garam), toko_id, kode))
    return _bangun_toko(toko_id, nama.strip(), "Warung Baru", tagline, ikon, harga_menu,
                        [(item_id, nama_menu.strip(), harga_menu, "Populer",
                          "Menu andalan " + nama.strip(), ikon, 1)])


def _bangun_toko(toko_id, nama, jenis, tagline, ikon, mulai, menu_rows):
    from models import MenuItem, Toko
    menu = [MenuItem(i, n, d, h, kat, "", e or ikon, bool(p), "")
            for i, n, h, kat, d, e, p in menu_rows]
    return Toko(toko_id=toko_id, nama=nama, jenis=jenis, grup="Baru", tagline=tagline,
                badge="Baru", badge_bg="#f0e6f5", badge_teks="#652387",
                rating=5.0, ulasan="Baru", estimasi="10–20 mnt", jarak="0,5 km",
                mulai=mulai, emoji=ikon, kategori_menu=["Populer"], menu=menu)


def muat_warung_tambahan():
    """Ambil semua warung yang didaftarkan lewat aplikasi (untuk ditampilkan di beranda)."""
    hasil = []
    with _db() as k:
        for t in k.execute("SELECT * FROM toko WHERE dinamis = 1 ORDER BY rowid").fetchall():
            menu = [(m["id"], m["nama"], m["harga"], m["kategori"], m["deskripsi"],
                     m["emoji"], m["populer"])
                    for m in k.execute("SELECT * FROM menu WHERE toko_id = ? ORDER BY rowid",
                                       (t["id"],)).fetchall()]
            hasil.append(_bangun_toko(t["id"], t["nama"], t["jenis"], t["tagline"],
                                      t["emoji"] or "🍽️", t["mulai"], menu))
    return hasil


# ---------- akun ----------
def sudah_terdaftar(email, telepon):
    email = email.strip().lower()
    telepon = _bersihkan_telepon(telepon)
    with _db() as k:
        row = k.execute("SELECT 1 FROM users WHERE email = ? OR telepon = ?",
                        (email, telepon)).fetchone()
    return row is not None


def daftar(nama, telepon, email, status, nim, sandi):
    """Simpan akun pembeli baru. Mengembalikan data user (tanpa sandi)."""
    garam = secrets.token_hex(8)
    with _db() as k:
        cur = k.execute(
            "INSERT INTO users(nama, telepon, email, status, nim, garam, sandi_hash, peran) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 'pembeli')",
            (nama.strip(), _bersihkan_telepon(telepon), email.strip().lower(),
             status, nim.strip(), garam, _hash(sandi, garam)))
        row = k.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _user(row)


def masuk(identitas, sandi, peran="pembeli"):
    """Login. Mengembalikan (user, pesan_error). user = None kalau gagal.

    Pembeli : identitas = email atau nomor HP.
    Admin   : identitas = kode unik kios (boleh juga email admin).
    """
    identitas = identitas.strip().lower()
    telepon = _bersihkan_telepon(identitas)
    with _db() as k:
        if peran == "admin":
            row = k.execute("SELECT * FROM users WHERE peran = 'admin' AND "
                            "(LOWER(kode) = ? OR email = ?)", (identitas, identitas)).fetchone()
            if row is None or row["sandi_hash"] != _hash(sandi, row["garam"]):
                return None, "Kode unik atau PIN admin salah."
            return _user(row), ""
        row = k.execute("SELECT * FROM users WHERE email = ? OR telepon = ?",
                        (identitas, telepon)).fetchone()
    if row is None or row["sandi_hash"] != _hash(sandi, row["garam"]):
        return None, "Email/nomor HP atau kata sandi salah."
    if row["peran"] != "pembeli":
        return None, "Ini akun admin kios. Pilih tab Admin toko untuk masuk."
    return _user(row), ""


# ---------- pesanan ----------
def buat_pesanan(user_id, ringkasan, kelompok, metode, catatan, est_min, est_maks):
    """Simpan satu kali checkout (boleh banyak kios).

    kelompok = list of (Toko, [(MenuItem, jumlah), ...])
    Mengembalikan info pesanan: id, nomor antrian, estimasi siap.
    """
    sekarang = datetime.now()
    tanggal = sekarang.strftime("%Y-%m-%d")
    ids = [t.toko_id for t, _ in kelompok]
    with _db() as k:
        nomor = k.execute("SELECT COALESCE(MAX(nomor_antrian), 0) FROM pesanan "
                          "WHERE tanggal = ?", (tanggal,)).fetchone()[0] + 1
        tanda = ",".join("?" * len(ids))
        di_depan = k.execute(
            "SELECT COUNT(DISTINCT pt.pesanan_id) FROM pesanan_toko pt "
            "JOIN pesanan p ON p.id = pt.pesanan_id "
            f"WHERE p.tanggal = ? AND pt.status = 'Diproses' AND pt.toko_id IN ({tanda})",
            [tanggal] + ids).fetchone()[0]
        tambahan = min(di_depan * 2, 20)          # tiap antrian di depan ~ +2 menit
        menit_a = est_min + tambahan
        menit_b = est_maks + tambahan
        siap_dari = (sekarang + timedelta(minutes=menit_a)).strftime("%H:%M")
        siap_sampai = (sekarang + timedelta(minutes=menit_b)).strftime("%H:%M")

        cur = k.execute(
            "INSERT INTO pesanan(user_id, tanggal, waktu, nomor_antrian, metode, subtotal, "
            "ongkir, layanan, diskon, total, siap_dari, siap_sampai, catatan) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, tanggal, sekarang.strftime("%H:%M"), nomor, metode,
             ringkasan["subtotal"], ringkasan["ongkir"], ringkasan["layanan"],
             ringkasan["diskon"], ringkasan["total"], siap_dari, siap_sampai, catatan))
        pid = cur.lastrowid
        for r in ringkasan["toko"]:
            k.execute("INSERT INTO pesanan_toko(pesanan_id, toko_id, subtotal, ongkir, diskon) "
                      "VALUES (?, ?, ?, ?, ?)",
                      (pid, r["toko_id"], r["subtotal"], r["ongkir"], r["diskon"]))
        for toko, baris in kelompok:
            for item, jumlah in baris:
                k.execute("INSERT INTO pesanan_item(pesanan_id, toko_id, item_id, nama_item, "
                          "harga, jumlah) VALUES (?, ?, ?, ?, ?, ?)",
                          (pid, toko.toko_id, item.item_id, item.nama, item.harga, jumlah))
    return {"id": pid, "nomor": nomor, "kode": kode_antrian(nomor),
            "waktu": sekarang.strftime("%d/%m/%Y %H:%M"), "tanggal": tanggal,
            "menit_a": menit_a, "menit_b": menit_b, "siap_dari": siap_dari,
            "siap_sampai": siap_sampai, "di_depan": di_depan, "metode": metode,
            "catatan": catatan}


def ambil_pesanan(user_id):
    """Riwayat pesanan satu pembeli, terbaru di atas."""
    hasil = []
    with _db() as k:
        daftar_p = k.execute("SELECT * FROM pesanan WHERE user_id = ? ORDER BY id DESC",
                             (user_id,)).fetchall()
        for p in daftar_p:
            bagian = []
            for pt in k.execute("SELECT pt.*, t.nama AS nama_toko FROM pesanan_toko pt "
                                "JOIN toko t ON t.id = pt.toko_id WHERE pt.pesanan_id = ?",
                                (p["id"],)).fetchall():
                items = k.execute("SELECT nama_item, harga, jumlah FROM pesanan_item "
                                  "WHERE pesanan_id = ? AND toko_id = ?",
                                  (p["id"], pt["toko_id"])).fetchall()
                bagian.append({"toko_id": pt["toko_id"], "nama_toko": pt["nama_toko"],
                               "status": pt["status"], "subtotal": pt["subtotal"],
                               "item": [dict(i) for i in items]})
            data = dict(p)
            data["kode"] = kode_antrian(p["nomor_antrian"])
            data["bagian"] = bagian
            hasil.append(data)
    return hasil


def pesanan_pertama(user_id):
    with _db() as k:
        n = k.execute("SELECT COUNT(*) FROM pesanan WHERE user_id = ?", (user_id,)).fetchone()[0]
    return n == 0


# ---------- admin kios ----------
def laporan_hari_ini(toko_id, tanggal=None):
    """Ringkasan penjualan satu kios untuk satu hari (default: hari ini)."""
    tanggal = tanggal or datetime.now().strftime("%Y-%m-%d")
    with _db() as k:
        jumlah_pesanan = k.execute(
            "SELECT COUNT(*) FROM pesanan_toko pt JOIN pesanan p ON p.id = pt.pesanan_id "
            "WHERE pt.toko_id = ? AND p.tanggal = ?", (toko_id, tanggal)).fetchone()[0]
        menu_terjual = k.execute(
            "SELECT COALESCE(SUM(pi.jumlah), 0) FROM pesanan_item pi "
            "JOIN pesanan p ON p.id = pi.pesanan_id "
            "WHERE pi.toko_id = ? AND p.tanggal = ?", (toko_id, tanggal)).fetchone()[0]
        penjualan = k.execute(
            "SELECT COALESCE(SUM(pt.subtotal), 0) FROM pesanan_toko pt "
            "JOIN pesanan p ON p.id = pt.pesanan_id "
            "WHERE pt.toko_id = ? AND p.tanggal = ?", (toko_id, tanggal)).fetchone()[0]
        terlaris = k.execute(
            "SELECT pi.nama_item AS nama, SUM(pi.jumlah) AS jumlah FROM pesanan_item pi "
            "JOIN pesanan p ON p.id = pi.pesanan_id "
            "WHERE pi.toko_id = ? AND p.tanggal = ? "
            "GROUP BY pi.nama_item ORDER BY jumlah DESC, nama LIMIT 3",
            (toko_id, tanggal)).fetchall()
        daftar_p = k.execute(
            "SELECT p.id, p.nomor_antrian, p.waktu, p.catatan, pt.status, pt.subtotal, "
            "u.nama AS pembeli FROM pesanan_toko pt "
            "JOIN pesanan p ON p.id = pt.pesanan_id JOIN users u ON u.id = p.user_id "
            "WHERE pt.toko_id = ? AND p.tanggal = ? ORDER BY p.id DESC",
            (toko_id, tanggal)).fetchall()
        pesanan = []
        for p in daftar_p:
            items = k.execute("SELECT nama_item, jumlah FROM pesanan_item "
                              "WHERE pesanan_id = ? AND toko_id = ?",
                              (p["id"], toko_id)).fetchall()
            d = dict(p)
            d["kode"] = kode_antrian(p["nomor_antrian"])
            d["item"] = [dict(i) for i in items]
            pesanan.append(d)
    return {"tanggal": tanggal, "jumlah_pesanan": jumlah_pesanan,
            "menu_terjual": menu_terjual, "penjualan": penjualan,
            "terlaris": [dict(t) for t in terlaris], "pesanan": pesanan}


def ubah_status(pesanan_id, toko_id, status):
    with _db() as k:
        k.execute("UPDATE pesanan_toko SET status = ? WHERE pesanan_id = ? AND toko_id = ?",
                  (status, pesanan_id, toko_id))


# ---------- file handling: struk & laporan ----------
def simpan_struk(user, info, ringkasan, kelompok):
    """Tulis struk pembayaran ke file .txt. Mengembalikan path file."""
    os.makedirs(FOLDER_STRUK, exist_ok=True)
    nama_file = f"{info['kode']}_{info['tanggal'].replace('-', '')}_{info['id']}.txt"
    path = os.path.join(FOLDER_STRUK, nama_file)
    garis = "=" * 36
    baris = [garis, "           TASTEBITE", "        STRUK PEMBAYARAN", garis,
             f"Antrian : {info['kode']}", f"Waktu   : {info['waktu']}",
             f"Pembeli : {user['nama']}", f"Metode  : {info['metode']}", "-" * 36]
    for toko, items in kelompok:
        baris.append(f"[{toko.nama}]")
        for item, jumlah in items:
            baris.append(f" {jumlah} x {item.nama}")
            baris.append(f"      {_rp(item.harga * jumlah)}")
    baris += ["-" * 36, f"Subtotal      : {_rp(ringkasan['subtotal'])}",
              f"Ongkir        : {_rp(ringkasan['ongkir'])}",
              f"Biaya layanan : {_rp(ringkasan['layanan'])}"]
    if ringkasan["diskon"] > 0:
        baris.append(f"Diskon        : -{_rp(ringkasan['diskon'])}")
    baris += [f"TOTAL         : {_rp(ringkasan['total'])}", "-" * 36,
              f"Estimasi siap : {info['siap_dari']} - {info['siap_sampai']}", garis,
              "   Terima kasih sudah memesan!", garis]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    return path


def ekspor_laporan_csv(toko_id, nama_toko):
    """Simpan laporan penjualan kios hari ini ke file .csv. Mengembalikan path file."""
    os.makedirs(FOLDER_LAPORAN, exist_ok=True)
    tanggal = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(FOLDER_LAPORAN, f"laporan_{toko_id}_{tanggal}.csv")
    with _db() as k:
        data = k.execute(
            "SELECT p.nomor_antrian, p.waktu, u.nama AS pembeli, pi.nama_item, pi.harga, "
            "pi.jumlah, pt.status FROM pesanan_item pi "
            "JOIN pesanan p ON p.id = pi.pesanan_id JOIN users u ON u.id = p.user_id "
            "JOIN pesanan_toko pt ON pt.pesanan_id = p.id AND pt.toko_id = pi.toko_id "
            "WHERE pi.toko_id = ? AND p.tanggal = ? ORDER BY p.id", (toko_id, tanggal)).fetchall()
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        tulis = csv.writer(f)
        tulis.writerow([f"Laporan {nama_toko}", tanggal])
        tulis.writerow(["Antrian", "Waktu", "Pembeli", "Menu", "Harga", "Jumlah", "Total", "Status"])
        total = 0
        for r in data:
            jumlah_harga = r["harga"] * r["jumlah"]
            total += jumlah_harga
            tulis.writerow([kode_antrian(r["nomor_antrian"]), r["waktu"], r["pembeli"],
                            r["nama_item"], r["harga"], r["jumlah"], jumlah_harga, r["status"]])
        tulis.writerow([])
        tulis.writerow(["", "", "", "", "", "TOTAL PENJUALAN", total, ""])
    return path

# ---------- menu tambahan dari dashboard admin ----------
def tambah_menu(toko, nama, harga, kategori, deskripsi):
    """Simpan menu baru ke database dan langsung masukkan ke toko."""
    from models import MenuItem
    item_id = f"{toko.toko_id}~{secrets.token_hex(4)}"   # tanda ~ = menu tambahan
    emoji = getattr(toko, "emoji", "") or "🍽️"
    populer = kategori == "Populer"
    with _db() as k:
        k.execute("INSERT INTO menu(id, toko_id, nama, harga, kategori, deskripsi, emoji, populer) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (item_id, toko.toko_id, nama, harga, kategori, deskripsi, emoji, int(populer)))
    toko.menu = list(toko.menu) + [MenuItem(item_id, nama, deskripsi, harga, kategori,
                                            "", emoji, populer, "")]
    if kategori not in toko.kategori_menu:
        toko.kategori_menu = list(toko.kategori_menu) + [kategori]


def muat_menu_tambahan(stores):
    """Dipanggil saat aplikasi dibuka: kembalikan menu tambahan ke tiap toko."""
    from models import MenuItem
    with _db() as k:
        for toko in stores:
            sudah = {m.item_id for m in toko.menu}
            rows = k.execute("SELECT * FROM menu WHERE toko_id = ? AND instr(id, '~') > 0 "
                             "ORDER BY rowid", (toko.toko_id,)).fetchall()
            for r in rows:
                if r["id"] not in sudah:
                    toko.menu = list(toko.menu) + [MenuItem(
                        r["id"], r["nama"], r["deskripsi"], r["harga"], r["kategori"],
                        "", r["emoji"], bool(r["populer"]), "")]
                if r["kategori"] not in toko.kategori_menu:
                    toko.kategori_menu = list(toko.kategori_menu) + [r["kategori"]]


def hapus_menu(toko, item_id):
    with _db() as k:
        k.execute("DELETE FROM menu WHERE id = ? AND toko_id = ?", (item_id, toko.toko_id))
    toko.menu = [m for m in toko.menu if m.item_id != item_id]