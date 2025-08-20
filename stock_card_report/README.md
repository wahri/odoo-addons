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

## Usage
1. Buka menu: **Inventory > Reporting > Stock Card Report**
2. Pilih produk yang ingin dilaporkan
3. Set tanggal dari dan sampai
4. Pilih lokasi (opsional)
5. Klik "Print Report"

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
