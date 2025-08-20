from odoo import models, api
import logging

_logger = logging.getLogger(__name__)


class StockCardReport(models.AbstractModel):
    _name = 'report.stock_card_report.stock_card_report_template'
    _description = 'Stock Card Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Get values for the report"""
        if not data:
            data = {}
        
        # Get wizard data
        wizard = self.env['stock.card.report.wizard'].browse(docids)
        if not wizard:
            return {}
        
        wizard = wizard[0]  # Take first record
        
        # Get report data
        report_data = self._get_stock_moves_data(
            wizard.product_id,
            wizard.date_from,
            wizard.date_to,
            wizard.location_id
        )

        _logger.info(f"Stock Card Report - Product: {wizard.product_id.name}, Date: {wizard.date_from} to {wizard.date_to}, Records found: {len(report_data)}")
        
        return {
            'doc_ids': docids,
            'doc_model': 'stock.card.report.wizard',
            'docs': wizard,
            'data': data,
            'report_data': report_data,
            'product': wizard.product_id,
            'date_from': wizard.date_from,
            'date_to': wizard.date_to,
            'location': wizard.location_id,
        }

    def _get_stock_moves_data(self, product, date_from, date_to, location=None):
        """Get stock move lines data for the report"""
        domain = [
            ('product_id', '=', product.id),
            ('date', '>=', date_from),
            ('date', '<=', date_to),
            ('state', '=', 'done'),
        ]
        
        if location:
            domain.extend([
                '|',
                ('location_id', '=', location.id),
                ('location_dest_id', '=', location.id),
            ])
        
        # Get stock move lines ordered by date
        move_lines = self.env['stock.move.line'].search(domain, order='date asc, id asc')
        
        # Prepare data for report
        report_data = []
        for line in move_lines:
            # Determine if it's incoming or outgoing
            qty_in = 0
            qty_out = 0
            
            if location:
                # If specific location is selected
                if line.location_dest_id.id == location.id:
                    qty_in = line.quantity
                elif line.location_id.id == location.id:
                    qty_out = line.quantity
            else:
                # General logic based on location usage
                if line.location_dest_id.usage == 'internal' and line.location_id.usage != 'internal':
                    qty_in = line.quantity
                elif line.location_id.usage == 'internal' and line.location_dest_id.usage != 'internal':
                    qty_out = line.quantity
                elif line.location_dest_id.usage == 'internal' and line.location_id.usage == 'internal':
                    # Internal transfer - show as movement
                    if location:
                        if line.location_dest_id.id == location.id:
                            qty_in = line.quantity
                        elif line.location_id.id == location.id:
                            qty_out = line.quantity
                    else:
                        # For general view, show both
                        qty_in = line.quantity
            
            # Get expiration date
            expiration_date = None
            if hasattr(line, 'expiration_date') and line.expiration_date:
                expiration_date = line.expiration_date
            elif line.lot_id and hasattr(line.lot_id, 'expiration_date') and line.lot_id.expiration_date:
                expiration_date = line.lot_id.expiration_date
            
            report_data.append({
                'date': line.date,
                'reference': line.reference or line.move_id.reference or line.move_id.picking_id.name or '',
                'description': line.move_id.name or '',
                'qty_in': qty_in,
                'qty_out': qty_out,
                'qty_final': getattr(line, 'stock_on_hand_after_move', 0) if hasattr(line, 'stock_on_hand_after_move') else 0,
                'lot_id': line.lot_id.name if line.lot_id else '',
                'expiration_date': expiration_date,
            })
        
        return report_data
