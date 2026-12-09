# -*- coding: utf-8 -*-
from dateutil.relativedelta import relativedelta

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

    @api.model
    def _cron_loyalty_maintenance(self):
        """Expire les points de plus de 12 mois et recalcule les niveaux."""
        History = self.env['loyalty_reviews.history']
        limit_date = fields.Datetime.now() - relativedelta(months=12)
        old_lines = History.search([
            ('points', '>', 0),
            ('expired', '=', False),
            ('date', '<', limit_date),
        ])
        for line in old_lines:
            History.create({
                'partner_id': line.partner_id.id,
                'order_id': line.order_id.id,
                'points': -line.points,
                'reason': 'Expiration des points (%s)' % (line.reason or ''),
            })
            line.expired = True
        # Recalcul des niveaux de tous les clients
        partners = self.search([])
        self.env.add_to_compute(self._fields['loyalty_level_id'], partners)