# Stock Card Report

## Overview
Module untuk membuat laporan Kartu Stok Persediaan dengan format khusus yang menampilkan riwayat pergerakan stock per produk.

## Features
- **Wizard Interface**: Form input untuk memilih produk, tanggal, dan lokasi
- **Detailed Report**: Laporan lengkap dengan informasi:
  - Kode Barang (barcode dari product.template)
  - Nama Barang (name dari product.template)
  - Tanggal transaksi (date dari stock.move.line)
  - Tipe Transaksi (reference dari stock.move.line)
  - QTY Masuk/Keluar (quantity dari stock.move.line)
  - QTY Akhir (stock_on_hand_after_move dari module stock_move_line_onhand_calculation)
  - No Batch (lot_id dari stock.move.line)
  - Expired date (expiration_date dari stock.move.line)

## Dependencies
- `stock` (core inventory module)
- `stock_move_line_onhand_calculation` (untuk field QTY Akhir)

## Installation
1. Copy module ke folder `custom_addons`
2. Update App List di Odoo
3. Install module "Stock Card Report"

### Install wkhtmltopdf untuk PDF Report

**Windows:**
1. **Download**: https://wkhtmltopdf.org/downloads.html
2. **Install**: `wkhtmltox-0.12.6-1.msvc2015-win64.exe`
3. **Path**: Install ke `C:\Program Files\wkhtmltopdf\`
4. **Verify**: Buka CMD, ketik `wkhtmltopdf --version`
5. **Restart**: Restart Odoo service

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install wkhtmltopdf
```

**Linux (CentOS/RHEL):**
```bash
sudo yum install wkhtmltopdf
# atau
sudo dnf install wkhtmltopdf
```

**Troubleshooting:**
- Jika error "wkhtmltopdf not found", pastikan PATH sudah benar
- Restart Odoo setelah install
- Check log Odoo untuk error details

### Test Data
- Module tidak include demo data untuk menghindari konflik
- Test dengan produk yang sudah ada di sistem Anda
- Pastikan produk memiliki stock move lines untuk periode yang dipilih

## Usage
1. Buka menu: **Inventory > Reporting > Stock Card Report**
2. Pilih produk yang ingin dilaporkan
3. Set tanggal dari dan sampai
4. Pilih lokasi (opsional)
5. Klik "Print Report"

### Mengubah Output Format
**Untuk PDF (jika wkhtmltopdf sudah terinstall):**
- Report sudah diset ke PDF secara default

**Untuk HTML (jika wkhtmltopdf belum terinstall):**
1. Buka Settings > Technical > Reports > Stock Card Report
2. Ubah "Report Type" dari `qweb-pdf` ke `qweb-html`
3. Save

**Atau edit file `reports/stock_card_report.xml`:**
```xml
<field name="report_type">qweb-html</field>  <!-- untuk HTML -->
<field name="report_type">qweb-pdf</field>   <!-- untuk PDF -->
```

## Report Format
Laporan akan menampilkan:
- Header: PT. KELUARGA SUKSES MULIA
- Judul: Kartu Stok Persediaan (warna merah)
- Periode laporan
- Informasi produk (kode dan nama)
- Tabel detail transaksi dengan kolom sesuai spesifikasi

## Technical Details
- **Model**: `stock.card.report.wizard`
- **Report Type**: QWeb PDF
- **Template**: `stock_card_report_template`
- **Paper Format**: A4

## Author
Wahyu Bahri

## Version
18.0.1.0.0
