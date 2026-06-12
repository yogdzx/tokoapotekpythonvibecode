// =============================================================================
// kasir.js — JavaScript untuk Logika Keranjang Belanja di Halaman Kasir
// =============================================================================
// Menangani: pilih obat, validasi stok, keranjang dinamis, hitung total/kembalian,
// dan kirim transaksi ke backend via fetch API.
// =============================================================================

// Keranjang belanja (array of objects)
let cart = [];

// =============================================================================
// FETCH DETAIL OBAT DARI API
// =============================================================================
/**
 * Ketika user memilih obat dari dropdown, fetch detail (harga & stok)
 * dari server dan auto-fill ke field terkait.
 */
function onObatChange() {
    const select = document.getElementById('select-obat');
    const obatId = select.value;
    const hargaField = document.getElementById('harga-jual');
    const stokField = document.getElementById('stok-tersedia');
    const jumlahField = document.getElementById('jumlah-beli');

    if (!obatId) {
        hargaField.value = '';
        stokField.value = '';
        jumlahField.value = '';
        jumlahField.max = '';
        return;
    }

    fetch(`/api/obat/${obatId}`)
        .then(response => response.json())
        .then(data => {
            hargaField.value = formatNumber(data.harga_jual);
            stokField.value = data.stok;
            jumlahField.max = data.stok;
            jumlahField.value = '';
            jumlahField.focus();
        })
        .catch(error => {
            console.error('Error fetching obat:', error);
            showAlert('Gagal mengambil data obat.', 'danger');
        });
}


// =============================================================================
// TAMBAH ITEM KE KERANJANG
// =============================================================================
/**
 * Validasi input, cek stok, dan tambahkan item ke array keranjang.
 * Jika obat sudah ada di keranjang, tambahkan jumlahnya.
 */
function addToCart() {
    const select = document.getElementById('select-obat');
    const obatId = parseInt(select.value);
    const obatName = select.options[select.selectedIndex].text;
    const hargaJual = parseFloat(document.getElementById('harga-jual').value.replace(/\./g, ''));
    const stokTersedia = parseInt(document.getElementById('stok-tersedia').value);
    const jumlahBeli = parseInt(document.getElementById('jumlah-beli').value);

    // Validasi: pastikan obat dipilih
    if (!obatId) {
        showAlert('Silakan pilih obat terlebih dahulu!', 'warning');
        return;
    }

    // Validasi: pastikan jumlah diisi dan > 0
    if (!jumlahBeli || jumlahBeli <= 0) {
        showAlert('Jumlah beli harus lebih dari 0!', 'warning');
        return;
    }

    // Hitung total jumlah obat ini di keranjang + yang baru ditambahkan
    const existingItem = cart.find(item => item.id_obat === obatId);
    const totalJumlahDiKeranjang = existingItem ? existingItem.jumlah + jumlahBeli : jumlahBeli;

    // Validasi: cek stok cukup (termasuk yang sudah di keranjang)
    if (totalJumlahDiKeranjang > stokTersedia) {
        const sisaBisaDitambah = stokTersedia - (existingItem ? existingItem.jumlah : 0);
        showAlert(
            `Stok tidak mencukupi! Stok tersedia: ${stokTersedia}, ` +
            `di keranjang: ${existingItem ? existingItem.jumlah : 0}, ` +
            `maksimal tambah: ${sisaBisaDitambah}`,
            'danger'
        );
        return;
    }

    // Tambahkan ke keranjang atau update jumlah jika sudah ada
    if (existingItem) {
        existingItem.jumlah += jumlahBeli;
        existingItem.subtotal = existingItem.jumlah * existingItem.harga;
    } else {
        cart.push({
            id_obat: obatId,
            nama_obat: obatName,
            harga: hargaJual,
            jumlah: jumlahBeli,
            subtotal: hargaJual * jumlahBeli
        });
    }

    // Reset form input
    select.value = '';
    document.getElementById('harga-jual').value = '';
    document.getElementById('stok-tersedia').value = '';
    document.getElementById('jumlah-beli').value = '';

    // Update tampilan
    renderCart();
    calculateTotal();
    showAlert(`${obatName} x${jumlahBeli} ditambahkan ke keranjang.`, 'success');
}


