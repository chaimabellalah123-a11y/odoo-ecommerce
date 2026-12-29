from collections import Counter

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

    @api.model
    def get_recommendations(self, partner=None, limit=4):
        """Produits conseillés : souvent achetés avec l'historique du client,
        puis même catégorie, puis les mieux notés."""
        Line = self.env['sale.order.line'].sudo()
        Template = self.env['product.template'].sudo()
        base = [('is_published', '=', True), ('sale_ok', '=', True)]
        bought = Template.browse()
        recos = Template.browse()

        if partner:
            lines = Line.search([
                ('order_id.partner_id', 'child_of',
                 partner.commercial_partner_id.id),
                ('order_id.state', '=', 'sale'),
            ])
            bought = lines.product_id.product_tmpl_id

            if bought:
                orders = Line.search([
                    ('product_id.product_tmpl_id', 'in', bought.ids),
                    ('order_id.state', '=', 'sale'),
                ]).order_id
                others = Line.search([
                    ('order_id', 'in', orders.ids),
                    ('product_id.product_tmpl_id', 'not in', bought.ids),
                ])
                counts = Counter(others.product_id.product_tmpl_id.ids)
                top_ids = [pid for pid, _n in counts.most_common(limit)]
                recos |= Template.search(base + [('id', 'in', top_ids)])

                categs = bought.public_categ_ids
                if len(recos) < limit and categs:
                    recos |= Template.search(
                        base + [('public_categ_ids', 'in', categs.ids),
                                ('id', 'not in', (bought | recos).ids)],
                        limit=limit - len(recos))

        if len(recos) < limit:
            recos |= Template.search(
                base + [('id', 'not in', (bought | recos).ids)],
                order='review_avg desc, id desc',
                limit=limit - len(recos))
        return recos[:limit]