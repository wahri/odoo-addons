# -*- coding: utf-8 -*-

from odoo import api, fields, models


class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    stock_on_hand_after_move = fields.Float(
        string='QTY Akhir',
        compute='_compute_stock_on_hand_after_move',
        digits='Product Unit of Measure',
        help="Chronological stock on hand quantity after this move was processed. "
             "Calculated based on all previous stock moves up to this point in time. "
             "Shows the historical stock level at the moment this move was completed."
    )

    @api.depends('product_id', 'location_dest_id', 'location_id', 'quantity', 'state', 'move_id.state', 'date')
    def _compute_stock_on_hand_after_move(self):
        """
        Compute the stock on hand chronologically based on stock moves sequence.
        Each row shows the cumulative stock on hand after this specific move was processed.

        Logic:
        - Start from initial stock (before any moves)
        - Process all moves chronologically up to and including this move
        - Calculate cumulative stock changes
        """
        for line in self:
            if not line.product_id:
                line.stock_on_hand_after_move = 0.0
                continue

            # Skip if product is service type
            if line.product_id.type == 'service':
                line.stock_on_hand_after_move = 0.0
                continue

            # Determine which location to track based on move type
            if line.location_dest_id.usage == 'internal':
                # Incoming to internal location - track stock at destination
                track_location = line.location_dest_id
            elif line.location_id.usage == 'internal':
                # Outgoing from internal location - track stock at source
                track_location = line.location_id
            else:
                # Neither source nor destination is internal, no stock impact
                line.stock_on_hand_after_move = 0.0
                continue

            # Get all stock move lines for this product and location up to this move (chronologically)
            domain = [
                ('product_id', '=', line.product_id.id),
                '|',
                ('date', '<', line.date),  # Moves before this date
                '&',
                ('date', '=', line.date),  # Moves on same date
                ('id', '<=', line.id),     # But with ID less than or equal (including this move)
            ]

            # Add location filter - get all moves that affected the tracked location
            domain.extend([
                '|',
                ('location_dest_id', '=', track_location.id),  # Incoming to this location
                ('location_id', '=', track_location.id),       # Outgoing from this location
            ])

            # Get all moves ordered chronologically
            all_moves = self.env['stock.move.line'].search(domain, order='date asc, id asc')

            # Calculate initial stock by working backwards from current stock
            # Get current stock at the location
            product_with_location = line.product_id.with_context(
                location=track_location.id,
                compute_child=False
            )
            current_stock = product_with_location.qty_available

            # Get all done moves for this product/location to calculate initial stock
            all_done_moves = self.env['stock.move.line'].search([
                ('product_id', '=', line.product_id.id),
                ('state', '=', 'done'),
                '|',
                ('location_dest_id', '=', track_location.id),
                ('location_id', '=', track_location.id),
            ])

            # Calculate initial stock by reversing all done moves
            initial_stock = current_stock
            for done_move in all_done_moves:
                move_qty = done_move.quantity
                if done_move.product_uom_id and done_move.product_uom_id != line.product_id.uom_id:
                    move_qty = done_move.product_uom_id._compute_quantity(
                        done_move.quantity,
                        line.product_id.uom_id,
                        rounding_method='HALF-UP'
                    )

                # Reverse the effect of done moves
                if done_move.location_dest_id.id == track_location.id:
                    # This was an incoming move, subtract it to get initial stock
                    initial_stock -= move_qty
                elif done_move.location_id.id == track_location.id:
                    # This was an outgoing move, add it back to get initial stock
                    initial_stock += move_qty

            # Start with initial stock
            stock_balance = initial_stock

            for move in all_moves:
                # Process all moves chronologically up to and including the current move
                # Include done moves and all moves up to current move (for chronological calculation)
                if move.state != 'done' and move.id > line.id:
                    continue

                # Convert quantity to product UOM if needed
                move_qty = move.quantity
                if move.product_uom_id and move.product_uom_id != line.product_id.uom_id:
                    move_qty = move.product_uom_id._compute_quantity(
                        move.quantity,
                        line.product_id.uom_id,
                        rounding_method='HALF-UP'
                    )

                # Apply move effect
                if move.location_dest_id.id == track_location.id:
                    # Incoming to tracked location
                    stock_balance += move_qty
                elif move.location_id.id == track_location.id:
                    # Outgoing from tracked location
                    stock_balance -= move_qty

            line.stock_on_hand_after_move = stock_balance

    def _is_incoming_move(self):
        """
        Check if this move line represents an incoming move to the destination location.
        Returns True if the move increases stock at destination location.
        """
        self.ensure_one()
        
        # Check if destination location is internal and source is not internal
        # or if it's a receipt/manufacturing/etc.
        dest_internal = self.location_dest_id.usage == 'internal'
        source_internal = self.location_id.usage == 'internal'
        
        # Incoming: from non-internal to internal, or internal to internal (transfer)
        # For internal to internal, we consider it incoming to destination
        return dest_internal and (not source_internal or source_internal)

    @api.depends('product_id', 'location_dest_id')
    def _compute_stock_on_hand_current(self):
        """
        Helper method to compute current stock on hand at destination location.
        This can be used for additional fields if needed.
        """
        for line in self:
            if not line.product_id or not line.location_dest_id:
                continue
                
            if line.product_id.type == 'service':
                continue
                
            # This could be used for additional computed fields if needed
            # For now, it's just a helper method
            pass
