# -*- coding: utf-8 -*-
from odoo import fields, models

# Règle de calcul : 1 point pour 10 unités de montant dépensées
AMOUNT_PER_POINT = 10


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    loyalty_points_credited = fields.Boolean(
        string='Points crédités', default=False, copy=False,
        help="Évite de créditer deux fois les points d'une même commande.",
    )
    # Champs de suivi des relances (workflow n8n de Baha)
    relance_count = fields.Integer(
        string='Nombre de relances', default=0, copy=False,
    )
    last_relance_date = fields.Datetime(
        string='Date de dernière relance', copy=False,
    )

    def _action_confirm(self):
        res = super()._action_confirm()
        for order in self:
            order._credit_loyalty_points()
        return res

    def _credit_loyalty_points(self):
        self.ensure_one()
        if self.loyalty_points_credited:
            return
        points = int(self.amount_total // AMOUNT_PER_POINT)
        partner = self.partner_id.sudo()
        # sudo : le client ou le vendeur n'a pas le droit d'écrire l'historique
        self.env['loyalty_reviews.history'].sudo().create({
            'partner_id': partner.id,
            'order_id': self.id,
            'points': points,
            'reason': 'Commande %s' % self.name,
        })
        partner.loyalty_total_amount += self.amount_total
        self.sudo().loyalty_points_credited = True