# -*- coding: utf-8 -*-
{
    'name': 'Stock Move Line On Hand Calculation',
    'version': '18.0.1.0.1',
    'category': 'Inventory/Inventory',
    'summary': 'Add stock on hand calculation field to stock move lines',
    'description': """
Stock Move Line On Hand Calculation
===================================

This module adds a computed field to stock.move.line that calculates
the stock on hand quantity after each move is processed chronologically.

Features:
---------
* Adds 'Stock On Hand After Move' field to stock move lines
* Shows chronological stock levels after each move is processed
* Helps in inventory planning and historical stock analysis
* Available in both form and tree views with color-coded indicators
* Includes dedicated Stock Move Analysis view

The calculation considers:
* Historical stock moves that occurred before the current move
* Current stock levels at the relevant location
* Move state (done vs draft/confirmed/assigned)
* Proper location handling (incoming vs outgoing moves)
* UOM conversions when needed
    """,
    'author': 'Wahyu Bahri',
    'website': '',
    'depends': ['stock'],
    'data': [
        'views/stock_move_line_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
