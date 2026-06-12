# =============================================================================
# models.py — Definisi Model Database (ORM) untuk Apotek Mini
# =============================================================================
# Menggunakan Flask-SQLAlchemy untuk mapping tabel database SQLite.
# Tabel: users, obat, penjualan, detail_penjualan
# =============================================================================

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

# Inisialisasi SQLAlchemy — akan di-bind ke app Flask di app.py
db = SQLAlchemy()


class User(UserMixin, db.Model):
    """
    Model tabel 'users' untuk autentikasi dan RBAC.
    - Role 'Admin': akses penuh ke semua fitur.
    - Role 'Kasir': akses terbatas (Dashboard, Kasir, Laporan sendiri).
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # Hashed via Werkzeug
    role = db.Column(db.String(20), nullable=False, default='Kasir')  # 'Admin' atau 'Kasir'

    # Relasi: satu user bisa punya banyak transaksi penjualan
    penjualan = db.relationship('Penjualan', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Obat(db.Model):
    """
    Model tabel 'obat' — Master Data Obat.
    Menyimpan informasi lengkap setiap obat yang tersedia di apotek.
    """
    __tablename__ = 'obat'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_obat = db.Column(db.String(150), nullable=False)
    jenis_obat = db.Column(db.String(20), nullable=False)  # Tablet, Sirup, Kapsul
    harga_beli = db.Column(db.Float, nullable=False)
    harga_jual = db.Column(db.Float, nullable=False)
    stok = db.Column(db.Integer, nullable=False, default=0)
    tgl_kadaluarsa = db.Column(db.Date, nullable=False)

    # Relasi: satu obat bisa muncul di banyak detail penjualan
    detail_penjualan = db.relationship('DetailPenjualan', backref='obat', lazy=True)

    def __repr__(self):
        return f'<Obat {self.nama_obat} (Stok: {self.stok})>'


class Penjualan(db.Model):
    """
    Model tabel 'penjualan' — Header Transaksi Penjualan.
    Setiap record mewakili satu transaksi kasir dengan nomor faktur unik.
    """
    __tablename__ = 'penjualan'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    no_faktur = db.Column(db.String(50), unique=True, nullable=False)
    tanggal = db.Column(db.DateTime, nullable=False, default=datetime.now)
    id_user = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_bayar = db.Column(db.Float, nullable=False, default=0)

    # Relasi: satu penjualan punya banyak detail item
    details = db.relationship('DetailPenjualan', backref='penjualan', lazy=True)

    def __repr__(self):
        return f'<Penjualan {self.no_faktur}>'


class DetailPenjualan(db.Model):
    """
    Model tabel 'detail_penjualan' — Detail Item per Transaksi.
    Menyimpan setiap item obat yang dibeli dalam satu transaksi.
    """
    __tablename__ = 'detail_penjualan'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    no_faktur = db.Column(db.String(50), db.ForeignKey('penjualan.no_faktur'), nullable=False)
    id_obat = db.Column(db.Integer, db.ForeignKey('obat.id'), nullable=False)
    jumlah_beli = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<Detail {self.no_faktur} - Obat ID:{self.id_obat} x{self.jumlah_beli}>'