// =============================================================================
// HAPUS ITEM DARI KERANJANG
// =============================================================================
/**
 * Hapus item dari keranjang berdasarkan index.
 */
function removeFromCart(index) {
    const removed = cart[index];
    cart.splice(index, 1);
    renderCart();
    calculateTotal();
    showAlert(`${removed.nama_obat} dihapus dari keranjang.`, 'info');
}


// =============================================================================
// RENDER TABEL KERANJANG
// =============================================================================
/**
 * Render ulang tabel keranjang di halaman berdasarkan isi array cart.
 */
function renderCart() {
    const tbody = document.getElementById('cart-body');
    const emptyState = document.getElementById('cart-empty');
    const cartSection = document.getElementById('cart-table-container');

    if (cart.length === 0) {
        tbody.innerHTML = '';
        emptyState.style.display = 'block';
        cartSection.style.display = 'none';
        return;
    }

    emptyState.style.display = 'none';
    cartSection.style.display = 'block';

    tbody.innerHTML = cart.map((item, index) => `
        <tr class="cart-row">
            <td class="px-4 py-3 text-sm text-slate-700">${index + 1}</td>
            <td class="px-4 py-3 text-sm font-medium text-slate-800">${item.nama_obat}</td>
            <td class="px-4 py-3 text-sm text-slate-600 text-right">Rp ${formatNumber(item.harga)}</td>
            <td class="px-4 py-3 text-sm text-center">
                <span class="inline-flex items-center justify-center w-8 h-8 rounded-lg bg-sky-50 text-sky-700 font-bold">${item.jumlah}</span>
            </td>
            <td class="px-4 py-3 text-sm font-semibold text-slate-800 text-right">Rp ${formatNumber(item.subtotal)}</td>
            <td class="px-4 py-3 text-center">
                <button onclick="removeFromCart(${index})" 
                        class="btn btn-danger btn-sm" title="Hapus item">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                    </svg>
                </button>
            </td>
        </tr>
    `).join('');
}


// =============================================================================
// HITUNG TOTAL DAN KEMBALIAN
// =============================================================================
/**
 * Hitung total bayar dari semua item di keranjang.
 * Jika nominal bayar diisi, hitung kembalian otomatis.
 */
function calculateTotal() {
    const totalBayar = cart.reduce((sum, item) => sum + item.subtotal, 0);
    document.getElementById('total-bayar').textContent = `Rp ${formatNumber(totalBayar)}`;

    // Update kembalian
    calculateChange();
}

/**
 * Hitung kembalian berdasarkan nominal bayar - total bayar.
 */
function calculateChange() {
    const totalBayar = cart.reduce((sum, item) => sum + item.subtotal, 0);
    const nominalBayarStr = document.getElementById('nominal-bayar').value.replace(/\./g, '');
    const nominalBayar = parseFloat(nominalBayarStr) || 0;

    const kembalian = nominalBayar - totalBayar;
    const kembalianEl = document.getElementById('kembalian');

    if (nominalBayar > 0) {
        if (kembalian < 0) {
            kembalianEl.textContent = `Kurang Rp ${formatNumber(Math.abs(kembalian))}`;
            kembalianEl.className = 'text-2xl font-bold text-red-500';
        } else {
            kembalianEl.textContent = `Rp ${formatNumber(kembalian)}`;
            kembalianEl.className = 'text-2xl font-bold text-emerald-500';
        }
    } else {
        kembalianEl.textContent = 'Rp 0';
        kembalianEl.className = 'text-2xl font-bold text-slate-400';
    }
}


// =============================================================================
// SIMPAN TRANSAKSI KE BACKEND
// =============================================================================
/**
 * Validasi keranjang dan nominal bayar, lalu tampilkan modal konfirmasi.
 * Menggunakan custom HTML modal (bukan native confirm()) agar lebih reliable.
 */
