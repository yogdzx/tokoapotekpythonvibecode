# Sistem Informasi Manajemen Apotek Mini — Implementation Plan

Membangun aplikasi web manajemen apotek lengkap menggunakan Flask + SQLite, mencakup Authentication, Dashboard, Master Data Obat, Transaksi Kasir, dan Laporan Penjualan.

## Arsitektur & Struktur Proyek

```
c:\PythonPBO_L\
├── app.py                   # Entry point & konfigurasi Flask
├── models.py                # SQLAlchemy ORM models
├── init_db.py               # Script inisialisasi DB & dummy data
├── requirements.txt         # Dependencies
├── apotek.db                # SQLite database (auto-generated)
├── static/
│   ├── css/
│   │   └── style.css        # Custom CSS (print-friendly, overrides)
│   └── js/
│       └── kasir.js         # JavaScript logika keranjang belanja
└── templates/
    ├── base.html             # Base template (sidebar layout + Tailwind CDN)
    ├── login.html            # Halaman login
    ├── dashboard.html        # Dashboard dengan metrik & alerts
    ├── obat/
    │   ├── list.html         # Data table obat + aksi
    │   └── form.html         # Form tambah/edit obat
    ├── transaksi/
    │   ├── kasir.html        # Form kasir + keranjang dinamis
    │   └── struk.html        # Halaman cetak struk (print-friendly)
    └── laporan/
        └── penjualan.html    # Rekap penjualan + filter tanggal
```

## Proposed Changes

### 1. Project Foundation & Dependencies

#### [NEW] [requirements.txt](file:///c:/PythonPBO_L/requirements.txt)
- `Flask`, `Flask-SQLAlchemy`, `Flask-Login`, `Werkzeug`

---

### 2. Database Models

#### [NEW] [models.py](file:///c:/PythonPBO_L/models.py)
- **`User`**: `id`, `username`, `password` (hashed), `role` (Admin/Kasir). Implements `UserMixin` for Flask-Login.
- **`Obat`**: `id`, `nama_obat`, `jenis_obat` (Tablet/Sirup/Kapsul), `harga_beli`, `harga_jual`, `stok`, `tgl_kadaluarsa`.
- **`Penjualan`** (header): `id`, `no_faktur` (unique), `tanggal`, `id_user` (FK → users), `total_bayar`.
- **`DetailPenjualan`**: `id`, `no_faktur` (FK → penjualan.no_faktur), `id_obat` (FK → obat), `jumlah_beli`, `subtotal`.
- Foreign keys dan relationships yang tepat antar tabel.

---

### 3. Database Initialization & Seed Data

#### [NEW] [init_db.py](file:///c:/PythonPBO_L/init_db.py)
- Membuat semua tabel via `db.create_all()`.
- Seed user: `admin`/`admin123` (role Admin) dan `kasir`/`kasir123` (role Kasir).
- Seed 10+ obat sample dengan data realistis (nama obat, harga, stok, tanggal kadaluarsa bervariasi — termasuk beberapa obat stok < 10 dan kadaluarsa < 3 bulan untuk testing alert).

---

### 4. Flask Application & Routes

#### [NEW] [app.py](file:///c:/PythonPBO_L/app.py)

**Authentication Routes:**
- `GET/POST /login` — Form login, validasi credential, set session.
- `GET /logout` — Clear session, redirect ke login.
- Decorator `@login_required` untuk proteksi semua route.
- Decorator custom `@admin_required` untuk proteksi route admin-only (return 403 / flash message untuk Kasir).

**Dashboard Route:**
- `GET /` atau `GET /dashboard` — Query metrik: total pendapatan hari ini, jumlah transaksi hari ini, total jenis obat. Query alert stok kritis (< 10) dan kadaluarsa (< 3 bulan).

**Master Data Obat Routes (Admin Only):**
- `GET /obat` — List semua obat dalam tabel.
- `GET/POST /obat/tambah` — Form tambah obat baru, validasi harga_jual ≥ harga_beli & stok ≥ 0.
- `GET/POST /obat/edit/<id>` — Form edit obat.
- `POST /obat/hapus/<id>` — Hapus obat (proteksi jika sudah ada di transaksi → flash error).

**Transaksi/Kasir Routes:**
- `GET /kasir` — Render halaman kasir dengan dropdown obat.
- `GET /api/obat/<id>` — JSON API endpoint: return harga_jual & stok obat untuk JS.
- `POST /kasir/simpan` — Terima JSON keranjang, dalam satu DB transaction: simpan ke `penjualan` + `detail_penjualan`, kurangi stok obat. Generate `no_faktur` format `INV-YYYYMMDD-XXXX`.

