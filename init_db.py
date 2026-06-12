# =============================================================================
# init_db.py — Inisialisasi Database & Data Dummy
# =============================================================================
# Jalankan script ini satu kali untuk membuat tabel dan mengisi data awal.
# Usage: python init_db.py
# =============================================================================

from app import app
from models import db, User, Obat
from werkzeug.security import generate_password_hash
from datetime import date, timedelta


def init_database():
    """Buat semua tabel dan isi data dummy."""
    with app.app_context():
        # Buat semua tabel berdasarkan model
        db.create_all()
        print("[OK] Tabel database berhasil dibuat.")

        # =====================================================================
        # SEED DATA: Users
        # =====================================================================
        if not User.query.first():
            users = [
                User(
                    username='admin',
                    password=generate_password_hash('admin123'),
                    role='Admin'
                ),
                User(
                    username='kasir',
                    password=generate_password_hash('kasir123'),
                    role='Kasir'
                ),
            ]
            db.session.add_all(users)
            db.session.commit()
            print("[OK] User dummy berhasil ditambahkan:")
            print("     - admin / admin123 (Admin)")
            print("     - kasir / kasir123 (Kasir)")
        else:
            print("[SKIP] User sudah ada, tidak ditambahkan ulang.")

        # =====================================================================
        # SEED DATA: Obat
        # Beberapa obat sengaja dibuat stok rendah (< 10) dan kadaluarsa dekat
        # (< 3 bulan) untuk menguji fitur alert di dashboard.
        # =====================================================================
        if not Obat.query.first():
            today = date.today()
            obat_list = [
                # Obat dengan stok & kadaluarsa normal
                Obat(
                    nama_obat='Paracetamol 500mg',
                    jenis_obat='Tablet',
                    harga_beli=800,
                    harga_jual=1500,
                    stok=150,
                    tgl_kadaluarsa=today + timedelta(days=365)
                ),
                Obat(
                    nama_obat='Amoxicillin 500mg',
                    jenis_obat='Kapsul',
                    harga_beli=1200,
                    harga_jual=2500,
                    stok=80,
                    tgl_kadaluarsa=today + timedelta(days=540)
                ),
                Obat(
                    nama_obat='OBH Combi',
                    jenis_obat='Sirup',
                    harga_beli=8000,
                    harga_jual=15000,
                    stok=45,
                    tgl_kadaluarsa=today + timedelta(days=300)
                ),
                Obat(
                    nama_obat='Ibuprofen 400mg',
                    jenis_obat='Tablet',
                    harga_beli=600,
                    harga_jual=1200,
                    stok=200,
                    tgl_kadaluarsa=today + timedelta(days=450)
                ),
                Obat(
                    nama_obat='Cetirizine 10mg',
                    jenis_obat='Tablet',
                    harga_beli=500,
                    harga_jual=1000,
                    stok=120,
                    tgl_kadaluarsa=today + timedelta(days=600)
                ),
                Obat(
                    nama_obat='Omeprazole 20mg',
                    jenis_obat='Kapsul',
                    harga_beli=1500,
                    harga_jual=3000,
                    stok=60,
                    tgl_kadaluarsa=today + timedelta(days=400)
                ),
                Obat(
                    nama_obat='Antangin Sirup',
                    jenis_obat='Sirup',
                    harga_beli=5000,
                    harga_jual=9500,
                    stok=35,
                    tgl_kadaluarsa=today + timedelta(days=250)
                ),

                # Obat stok KRITIS (< 10) — untuk testing alert dashboard
                Obat(
                    nama_obat='Dexamethasone 0.5mg',
                    jenis_obat='Tablet',
                    harga_beli=400,
                    harga_jual=800,
                    stok=5,
                    tgl_kadaluarsa=today + timedelta(days=180)
                ),
                Obat(
                    nama_obat='Metformin 500mg',
                    jenis_obat='Tablet',
                    harga_beli=700,
                    harga_jual=1500,
                    stok=3,
                    tgl_kadaluarsa=today + timedelta(days=365)
                ),
                Obat(
                    nama_obat='Vitamin B Complex',
                    jenis_obat='Tablet',
                    harga_beli=300,
                    harga_jual=700,
                    stok=8,
                    tgl_kadaluarsa=today + timedelta(days=200)
                ),

                # Obat KADALUARSA DEKAT (< 3 bulan) — untuk testing alert
                Obat(
                    nama_obat='Ranitidine 150mg',
                    jenis_obat='Tablet',
                    harga_beli=900,
                    harga_jual=1800,
                    stok=25,
                    tgl_kadaluarsa=today + timedelta(days=45)
                ),
                Obat(
                    nama_obat='Salbutamol Sirup',
                    jenis_obat='Sirup',
                    harga_beli=6000,
                    harga_jual=12000,
                    stok=15,
                    tgl_kadaluarsa=today + timedelta(days=60)
                ),

                # Obat stok kritis DAN kadaluarsa dekat
                Obat(
                    nama_obat='Chlorpheniramine 4mg',
                    jenis_obat='Tablet',
                    harga_beli=350,
                    harga_jual=700,
                    stok=2,
                    tgl_kadaluarsa=today + timedelta(days=30)
                ),
            ]
            db.session.add_all(obat_list)
            db.session.commit()
            print(f"[OK] {len(obat_list)} data obat dummy berhasil ditambahkan.")
        else:
            print("[SKIP] Data obat sudah ada, tidak ditambahkan ulang.")

        print("\n========================================")
        print(" Database berhasil diinisialisasi!")
        print(" Jalankan aplikasi: python app.py")
        print("========================================")


if __name__ == '__main__':
    init_database()
