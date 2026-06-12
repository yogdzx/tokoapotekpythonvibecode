# =============================================================================
# app.py — Aplikasi Utama Flask: Sistem Informasi Manajemen Apotek Mini
# =============================================================================
# Entry point untuk menjalankan server Flask.
# Berisi konfigurasi, routes, dan logika bisnis utama.
# =============================================================================

import os
from functools import wraps
from datetime import datetime, date, timedelta

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, jsonify, session
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Obat, Penjualan, DetailPenjualan

# =============================================================================
# KONFIGURASI APLIKASI
# =============================================================================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'apotek-mini-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///apotek.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inisialisasi ekstensi
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Silakan login terlebih dahulu.'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    """Callback Flask-Login: load user dari database berdasarkan ID."""
    return User.query.get(int(user_id))


# =============================================================================
# DECORATOR CUSTOM: Admin Only Access
# =============================================================================
def admin_required(f):
    """
    Decorator untuk membatasi akses hanya untuk role Admin.
    Jika user bukan Admin, redirect ke dashboard dengan pesan error.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'Admin':
            flash('Akses ditolak! Hanya Admin yang dapat mengakses halaman ini.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def generate_no_faktur():
    """
    Generate nomor faktur unik dengan format: INV-YYYYMMDD-XXXX
    Contoh: INV-20240615-0001, INV-20240615-0002, dst.
    Nomor urut di-reset setiap hari baru.
    """
    today_str = date.today().strftime('%Y%m%d')
    prefix = f'INV-{today_str}-'

    # Cari faktur terakhir hari ini
    last_faktur = (Penjualan.query
                   .filter(Penjualan.no_faktur.like(f'{prefix}%'))
                   .order_by(Penjualan.no_faktur.desc())
                   .first())

    if last_faktur:
        # Ambil nomor urut terakhir dan tambah 1
        last_number = int(last_faktur.no_faktur.split('-')[-1])
        new_number = last_number + 1
    else:
        new_number = 1

    return f'{prefix}{new_number:04d}'


def format_rupiah(value):
    """Format angka ke format Rupiah Indonesia."""
    if value is None:
        return "Rp 0"
    return f"Rp {value:,.0f}".replace(',', '.')


# Register template filter agar bisa dipakai di Jinja2
app.jinja_env.filters['rupiah'] = format_rupiah


# =============================================================================
# ROUTES: AUTHENTICATION
# =============================================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Halaman Login.
    GET: Tampilkan form login.
    POST: Validasi username & password, set session.
    """
    # Jika sudah login, redirect ke dashboard
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f'Selamat datang, {user.username}!', 'success')
            # Redirect ke halaman yang diminta sebelumnya (jika ada)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Username atau password salah!', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Logout user dan redirect ke halaman login."""
    logout_user()
    flash('Anda telah berhasil logout.', 'info')
    return redirect(url_for('login'))


# =============================================================================
# ROUTES: DASHBOARD
# =============================================================================
@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    """
    Halaman Dashboard — menampilkan metrik ringkas dan alert.
    Metrik: total pendapatan hari ini, jumlah transaksi, total jenis obat.
    Alert: stok kritis (< 10), kadaluarsa dekat (< 3 bulan).
    """
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    # --- Metrik Ringkas ---
    # Total pendapatan hari ini
    penjualan_hari_ini = Penjualan.query.filter(
        Penjualan.tanggal.between(today_start, today_end)
    ).all()

    total_pendapatan = sum(p.total_bayar for p in penjualan_hari_ini)
    jumlah_transaksi = len(penjualan_hari_ini)
    total_jenis_obat = Obat.query.count()

    # --- Alert Stok Kritis (stok < 10) ---
    stok_kritis = Obat.query.filter(Obat.stok < 10).all()

    # --- Alert Kadaluarsa Dekat (< 3 bulan dari sekarang) ---
    batas_kadaluarsa = today + timedelta(days=90)
    obat_kadaluarsa = Obat.query.filter(Obat.tgl_kadaluarsa <= batas_kadaluarsa).all()

    return render_template('dashboard.html',
                           total_pendapatan=total_pendapatan,
                           jumlah_transaksi=jumlah_transaksi,
                           total_jenis_obat=total_jenis_obat,
                           stok_kritis=stok_kritis,
                           obat_kadaluarsa=obat_kadaluarsa,
                           today=today)


# =============================================================================
# ROUTES: MASTER DATA OBAT (Admin Only)
# =============================================================================
@app.route('/obat')
@login_required
@admin_required
def obat_list():
    """Halaman daftar semua obat (Data Table)."""
    obat_semua = Obat.query.order_by(Obat.nama_obat).all()
    return render_template('obat/list.html', obat_list=obat_semua)