**Laporan Routes:**
- `GET /laporan` — Rekap penjualan dengan filter tanggal.
- `GET /struk/<no_faktur>` — Halaman cetak struk (print-friendly, auto `window.print()`).

---

### 5. Frontend Templates

#### [NEW] [base.html](file:///c:/PythonPBO_L/templates/base.html)
- Tailwind CSS v3 via CDN.
- Layout sidebar profesional: logo, navigasi berdasarkan role (Admin melihat semua menu, Kasir hanya Dashboard/Kasir/Laporan).
- Flash messages area.
- Responsive (sidebar collapse di mobile).

#### [NEW] [login.html](file:///c:/PythonPBO_L/templates/login.html)
- Form login centered, card design modern.

#### [NEW] [dashboard.html](file:///c:/PythonPBO_L/templates/dashboard.html)
- Card metrik (pendapatan, transaksi, total obat).
- Tabel alert stok kritis & kadaluarsa.

#### [NEW] [obat/list.html](file:///c:/PythonPBO_L/templates/obat/list.html)
- Data table obat dengan kolom lengkap + tombol Edit/Hapus.
- Tombol Tambah Obat Baru.

#### [NEW] [obat/form.html](file:///c:/PythonPBO_L/templates/obat/form.html)
- Form input/edit obat dengan validasi client-side + server-side.

#### [NEW] [transaksi/kasir.html](file:///c:/PythonPBO_L/templates/transaksi/kasir.html)
- No Faktur (auto-generated, readonly).
- Dropdown obat + field harga (auto-fill) + input jumlah + tombol "Tambah ke Keranjang".
- Tabel keranjang dinamis (JS-driven) + total bayar otomatis.
- Input nominal bayar + perhitungan kembalian.
- Tombol "Simpan Transaksi".

#### [NEW] [transaksi/struk.html](file:///c:/PythonPBO_L/templates/transaksi/struk.html)
- Layout struk minimalis, print-friendly CSS.
- Auto-trigger `window.print()`.

#### [NEW] [laporan/penjualan.html](file:///c:/PythonPBO_L/templates/laporan/penjualan.html)
- Filter tanggal (dari - sampai) + tabel riwayat transaksi.

---

### 6. Static Assets

#### [NEW] [static/css/style.css](file:///c:/PythonPBO_L/static/css/style.css)
- Print-friendly CSS (`@media print`).
- Custom scrollbar, transitions, overrides.

#### [NEW] [static/js/kasir.js](file:///c:/PythonPBO_L/static/js/kasir.js)
- `fetchObatDetail(id)` — Fetch harga & stok via API.
- `addToCart()` — Validasi stok, tambah item ke array keranjang, render ulang tabel.
- `removeFromCart(index)` — Hapus item dari keranjang.
- `calculateTotal()` — Hitung total bayar & kembalian secara dinamis.
- `saveTransaction()` — Kirim keranjang via `fetch()` POST JSON ke backend.

---

## Logika Bisnis Utama

| Rule | Implementasi |
|------|-------------|
| Password hashing | `generate_password_hash()` / `check_password_hash()` dari Werkzeug |
| RBAC | Decorator `@admin_required` — cek `current_user.role == 'Admin'` |
| Validasi harga | Server-side: `harga_jual >= harga_beli`, `stok >= 0` |
| Validasi stok kasir | Client-side (JS) + Server-side (Python) double check |
| No Faktur | Format `INV-YYYYMMDD-XXXX`, auto-increment per hari |
| Atomic transaction | `db.session` commit sekali untuk penjualan + detail + stok update |
| Proteksi hapus obat | Cek `DetailPenjualan.query.filter_by(id_obat=id).first()` sebelum delete |

## Verification Plan

### Automated Tests
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database with seed data
python init_db.py

# Run the Flask app
python app.py
```

### Manual Verification
1. Login sebagai Admin (`admin`/`admin123`) — akses semua menu.
2. Login sebagai Kasir (`kasir`/`kasir123`) — verifikasi tidak bisa akses Master Data Obat.
3. Dashboard — verifikasi metrik dan alert muncul.
4. CRUD obat — tambah, edit, hapus (cek proteksi hapus).
5. Kasir — tambah item, validasi stok, simpan transaksi, cek stok berkurang.
6. Laporan — filter tanggal, cetak struk.
