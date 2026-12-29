from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class LoyaltyCustomerLevel(models.Model):
    _name = 'loyalty.customer.level'
    _description = 'Niveau de fidélité'
    _order = 'threshold, id'

    name = fields.Char(string='Nom', required=True, translate=True)
    threshold = fields.Float(
        string='Seuil (montant cumulé)',
        required=True,
        default=0.0,
        help="Montant cumulé minimal des commandes confirmées pour atteindre ce niveau.",
    )
    discount_percent = fields.Float(string='Remise (%)')
    free_shipping = fields.Boolean(string='Livraison offerte')

    @api.constrains('threshold', 'discount_percent')
    def _check_values(self):
        for level in self:
            if level.threshold < 0:
                raise ValidationError(_("Le seuil d'un niveau ne peut pas être négatif."))
            if not 0 <= level.discount_percent <= 100:
                raise ValidationError(_("La remise doit être comprise entre 0 et 100 %."))

    def _refresh_partner_levels(self):
        """Recalcule le niveau de tous les clients après un changement de niveaux."""
        self.env['res.partner']._cron_lr_refresh_levels()

    @api.model_create_multi
    def create(self, vals_list):
        levels = super().create(vals_list)
        levels._refresh_partner_levels()
        return levels

    def write(self, vals):
        res = super().write(vals)
        if 'threshold' in vals:
            self._refresh_partner_levels()
        return res

    def unlink(self):
        res = super().unlink()
        self._refresh_partner_levels()
        return res
