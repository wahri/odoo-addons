# Stock Move Line On Hand Calculation

## Overview

This module extends the `stock.move.line` model in Odoo to add a computed field that calculates the stock on hand quantity at the destination location after the move is processed.

## Features

### New Field: `stock_on_hand_after_move`
- **Type**: Float (computed)
- **Description**: Shows the calculated stock on hand quantity at destination location after this move line is processed
- **Precision**: Uses 'Product Unit of Measure' digits
- **Visibility**: Available in tree views, form views, and search filters

### Calculation Logic

The field calculates stock levels chronologically based on stock moves that occurred before the current move:

1. **Base Stock**: Uses current `qty_available` at the relevant location (includes all historical moves)
2. **Move State Handling**:
   - For **done** moves: Shows current stock (move already processed and included in base stock)
   - For **draft/confirmed/assigned** moves: Shows projected stock after move completion
3. **Location Logic**:
   - **Incoming moves** (to internal location): Tracks stock at destination location
   - **Outgoing moves** (from internal location): Tracks stock at source location
4. **Move Impact**:
   - **Incoming moves**: Adds quantity to current stock
   - **Outgoing moves**: Subtracts quantity from current stock
5. **UOM Conversion**: Automatically converts move line UOM to product UOM when needed

This approach ensures each row shows the stock on hand after that specific move was processed, providing a chronological view of stock changes.

### Visual Indicators

The field includes color-coded decorations in tree views:
- **Blue**: Positive stock levels (> 0)
- **Orange**: Zero stock levels (= 0)  
- **Red**: Negative stock levels (< 0)

## Views Enhanced

### 1. Standard Tree View (`stock.view_move_line_tree`)
- Adds "Stock After Move" column (optional, hidden by default)

### 2. Detailed Tree View (`stock.view_move_line_tree_detailed`)
- Adds "Stock After Move" column (optional, hidden by default)

### 3. Form View (`stock.view_move_line_form`)
- Adds readonly "Stock On Hand After Move" field below quantity

### 4. Search View
- Adds search field for "Stock After Move"
- Adds filters for:
  - Positive Stock After Move
  - Zero Stock After Move  
  - Negative Stock After Move

### 5. New Stock Analysis View
- Dedicated tree view focusing on stock analysis
- Prominently displays the new field with color coding
- Accessible via menu: Inventory > Operations > Stock Move Analysis

## Installation

1. Copy the module to your `custom_addons` directory
2. Update the app list in Odoo
3. Install the "Stock Move Line On Hand Calculation" module

## Dependencies

- `stock` (Odoo core inventory module)

## Technical Details

### Model Extension
```python
class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'
    
    stock_on_hand_after_move = fields.Float(
        string='Stock On Hand After Move',
        compute='_compute_stock_on_hand_after_move',
        digits='Product Unit of Measure'
    )
```

### Key Methods
- `_compute_stock_on_hand_after_move()`: Main computation method
- `_is_incoming_move()`: Helper to determine move direction

## Use Cases

1. **Inventory Planning**: See projected stock levels before confirming moves
2. **Stock Analysis**: Analyze historical stock changes and their impact
3. **Warehouse Management**: Monitor stock levels during transfer operations
4. **Reporting**: Enhanced reporting with stock level projections

## Compatibility

- **Odoo Version**: 18.0
- **License**: LGPL-3

## Support

For issues or feature requests, please contact the development team.
