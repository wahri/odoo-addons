{
    'name': 'Stock Card Report',
    'summary': 'Kartu Stok Persediaan Report',
    'description': """
        Report Kartu Stok Persediaan dengan format khusus yang menampilkan:
        - Kode Barang (barcode)
        - Nama Barang
        - Tanggal transaksi
        - Tipe transaksi (reference)
        - QTY Masuk/Keluar
        - QTY Akhir (menggunakan field dari stock_move_line_onhand_calculation)
        - No Batch (lot_id)
        - Expired date
    """,
    'version': '18.0.1.0.2',
    'category': 'Inventory/Inventory',
    'author': 'Wahyu Bahri',
    'website': '',
    'license': 'LGPL-3',
    'depends': [
        'stock',
        'stock_move_line_onhand_calculation',
    ],
    'data': [
        'security/ir.model.access.csv',
        'wizard/stock_card_report_wizard_views.xml',
        'reports/stock_card_report_template.xml',
        'reports/stock_card_report.xml',
        'data/demo_data.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}
