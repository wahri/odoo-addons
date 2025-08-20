from odoo import models, fields, api
from datetime import datetime


class StockCardReportWizard(models.TransientModel):
    _name = 'stock.card.report.wizard'
    _description = 'Stock Card Report Wizard'

    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
        help='Select product for stock card report'
    )
    date_from = fields.Date(
        string='Date From',
        required=True,
        default=fields.Date.context_today,
        help='Start date for the report'
    )
    date_to = fields.Date(
        string='Date To',
        required=True,
        default=fields.Date.context_today,
        help='End date for the report'
    )
    location_id = fields.Many2one(
        'stock.location',
        string='Location',
        domain=[('usage', '=', 'internal')],
        help='Filter by specific location (optional)'
    )

    def action_print_report(self):
        """Print the stock card report"""
        return self.env.ref('stock_card_report.action_stock_card_report').report_action(self)