@app.route('/obat/tambah', methods=['GET', 'POST'])
@login_required
@admin_required
def obat_tambah():
    """
    Form tambah obat baru.
    Validasi: harga_jual >= harga_beli, stok >= 0.
    """
    if request.method == 'POST':
        nama_obat = request.form.get('nama_obat', '').strip()
        jenis_obat = request.form.get('jenis_obat', '')
        harga_beli = float(request.form.get('harga_beli', 0))
        harga_jual = float(request.form.get('harga_jual', 0))
        stok = int(request.form.get('stok', 0))
        tgl_kadaluarsa = request.form.get('tgl_kadaluarsa', '')

        # Validasi server-side
        errors = []
        if not nama_obat:
            errors.append('Nama obat wajib diisi.')
        if harga_jual < harga_beli:
            errors.append('Harga jual tidak boleh lebih kecil dari harga beli.')
        if stok < 0:
            errors.append('Stok tidak boleh negatif.')
        if not tgl_kadaluarsa:
            errors.append('Tanggal kadaluarsa wajib diisi.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('obat/form.html', mode='tambah',
                                   obat=request.form)

        # Simpan ke database
        obat_baru = Obat(
            nama_obat=nama_obat,
            jenis_obat=jenis_obat,
            harga_beli=harga_beli,
            harga_jual=harga_jual,
            stok=stok,
            tgl_kadaluarsa=datetime.strptime(tgl_kadaluarsa, '%Y-%m-%d').date()
        )
        db.session.add(obat_baru)
        db.session.commit()
        flash(f'Obat "{nama_obat}" berhasil ditambahkan!', 'success')
        return redirect(url_for('obat_list'))

    return render_template('obat/form.html', mode='tambah', obat=None)


