from odoo import http
from odoo.exceptions import ValidationError
from odoo.http import request


class ProductReviewController(http.Controller):

    @http.route('/shop/review/submit', type='http', auth='user',
                website=True, methods=['POST'])
    def submit_review(self, product_id=None, rating=None, comment='', **kw):
        product = request.env['product.template'].sudo().browse(
            int(product_id or 0)).exists()
        if not product or rating not in ('1', '2', '3', '4', '5'):
            return request.redirect('/shop')

        partner = request.env.user.partner_id
        try:
            request.env['product.review'].sudo().create({
                'product_tmpl_id': product.id,
                'partner_id': partner.id,
                'rating': rating,
                'comment': comment,
            })
            status = 'ok'
        except ValidationError:
            status = 'error'
        return request.redirect('%s?review=%s' % (product.website_url, status))