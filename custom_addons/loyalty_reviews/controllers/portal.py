from odoo import http
from odoo.http import request


class LoyaltyPortal(http.Controller):

    @http.route('/my/points', type='http', auth='user', website=True)
    def portal_my_points(self, **kw):
        """Page « Mes points » de l'espace client."""
        partner = request.env.user.partner_id.commercial_partner_id.sudo()
        levels = request.env['loyalty.customer.level'].sudo().search([], order='threshold, id')
        history = request.env['loyalty.points.history'].sudo().search(
            [('partner_id', '=', partner.id)], order='date desc, id desc', limit=50,
        )

        spent = partner.lr_total_spent
        level = partner.lr_level_id
        next_level = levels.filtered(lambda lvl: lvl.threshold > spent)[:1]

        remaining = 0.0
        progress = 100
        if next_level:
            remaining = next_level.threshold - spent
            base = level.threshold if level else 0.0
            span = next_level.threshold - base
            progress = int(max(0.0, min(100.0, (spent - base) / span * 100))) if span else 0

        return request.render('loyalty_reviews.portal_my_points', {
            'page_name': 'loyalty',
            'partner': partner,
            'points': partner.lr_points,
            'spent': spent,
            'level': level,
            'levels': levels,
            'next_level': next_level,
            'remaining': remaining,
            'progress': progress,
            'history': history,
            'currency': partner.company_id.currency_id or request.env.company.currency_id,
        })