@app.route('/obat/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def obat_edit(id):
    """
    Form edit obat yang sudah ada.
    Validasi: harga_jual >= harga_beli, stok >= 0.
    """
    obat = Obat.query.get_or_404(id)

    if request.method == 'POST':
        nama_obat = request.form.get('nama_obat', '').strip()
        jenis_obat = request.form.get('jenis_obat', '')
        harga_beli = float(request.form.get('harga_beli', 0))
        harga_jual = float(request.form.get('harga_jual', 0))
        stok = int(request.form.get('stok', 0))
        tgl_kadaluarsa = request.form.get('tgl_kadaluarsa', '')

        # Validasi server-side
        errors = []
        if not nama_obat:
            errors.append('Nama obat wajib diisi.')
        if harga_jual < harga_beli:
            errors.append('Harga jual tidak boleh lebih kecil dari harga beli.')
        if stok < 0:
            errors.append('Stok tidak boleh negatif.')
        if not tgl_kadaluarsa:
            errors.append('Tanggal kadaluarsa wajib diisi.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('obat/form.html', mode='edit', obat=obat)

        # Update data obat
        obat.nama_obat = nama_obat
        obat.jenis_obat = jenis_obat
        obat.harga_beli = harga_beli
        obat.harga_jual = harga_jual
        obat.stok = stok
        obat.tgl_kadaluarsa = datetime.strptime(tgl_kadaluarsa, '%Y-%m-%d').date()

        db.session.commit()
        flash(f'Obat "{nama_obat}" berhasil diperbarui!', 'success')
        return redirect(url_for('obat_list'))

    return render_template('obat/form.html', mode='edit', obat=obat)


@app.route('/obat/hapus/<int:id>', methods=['POST'])
@login_required
@admin_required
def obat_hapus(id):
    """
    Hapus obat dari database.
    Proteksi: tidak bisa dihapus jika obat sudah pernah ada di transaksi.
    """
    obat = Obat.query.get_or_404(id)

    # Cek apakah obat sudah pernah ada di detail penjualan
    ada_di_transaksi = DetailPenjualan.query.filter_by(id_obat=id).first()
    if ada_di_transaksi:
        flash(f'Obat "{obat.nama_obat}" tidak dapat dihapus karena sudah ada di transaksi penjualan.', 'danger')
        return redirect(url_for('obat_list'))

    nama = obat.nama_obat
    db.session.delete(obat)
    db.session.commit()
    flash(f'Obat "{nama}" berhasil dihapus.', 'success')
    return redirect(url_for('obat_list'))


# =============================================================================
# ROUTES: TRANSAKSI KASIR
# =============================================================================
@app.route('/kasir')
@login_required
def kasir():
    """
    Halaman Form Kasir — input transaksi penjualan.
    Menampilkan dropdown obat dan keranjang belanja dinamis.
    """
    obat_list = Obat.query.filter(Obat.stok > 0).order_by(Obat.nama_obat).all()
    no_faktur = generate_no_faktur()
    return render_template('transaksi/kasir.html',
                           obat_list=obat_list,
                           no_faktur=no_faktur)


@app.route('/api/obat/<int:id>')
@login_required
def api_obat_detail(id):
    """
    JSON API: Mengembalikan detail obat (harga_jual & stok).
    Digunakan oleh JavaScript kasir untuk auto-fill harga dan validasi stok.
    """
    obat = Obat.query.get_or_404(id)
    return jsonify({
        'id': obat.id,
        'nama_obat': obat.nama_obat,
        'harga_jual': obat.harga_jual,
        'stok': obat.stok
    })


@app.route('/kasir/simpan', methods=['POST'])
@login_required
def kasir_simpan():
    """
    Simpan transaksi penjualan dari keranjang.
    Menerima data JSON berisi items keranjang.
    Proses dalam satu database transaction:
    1. Buat record Penjualan (header).
    2. Buat record DetailPenjualan untuk setiap item.
    3. Kurangi stok obat.
    """
    try:
        data = request.get_json()
        items = data.get('items', [])
        no_faktur = data.get('no_faktur', '')
        nominal_bayar = float(data.get('nominal_bayar', 0))

        if not items:
            return jsonify({'success': False, 'message': 'Keranjang kosong!'}), 400

        total_bayar = 0

        # Validasi stok sebelum menyimpan (double-check server-side)
        for item in items:
            obat = Obat.query.get(item['id_obat'])
            if not obat:
                return jsonify({
                    'success': False,
                    'message': f'Obat dengan ID {item["id_obat"]} tidak ditemukan.'
                }), 400
            if obat.stok < item['jumlah']:
                return jsonify({
                    'success': False,
                    'message': f'Stok {obat.nama_obat} tidak mencukupi! Sisa stok: {obat.stok}'
                }), 400

        # --- MULAI DATABASE TRANSACTION ---
        # 1. Buat header penjualan
        # Generate ulang no_faktur di server untuk keamanan
        no_faktur_final = generate_no_faktur()

        penjualan = Penjualan(
            no_faktur=no_faktur_final,
            tanggal=datetime.now(),
            id_user=current_user.id,
            total_bayar=0  # Akan di-update setelah hitung total
        )
        db.session.add(penjualan)

        # 2. Buat detail penjualan & kurangi stok
        for item in items:
            obat = Obat.query.get(item['id_obat'])
            jumlah = int(item['jumlah'])
            subtotal = obat.harga_jual * jumlah
            total_bayar += subtotal

            detail = DetailPenjualan(
                no_faktur=no_faktur_final,
                id_obat=obat.id,
                jumlah_beli=jumlah,
                subtotal=subtotal
            )
            db.session.add(detail)

            # 3. Kurangi stok obat
            obat.stok -= jumlah

        # Update total bayar di header
        penjualan.total_bayar = total_bayar

        # Commit semua perubahan dalam satu transaction
        db.session.commit()
        # --- AKHIR DATABASE TRANSACTION ---

        kembalian = nominal_bayar - total_bayar

        return jsonify({
            'success': True,
            'message': 'Transaksi berhasil disimpan!',
            'no_faktur': no_faktur_final,
            'total_bayar': total_bayar,
            'nominal_bayar': nominal_bayar,
            'kembalian': kembalian
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500


# =============================================================================
# ROUTES: STRUK & LAPORAN
# =============================================================================
@app.route('/struk/<no_faktur>')
@login_required
def cetak_struk(no_faktur):
    """
    Halaman cetak struk penjualan — mode print-friendly.
    Otomatis memicu window.print() saat halaman dimuat.
    """
    penjualan = Penjualan.query.filter_by(no_faktur=no_faktur).first_or_404()

    # RBAC: Kasir hanya bisa lihat struk miliknya sendiri
    if current_user.role == 'Kasir' and penjualan.id_user != current_user.id:
        flash('Anda tidak memiliki akses untuk melihat struk ini.', 'danger')
        return redirect(url_for('dashboard'))

    details = DetailPenjualan.query.filter_by(no_faktur=no_faktur).all()
    return render_template('transaksi/struk.html',
                           penjualan=penjualan,
                           details=details)


@app.route('/laporan')
@login_required
def laporan_penjualan():
    """
    Halaman Rekap Penjualan — dengan filter rentang tanggal.
    Kasir hanya melihat transaksi miliknya sendiri.
    Admin melihat semua transaksi.
    """
    # Ambil parameter filter tanggal
    tgl_dari = request.args.get('tgl_dari', '')
    tgl_sampai = request.args.get('tgl_sampai', '')

    # Base query
    query = Penjualan.query

    # RBAC: Kasir hanya lihat transaksinya sendiri
    if current_user.role == 'Kasir':
        query = query.filter_by(id_user=current_user.id)

    # Filter berdasarkan tanggal jika ada
    if tgl_dari:
        tgl_dari_dt = datetime.strptime(tgl_dari, '%Y-%m-%d')
        query = query.filter(Penjualan.tanggal >= tgl_dari_dt)
    if tgl_sampai:
        tgl_sampai_dt = datetime.strptime(tgl_sampai, '%Y-%m-%d')
        # Tambahkan 1 hari agar inklusif sampai akhir hari
        tgl_sampai_dt = tgl_sampai_dt + timedelta(days=1)
        query = query.filter(Penjualan.tanggal < tgl_sampai_dt)

    # Urutkan dari terbaru
    penjualan_list = query.order_by(Penjualan.tanggal.desc()).all()

    # Hitung total keseluruhan
    total_keseluruhan = sum(p.total_bayar for p in penjualan_list)

    return render_template('laporan/penjualan.html',
                           penjualan_list=penjualan_list,
                           total_keseluruhan=total_keseluruhan,
                           tgl_dari=tgl_dari,
                           tgl_sampai=tgl_sampai)


# =============================================================================
# ENTRY POINT
# =============================================================================
if __name__ == '__main__':
    # Buat tabel otomatis jika belum ada (untuk development)
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
