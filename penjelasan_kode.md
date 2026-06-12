# Penjelasan Kode: Sistem Informasi Manajemen Apotek Mini

Dokumen ini menjelaskan bagaimana aplikasi Apotek Mini dibangun, teknologi yang digunakan, dan bagaimana kode-kodenya saling berinteraksi.

## 1. Teknologi yang Digunakan (Tech Stack)

Aplikasi ini menggunakan perpaduan teknologi backend dan frontend standar untuk aplikasi web modern yang ringan:

*   **Backend Framework: Flask (Python)**
    Flask adalah framework web yang *micro* dan ringan. Digunakan untuk mengatur *routing* (URL aplikasi), menangani *request* dari pengguna, menjalankan logika bisnis, dan merender HTML.
*   **Database: SQLite**
    Database *file-based* yang ringan. Tidak perlu *server database* terpisah seperti MySQL atau PostgreSQL. Seluruh data disimpan dalam satu file fisik (`instance/apotek.db`).
*   **ORM: Flask-SQLAlchemy**
    ORM (Object-Relational Mapping) memungkinkan kita berinteraksi dengan database SQLite menggunakan objek dan kode Python, tanpa harus menulis *query* SQL mentah secara langsung.
*   **Autentikasi: Flask-Login & Werkzeug**
    Digunakan untuk mengelola *session* login pengguna dan mengenkripsi *password* agar aman di database.
*   **Frontend: HTML5, Tailwind CSS (via CDN), Vanilla JavaScript**
    *   **Tailwind CSS** digunakan untuk *styling* (desain, tata letak, warna) dengan menggunakan kelas-kelas *utility* langsung di HTML.
    *   **JavaScript** digunakan khusus di halaman kasir untuk membuat keranjang belanja yang interaktif tanpa harus me-*reload* halaman (*dynamic client-side rendering*).

---

## 2. Struktur Arsitektur (Model-View-Template)

Aplikasi Flask ini pada dasarnya mengikuti pola arsitektur **MVT (Model-View-Template)**:

1.  **Model (`models.py`)**: Bertanggung jawab atas struktur data dan interaksi dengan database.
2.  **View (`app.py`)**: Bertanggung jawab menerima *request* dari *browser*, mengambil data dari Model, menjalankan logika, dan mengirim data tersebut ke Template. Di Flask, *View* sering disebut sebagai *Routes* atau *Controllers*.
3.  **Template (`templates/*.html`)**: File HTML yang berisi tata letak presentasi. Menerima data dari View dan merendernya menjadi halaman web utuh yang dilihat pengguna.

---

## 3. Penjelasan Komponen Utama

Berikut adalah penjelasan fungsi dari masing-masing file kunci dalam proyek ini:

### `models.py` (Database & Struktur Data)
File ini mendefinisikan tabel-tabel di dalam database sebagai kelas Python (menggunakan SQLAlchemy).
*   `User`: Menyimpan data login admin dan kasir (id, username, password hash, role).
*   `Obat`: Menyimpan master data obat (id, nama, jenis, harga beli, harga jual, stok, dll).
*   `Penjualan`: Menyimpan *header* transaksi kasir (no faktur, tanggal, total bayar, id kasir yang melayani).
*   `DetailPenjualan`: Menyimpan *item* apa saja yang dibeli dalam satu transaksi (id penjualan, id obat, jumlah beli, harga, subtotal).

### `app.py` (Jantung Aplikasi)
Ini adalah file utama yang dijalankan oleh server. Isinya meliputi:
1.  **Inisialisasi**: Konfigurasi aplikasi Flask, koneksi ke database SQLite, dan setup Flask-Login.
2.  **Routing (Jalur URL)**: Mengatur apa yang terjadi jika pengguna membuka URL tertentu. Contoh:
    *   `@app.route('/login')`: Menampilkan halaman login dan mengecek *username/password*.
    *   `@app.route('/obat')`: Mengambil semua data obat dari database dan merender `templates/obat/list.html`.
    *   `@app.route('/kasir/simpan', methods=['POST'])`: Endpoint API yang menerima data keranjang dari JavaScript, memvalidasi stok, mengurangi stok obat, dan menyimpan transaksi ke tabel `Penjualan` dan `DetailPenjualan`.

### `init_db.py` (Seeder Database)
Skrip kecil yang hanya dijalankan sekali di awal. Fungsinya untuk membuat struktur tabel di dalam file `apotek.db` dan mengisi data awal (*dummy data*) seperti akun `admin`, `kasir`, dan beberapa contoh data obat agar aplikasi langsung bisa dites.

### `static/js/kasir.js` (Logika Frontend Kasir)
Skrip JavaScript yang berjalan di *browser* pengguna. Berfungsi untuk:
*   Mengambil harga dan sisa stok dari server saat kasir memilih obat di *dropdown*.
*   Menyimpan item ke dalam *array* `cart` di memori *browser* (keranjang belanja sementara).
*   Memvalidasi apakah jumlah beli melebihi stok.
*   Menghitung total harga dan kembalian secara otomatis.
*   Mengirim data keranjang final ke `app.py` (`/kasir/simpan`) menggunakan `fetch API` (AJAX).

---

## 4. Alur Kerja (Bagaimana Aplikasi Berjalan)

Mari kita ambil contoh skenario **"Kasir menambahkan obat baru"**:

1.  **Request (Browser)**: Admin mengklik tombol "Simpan" di form tambah obat. Browser mengirim `POST request` ke URL `/obat/tambah` membawa data nama obat, harga, stok, dll.
2.  **View (`app.py`)**: Fungsi `tambah_obat()` di `app.py` menerima *request* tersebut. Fungsi ini membuat objek `Obat` baru berdasarkan data yang diterima.
3.  **Model (Database)**: `app.py` memanggil `db.session.add()` dan `db.session.commit()`. SQLAlchemy menerjemahkan perintah Python ini menjadi instruksi `INSERT SQL` untuk memasukkan data ke dalam file `apotek.db`.
4.  **Response (Template)**: Setelah sukses menyimpan, `app.py` me-*redirect* browser kembali ke halaman `/obat` (daftar obat) dengan membawa pesan sukses.

Skenario **"Kasir melakukan transaksi"**:
1.  **Pilih Obat (JS)**: Kasir memilih obat. `kasir.js` mengambil info harga secara *background* (AJAX) ke `/api/obat/<id>` di `app.py`.
2.  **Keranjang (JS)**: Kasir mengklik "Tambah ke Keranjang". `kasir.js` mengupdate tampilan tabel keranjang di layar tanpa *reload* halaman.
3.  **Simpan Transaksi (JS -> Python)**: Kasir mengklik "Simpan Transaksi". `kasir.js` mengirim isi keranjang dalam format JSON ke `/kasir/simpan`.
4.  **Proses Backend (`app.py`)**: `app.py` menerima JSON, memvalidasi stok kembali (untuk keamanan ganda), memotong stok obat di tabel `Obat`, lalu mencatat transaksi di tabel `Penjualan` dan `DetailPenjualan`.
5.  **Cetak Struk**: `app.py` membalas dengan status *success*, lalu `kasir.js` mengarahkan (*redirect*) *browser* ke halaman cetak struk (`/struk/<no_faktur>`). Halaman struk memiliki kode JavaScript kecil `window.print()` yang otomatis memicu dialog *print* dari *browser*.