function saveTransaction() {
    try {
        // Validasi: keranjang tidak boleh kosong
        if (cart.length === 0) {
            showAlert('Keranjang masih kosong! Tambahkan obat terlebih dahulu.', 'warning');
            return;
        }

        // Validasi: nominal bayar harus cukup
        const totalBayar = cart.reduce((sum, item) => sum + item.subtotal, 0);
        const nominalBayarStr = document.getElementById('nominal-bayar').value.replace(/\./g, '');
        const nominalBayar = parseFloat(nominalBayarStr) || 0;

        if (nominalBayar <= 0) {
            showAlert('Silakan masukkan nominal bayar terlebih dahulu!', 'warning');
            return;
        }

        if (nominalBayar < totalBayar) {
            showAlert('Nominal bayar kurang dari total belanja!', 'danger');
            return;
        }

        const noFaktur = document.getElementById('no-faktur').value;
        const kembalian = nominalBayar - totalBayar;

        // Tampilkan custom modal konfirmasi (bukan native confirm)
        showConfirmModal(noFaktur, totalBayar, nominalBayar, kembalian);

    } catch (error) {
        console.error('Error in saveTransaction:', error);
        showAlert('Terjadi kesalahan: ' + error.message, 'danger');
    }
}

/**
 * Tampilkan modal konfirmasi custom (HTML-based).
 * Menggantikan native confirm() yang bisa di-block oleh browser.
 */
function showConfirmModal(noFaktur, totalBayar, nominalBayar, kembalian) {
    // Hapus modal lama jika ada
    const existingModal = document.getElementById('confirm-modal');
    if (existingModal) existingModal.remove();

    const modal = document.createElement('div');
    modal.id = 'confirm-modal';
    modal.className = 'confirm-overlay';
    modal.innerHTML = `
        <div class="confirm-dialog">
            <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center flex-shrink-0">
                    <svg class="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                    </svg>
                </div>
                <div>
                    <h3 class="font-bold text-slate-800 text-lg">Konfirmasi Transaksi</h3>
                    <p class="text-sm text-slate-500">Pastikan data sudah benar</p>
                </div>
            </div>
            <div class="bg-slate-50 rounded-xl p-4 mb-5 space-y-2">
                <div class="flex justify-between text-sm">
                    <span class="text-slate-500">No. Faktur</span>
                    <span class="font-mono font-semibold text-slate-800">${noFaktur}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span class="text-slate-500">Total Item</span>
                    <span class="font-semibold text-slate-800">${cart.length} item</span>
                </div>
                <hr class="border-slate-200">
                <div class="flex justify-between text-sm">
                    <span class="text-slate-500">Total Bayar</span>
                    <span class="font-bold text-slate-800">Rp ${formatNumber(totalBayar)}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span class="text-slate-500">Nominal Bayar</span>
                    <span class="font-bold text-emerald-600">Rp ${formatNumber(nominalBayar)}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span class="text-slate-500">Kembalian</span>
                    <span class="font-bold text-sky-600">Rp ${formatNumber(kembalian)}</span>
                </div>
            </div>
            <div class="flex gap-3">
                <button id="btn-confirm-cancel" class="btn btn-outline flex-1 py-2.5" onclick="closeConfirmModal()">
                    Batal
                </button>
                <button id="btn-confirm-ok" class="btn btn-success flex-1 py-2.5" onclick="confirmAndSave()">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
                    </svg>
                    Ya, Simpan
                </button>
            </div>
        </div>
    `;

    document.body.appendChild(modal);
}

/**
 * Tutup modal konfirmasi.
 */
function closeConfirmModal() {
    const modal = document.getElementById('confirm-modal');
    if (modal) modal.remove();
}

/**
 * Proses simpan transaksi setelah user konfirmasi via modal.
 * Mengirim data keranjang ke backend via fetch POST JSON.
 */
