from odoo import fields, models


class LoyaltyPointsHistory(models.Model):
    _name = 'loyalty.points.history'
    _description = 'Historique des points de fidélité'
    _order = 'date desc, id desc'

    partner_id = fields.Many2one(
        'res.partner', string='Client', required=True, index=True, ondelete='cascade',
    )
    order_id = fields.Many2one(
        'sale.order', string='Commande', index=True, ondelete='set null',
    )
    date = fields.Datetime(string='Date', required=True, default=fields.Datetime.now)
    points = fields.Integer(string='Points', required=True)
    order_amount = fields.Float(
        string='Montant de la commande',
        help="Montant pris en compte pour le niveau de fidélité (devise de la société).",
    )
    reason = fields.Char(string='Motif', required=True)
