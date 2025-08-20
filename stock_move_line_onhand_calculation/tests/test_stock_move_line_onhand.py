# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase


class TestStockMoveLineOnHand(TransactionCase):
    
    def setUp(self):
        super().setUp()
        
        # Create test data
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'type': 'consu',
            'is_storable': True,  # Make it storable so we can create quants
            'default_code': 'TEST001',
        })
        
        self.location_stock = self.env.ref('stock.stock_location_stock')
        self.location_customers = self.env.ref('stock.stock_location_customers')
        self.location_suppliers = self.env.ref('stock.stock_location_suppliers')
        
        # Create initial stock
        self.env['stock.quant'].create({
            'product_id': self.product.id,
            'location_id': self.location_stock.id,
            'quantity': 100.0,
        })
    
    def test_stock_on_hand_after_move_incoming(self):
        """Test stock on hand calculation for incoming moves"""

        # Create incoming move (from suppliers to stock)
        move = self.env['stock.move'].create({
            'name': 'Test Incoming Move',
            'product_id': self.product.id,
            'product_uom_qty': 50.0,
            'product_uom': self.product.uom_id.id,
            'location_id': self.location_suppliers.id,
            'location_dest_id': self.location_stock.id,
        })

        move._action_confirm()
        move._action_assign()

        # Process the move to make it 'done'
        move_line = move.move_line_ids[0]
        move_line.quantity = 50.0
        move._action_done()

        # For chronological calculation, this move should show:
        # Initial stock (100) + this incoming move (50) = 150
        expected_stock = 150.0
        self.assertEqual(
            move_line.stock_on_hand_after_move,
            expected_stock,
            f"Expected stock after move: {expected_stock}, got: {move_line.stock_on_hand_after_move}"
        )
    
    def test_stock_on_hand_after_move_outgoing(self):
        """Test stock on hand calculation for outgoing moves"""

        # Create outgoing move (from stock to customers)
        move = self.env['stock.move'].create({
            'name': 'Test Outgoing Move',
            'product_id': self.product.id,
            'product_uom_qty': 30.0,
            'product_uom': self.product.uom_id.id,
            'location_id': self.location_stock.id,
            'location_dest_id': self.location_customers.id,
        })

        move._action_confirm()
        move._action_assign()

        # Process the move to make it 'done'
        move_line = move.move_line_ids[0]
        move_line.quantity = 30.0
        move._action_done()

        # For chronological calculation, this move should show:
        # Initial stock (100) - this outgoing move (30) = 70
        expected_stock = 70.0
        self.assertEqual(
            move_line.stock_on_hand_after_move,
            expected_stock,
            f"Expected stock after move: {expected_stock}, got: {move_line.stock_on_hand_after_move}"
        )
    
    def test_stock_on_hand_chronological_sequence(self):
        """Test chronological stock calculation with multiple moves"""

        # Create first move: incoming 50 units
        move1 = self.env['stock.move'].create({
            'name': 'First Incoming Move',
            'product_id': self.product.id,
            'product_uom_qty': 50.0,
            'product_uom': self.product.uom_id.id,
            'location_id': self.location_suppliers.id,
            'location_dest_id': self.location_stock.id,
        })

        move1._action_confirm()
        move1._action_assign()
        move1.move_line_ids[0].quantity = 50.0
        move1._action_done()

        # Create second move: outgoing 30 units
        move2 = self.env['stock.move'].create({
            'name': 'First Outgoing Move',
            'product_id': self.product.id,
            'product_uom_qty': 30.0,
            'product_uom': self.product.uom_id.id,
            'location_id': self.location_stock.id,
            'location_dest_id': self.location_customers.id,
        })

        move2._action_confirm()
        move2._action_assign()
        move2.move_line_ids[0].quantity = 30.0
        move2._action_done()

        # Check chronological calculation with new logic
        # Move 1: Initial (100) + incoming (50) = 150
        self.assertEqual(move1.move_line_ids[0].stock_on_hand_after_move, 150.0)

        # Move 2: After move1 (150) - outgoing (30) = 120
        # With new chronological logic, this should show cumulative effect
        self.assertEqual(move2.move_line_ids[0].stock_on_hand_after_move, 120.0)
    
    def test_stock_on_hand_service_product(self):
        """Test that service products return 0 stock"""
        
        service_product = self.env['product.product'].create({
            'name': 'Test Service',
            'type': 'service',
        })
        
        move = self.env['stock.move'].create({
            'name': 'Test Service Move',
            'product_id': service_product.id,
            'product_uom_qty': 10.0,
            'product_uom': service_product.uom_id.id,
            'location_id': self.location_stock.id,
            'location_dest_id': self.location_customers.id,
        })
        
        move._action_confirm()
        move._action_assign()
        
        move_line = move.move_line_ids[0]
        
        # Service products should always return 0 stock
        self.assertEqual(
            move_line.stock_on_hand_after_move, 
            0.0,
            "Service products should have 0 stock on hand"
        )
