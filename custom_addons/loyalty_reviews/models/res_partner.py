from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    lr_history_ids = fields.One2many(
        'loyalty.points.history', 'partner_id', string='Historique des points',
    )
    lr_points = fields.Integer(
        string='Points de fidélité', compute='_compute_lr_totals', store=True,
    )
    lr_total_spent = fields.Float(
        string='Montant cumulé des commandes', compute='_compute_lr_totals', store=True,
    )
    lr_level_id = fields.Many2one(
        'loyalty.customer.level', string='Niveau de fidélité',
        compute='_compute_lr_level', store=True, ondelete='set null',
    )

    @api.depends('lr_history_ids.points', 'lr_history_ids.order_amount')
    def _compute_lr_totals(self):
        for partner in self:
            partner.lr_points = sum(partner.lr_history_ids.mapped('points'))
            partner.lr_total_spent = sum(partner.lr_history_ids.mapped('order_amount'))

    @api.depends('lr_total_spent')
    def _compute_lr_level(self):
        # niveaux triés du plus haut seuil au plus bas : le premier atteint est le bon
        # (tri en Python pour tenir compte d'un seuil modifié mais pas encore écrit en base)
        levels = self.env['loyalty.customer.level'].sudo().search([]).sorted(
            lambda level: (level.threshold, level.id), reverse=True,
        )
        for partner in self:
            partner.lr_level_id = next(
                (level for level in levels if level.threshold <= partner.lr_total_spent),
                False,
            )

    @api.model
    def _cron_lr_refresh_levels(self):
        """Recalcule le niveau de tous les clients (action planifiée et changement de seuils)."""
        partners = self.with_context(active_test=False).search([])
        self.env.add_to_compute(self._fields['lr_level_id'], partners)
        self.env.flush_all()
        return True
