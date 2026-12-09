from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    review_ids = fields.One2many(
        'product.review', 'product_tmpl_id', string='Avis')
    review_avg = fields.Float(
        string='Note moyenne', compute='_compute_review_stats',
        store=True, digits=(2, 1))
    review_count = fields.Integer(
        string="Nombre d'avis", compute='_compute_review_stats', store=True)

    @api.depends('review_ids.rating', 'review_ids.state')
    def _compute_review_stats(self):
        for product in self:
            published = product.review_ids.filtered(
                lambda r: r.state == 'published')
            product.review_count = len(published)
            product.review_avg = (
                sum(int(r.rating) for r in published) / len(published)
                if published else 0.0)