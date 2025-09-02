from odoo import models, api
import logging
import datetime

_logger = logging.getLogger(__name__)


class StockCardReport(models.AbstractModel):
    _name = 'report.stock_card_report.stock_card_report_template'
    _description = 'Stock Card Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Get values for the report"""
        _logger.info(f"Stock Card Report _get_report_values called with docids: {docids}, data: {data}")

        if not data:
            data = {}

        # Get wizard data
        wizard = self.env['stock.card.report.wizard'].browse(docids)
        if not wizard:
            _logger.error("No wizard found for docids: %s", docids)
            return {
                'doc_ids': docids,
                'doc_model': 'stock.card.report.wizard',
                'docs': [],
                'data': data,
                'report_data': [],
                'product': None,
                'date_from': None,
                'date_to': None,
                'location': None,
            }

        wizard = wizard[0]  # Take first record
        _logger.info(f"Wizard found: {wizard.id}, Product: {wizard.product_id.name}")

        # Get report data
        report_data = self._get_stock_moves_data(
            wizard.product_id,
            wizard.date_from,
            wizard.date_to,
            wizard.location_id
        )

        _logger.info(f"Stock Card Report - Product: {wizard.product_id.name}, Date: {wizard.date_from} to {wizard.date_to}, Records found: {len(report_data)}")

        result = {
            'doc_ids': docids,
            'doc_model': 'stock.card.report.wizard',
            'docs': wizard,
            'data': data,
            'report_data': report_data,
            'product': wizard.product_id,
            'date_from': wizard.date_from,
            'date_to': wizard.date_to,
            'location': wizard.location_id,
            'datetime': datetime,
        }

        _logger.info(f"Returning report values: {list(result.keys())}")
        return result

    def _get_stock_moves_data(self, product, date_from, date_to, location=None):
        """Get stock move lines data for the report"""
        _logger.info(f"Getting stock moves data for product: {product.name} ({product.id})")
        _logger.info(f"Date range: {date_from} to {date_to}")
        _logger.info(f"Location: {location.name if location else 'All'}")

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

        _logger.info(f"Search domain: {domain}")

        # Get stock move lines ordered by date
        move_lines = self.env['stock.move.line'].search(domain, order='date asc, id asc')
        _logger.info(f"Found {len(move_lines)} stock move lines")
        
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
            
            # Format date safely
            date_str = ''
            try:
                if line.date:
                    date_str = line.date.strftime('%d %b %Y')
            except Exception as e:
                _logger.warning(f"Error formatting date: {e}")
                date_str = str(line.date) if line.date else ''

            # Get expiration date safely
            expiration_str = ''
            try:
                if hasattr(line, 'expiration_date') and line.expiration_date:
                    expiration_str = line.expiration_date.strftime('%d/%m/%Y')
                elif line.lot_id and hasattr(line.lot_id, 'expiration_date') and line.lot_id.expiration_date:
                    expiration_str = line.lot_id.expiration_date.strftime('%d/%m/%Y')
            except Exception as e:
                _logger.warning(f"Error formatting expiration date: {e}")
                expiration_str = ''

            # Get qty_final safely
            qty_final = 0
            try:
                if hasattr(line, 'stock_on_hand_after_move'):
                    qty_final = line.stock_on_hand_after_move or 0
            except Exception as e:
                _logger.warning(f"Error getting stock_on_hand_after_move: {e}")
                qty_final = 0

            report_data.append({
                'date': date_str,
                'reference': line.reference or line.move_id.reference or (line.move_id.picking_id.name if line.move_id.picking_id else '') or '',
                'description': line.move_id.name or '',
                'qty_in': int(qty_in) if qty_in else 0,
                'qty_out': int(qty_out) if qty_out else 0,
                'qty_final': int(qty_final) if qty_final else 0,
                'lot_id': line.lot_id.name if line.lot_id else '',
                'expiration_date': expiration_str,
            })
        
        return report_data
