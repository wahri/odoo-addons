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
        data = {
            'product_id': self.product_id.id,
            'date_from': self.date_from.strftime('%Y-%m-%d'),
            'date_to': self.date_to.strftime('%Y-%m-%d'),
            'location_id': self.location_id.id if self.location_id else False,
        }
        
        return self.env.ref('stock_card_report.action_stock_card_report').report_action(self, data=data)

    def _get_report_data(self):
        """Get data for the report"""
        domain = [
            ('product_id', '=', self.product_id.id),
            ('date', '>=', self.date_from),
            ('date', '<=', self.date_to),
            ('state', '=', 'done'),
        ]
        
        if self.location_id:
            domain.extend([
                '|',
                ('location_id', '=', self.location_id.id),
                ('location_dest_id', '=', self.location_id.id),
            ])
        
        # Get stock move lines ordered by date
        move_lines = self.env['stock.move.line'].search(domain, order='date asc, id asc')
        
        # Prepare data for report
        report_data = []
        for line in move_lines:
            # Determine if it's incoming or outgoing
            qty_in = 0
            qty_out = 0
            
            if self.location_id:
                # If specific location is selected
                if line.location_dest_id.id == self.location_id.id:
                    qty_in = line.quantity
                elif line.location_id.id == self.location_id.id:
                    qty_out = line.quantity
            else:
                # General logic based on location usage
                if line.location_dest_id.usage == 'internal' and line.location_id.usage != 'internal':
                    qty_in = line.quantity
                elif line.location_id.usage == 'internal' and line.location_dest_id.usage != 'internal':
                    qty_out = line.quantity
                elif line.location_dest_id.usage == 'internal' and line.location_id.usage == 'internal':
                    # Internal transfer - consider as both in and out
                    qty_in = line.quantity
                    qty_out = line.quantity
            
            report_data.append({
                'date': line.date,
                'reference': line.reference or line.move_id.reference or '',
                'description': line.move_id.name or '',
                'qty_in': qty_in,
                'qty_out': qty_out,
                'qty_final': getattr(line, 'stock_on_hand_after_move', 0) if hasattr(line, 'stock_on_hand_after_move') else 0,
                'lot_id': line.lot_id.name if line.lot_id else '',
                'expiration_date': getattr(line, 'expiration_date', None) or getattr(line.lot_id, 'expiration_date', None) if line.lot_id else None,
            })
        
        return report_data
