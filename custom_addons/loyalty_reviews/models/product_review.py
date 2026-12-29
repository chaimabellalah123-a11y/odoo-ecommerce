from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ProductReview(models.Model):
    _name = 'product.review'
    _description = 'Avis produit'
    _inherit = ['mail.thread']
    _order = 'create_date desc'

    product_tmpl_id = fields.Many2one(
        'product.template', string='Produit', required=True,
        ondelete='cascade', index=True)
    partner_id = fields.Many2one(
        'res.partner', string='Client', required=True, index=True)
    rating = fields.Selection(
        [('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5')],
        string='Note', required=True)
    comment = fields.Text(string='Commentaire')
    state = fields.Selection(
        [('pending', 'En attente'),
         ('published', 'Publié'),
         ('refused', 'Refusé')],
        default='pending', tracking=True, required=True)
    date = fields.Datetime(default=fields.Datetime.now)

    # ---------- Achat réel ----------
    @api.model
    def _has_purchased(self, partner, product_tmpl):
        lines = self.env['sale.order.line'].sudo().search_count([
            ('order_id.partner_id', 'child_of',
             partner.commercial_partner_id.id),
            ('order_id.state', '=', 'sale'),
            ('product_id.product_tmpl_id', '=', product_tmpl.id),
            '|', ('qty_delivered', '>', 0), ('qty_invoiced', '>', 0),
        ])
        return bool(lines)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            partner = self.env['res.partner'].browse(vals.get('partner_id'))
            product = self.env['product.template'].browse(
                vals.get('product_tmpl_id'))
            if not self._has_purchased(partner, product):
                raise ValidationError(_(
                    "Vous ne pouvez évaluer que les produits que vous avez achetés."))
        return super().create(vals_list)

    @api.constrains('partner_id', 'product_tmpl_id')
    def _check_unique_review(self):
        for rec in self:
            if self.search_count([
                ('partner_id', '=', rec.partner_id.id),
                ('product_tmpl_id', '=', rec.product_tmpl_id.id),
                ('id', '!=', rec.id),
            ]):
                raise ValidationError(_("Vous avez déjà évalué ce produit."))

    # ---------- Modération ----------
    def action_publish(self):
        self.write({'state': 'published'})

    def action_refuse(self):
        self.write({'state': 'refused'})