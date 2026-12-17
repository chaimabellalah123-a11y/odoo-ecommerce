
from odoo import fields, models

class ReturnRequestLine(models.Model):
    _name = 'return.request.line'
    _description = 'Returned Product Line'

    request_id = fields.Many2one(
        'return.request',
        string='Return Request',
        required=True,
        ondelete='cascade'
    )

    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )

    quantity = fields.Float(
        string='Quantity',
        required=True,
        default=1.0
    )

    reason = fields.Selection([
        ('defective', 'Defective'),
        ('damaged', 'Damaged'),
        ('wrong_product', 'Wrong Product'),
        ('other', 'Other'),
    ], string='Reason', required=True)