# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    loyalty_history_ids = fields.One2many(
        'loyalty_reviews.history', 'partner_id',
        string='Historique des points',
    )
    loyalty_points = fields.Integer(
        string='Points de fidélité',
        compute='_compute_loyalty_points', store=True,
    )
    loyalty_total_amount = fields.Float(
        string='Montant cumulé des commandes',
        default=0.0,
        help="Montant cumulé des commandes payées, mis à jour à chaque crédit de points.",
    )
    loyalty_level_id = fields.Many2one(
        'loyalty_reviews.level', string='Niveau de fidélité',
        compute='_compute_loyalty_level', store=True,
    )

    @api.depends('loyalty_history_ids.points')
    def _compute_loyalty_points(self):
        for partner in self:
            partner.loyalty_points = sum(partner.loyalty_history_ids.mapped('points'))

    @api.depends('loyalty_total_amount')
    def _compute_loyalty_level(self):
        levels = self.env['loyalty_reviews.level'].search([], order='threshold desc')
        for partner in self:
            partner.loyalty_level_id = next(
                (lvl for lvl in levels if partner.loyalty_total_amount >= lvl.threshold),
                False,
            )