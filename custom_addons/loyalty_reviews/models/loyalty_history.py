# -*- coding: utf-8 -*-
from odoo import fields, models


class LoyaltyHistory(models.Model):
    _name = 'loyalty_reviews.history'
    _description = 'Historique des points de fidélité'
    _order = 'date desc, id desc'

    partner_id = fields.Many2one(
        'res.partner', string='Client', required=True,
        ondelete='cascade', index=True,
    )
    order_id = fields.Many2one(
        'sale.order', string='Commande', ondelete='set null',
    )
    date = fields.Datetime(
        string='Date', required=True, default=fields.Datetime.now,
    )
    points = fields.Integer(
        string='Points', required=True,
        help="Positif : points gagnés. Négatif : points utilisés ou expirés.",
    )
    reason = fields.Char(string='Motif')
    expired = fields.Boolean(
        string='Expiré', default=False,
        help="Coché quand les points de cette ligne ont déjà expiré.",
    )