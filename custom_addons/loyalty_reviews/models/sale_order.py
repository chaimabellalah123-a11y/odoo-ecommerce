from odoo import _, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Champs de suivi des relances de paniers abandonnés (utilisés par le workflow n8n de Baha)
    lr_reminder_count = fields.Integer(
        string='Nombre de relances', default=0, copy=False,
    )
    lr_last_reminder_date = fields.Datetime(
        string='Date de la dernière relance', copy=False,
    )

    def _action_confirm(self):
        res = super()._action_confirm()
        for order in self:
            order._lr_credit_points()
        return res

    def _lr_points_rate(self):
        """Nombre de points par unité monétaire dépensée (paramètre système, 1 par défaut)."""
        value = self.env['ir.config_parameter'].sudo().get_param(
            'loyalty_reviews.points_per_currency_unit', '1',
        )
        try:
            return float(value)
        except (TypeError, ValueError):
            return 1.0

    def _lr_credit_points(self):
        """Crédite les points de fidélité d'une commande confirmée (une seule fois par commande)."""
        self.ensure_one()
        partner = self.partner_id.commercial_partner_id
        public_partner = self.env.ref('base.public_partner', raise_if_not_found=False)
        if not partner or partner == public_partner or self.amount_total <= 0:
            return False

        history = self.env['loyalty.points.history'].sudo()
        if history.search_count([('order_id', '=', self.id)]):
            return False  # déjà crédité : pas de double crédit

        company = self.company_id or self.env.company
        order_date = (self.date_order or fields.Datetime.now()).date()
        amount = self.currency_id._convert(
            self.amount_total, company.currency_id, company, order_date,
        )
        points = int(amount * self._lr_points_rate())
        if points <= 0:
            return False

        return history.create({
            'partner_id': partner.id,
            'order_id': self.id,
            'points': points,
            'order_amount': amount,
            'reason': _("Commande %s", self.name),
        })