function confirmAndSave() {
    // Tutup modal
    closeConfirmModal();

    const totalBayar = cart.reduce((sum, item) => sum + item.subtotal, 0);
    const nominalBayarStr = document.getElementById('nominal-bayar').value.replace(/\./g, '');
    const nominalBayar = parseFloat(nominalBayarStr) || 0;
    const noFaktur = document.getElementById('no-faktur').value;

    // Disable tombol simpan & tampilkan loading
    const btnSimpan = document.getElementById('btn-simpan');
    btnSimpan.disabled = true;
    btnSimpan.innerHTML = '<span class="spinner"></span> Menyimpan...';

    // Kirim data ke backend
    const payload = {
        no_faktur: noFaktur,
        items: cart.map(item => ({
            id_obat: item.id_obat,
            jumlah: item.jumlah
        })),
        nominal_bayar: nominalBayar
    };

    fetch('/kasir/simpan', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
        .then(response => {
            if (!response.ok) {
                throw new Error('Server error: ' + response.status);
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                // Reset keranjang & form
                cart = [];
                renderCart();
                calculateTotal();
                document.getElementById('nominal-bayar').value = '';
                document.getElementById('kembalian').textContent = 'Rp 0';
                document.getElementById('kembalian').className = 'text-2xl font-bold text-slate-400';

                showAlert(data.message, 'success');

                // Redirect ke halaman struk setelah jeda singkat
                // Menggunakan window.location (bukan window.open) agar tidak diblokir popup blocker
                setTimeout(function() {
                    window.location.href = '/struk/' + data.no_faktur;
                }, 800);
            } else {
                showAlert(data.message, 'danger');
                resetSimpanButton();
            }
        })
        .catch(error => {
            console.error('Error saving transaction:', error);
            showAlert('Terjadi kesalahan saat menyimpan transaksi: ' + error.message, 'danger');
            resetSimpanButton();
        });
}

/**
 * Reset tombol simpan ke state awal.
 */
function resetSimpanButton() {
    const btnSimpan = document.getElementById('btn-simpan');
    if (btnSimpan) {
        btnSimpan.disabled = false;
        btnSimpan.innerHTML = '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg> Simpan Transaksi';
    }
}


// =============================================================================
// HELPER FUNCTIONS
// =============================================================================

/**
 * Format angka dengan pemisah ribuan (titik).
 * Contoh: 15000 -> "15.000"
 */
function formatNumber(num) {
    return Math.round(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

/**
 * Format input nominal bayar saat user mengetik (auto format ribuan).
 */
function formatNominalInput(input) {
    // Hapus semua karakter non-digit
    let value = input.value.replace(/\D/g, '');
    // Format ulang dengan titik ribuan
    input.value = value.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    // Hitung kembalian
    calculateChange();
}

/**
 * Tampilkan alert/notifikasi sementara di halaman.
 * Auto-hide setelah 3 detik.
 */
function showAlert(message, type) {
    const container = document.getElementById('alert-container');
    if (!container) return;

    const colors = {
        success: 'bg-emerald-50 border-emerald-200 text-emerald-800',
        danger: 'bg-red-50 border-red-200 text-red-800',
        warning: 'bg-amber-50 border-amber-200 text-amber-800',
        info: 'bg-sky-50 border-sky-200 text-sky-800'
    };

    const icons = {
        success: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>',
        danger: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>',
        warning: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.034 16.5c-.77.833.192 2.5 1.732 2.5z"/>',
        info: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>'
    };

    const alertEl = document.createElement('div');
    alertEl.className = `flash-message flex items-center gap-3 px-4 py-3 rounded-xl border ${colors[type] || colors.info} mb-2`;
    alertEl.innerHTML = `
        <svg class="w-5 h-5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">${icons[type] || icons.info}</svg>
        <span class="text-sm font-medium">${message}</span>
    `;

    container.prepend(alertEl);

    // Auto-remove setelah 3 detik
    setTimeout(() => {
        alertEl.style.opacity = '0';
        alertEl.style.transform = 'translateY(-8px)';
        alertEl.style.transition = 'all 0.3s ease';
        setTimeout(() => alertEl.remove(), 300);
    }, 3000);
}
