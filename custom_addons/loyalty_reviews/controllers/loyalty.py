# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class LoyaltyPortal(CustomerPortal):

    @http.route('/my/points', type='http', auth='user', website=True)
    def my_points(self, **kw):
        # sudo : le client n'a pas de droit d'accès direct à l'historique
        partner = request.env.user.partner_id.sudo()
        levels = request.env['loyalty_reviews.level'].sudo().search(
            [], order='threshold asc')
        next_level = next(
            (lvl for lvl in levels if lvl.threshold > partner.loyalty_total_amount),
            False,
        )
        progress = 100
        if next_level:
            progress = int(partner.loyalty_total_amount * 100 / next_level.threshold)
        values = {
            'partner': partner,
            'levels': levels,
            'next_level': next_level,
            'progress': progress,
            'history': partner.loyalty_history_ids[:50],
            'page_name': 'loyalty_points',
        }
        return request.render('loyalty_reviews.portal_my_points', values)